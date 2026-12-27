"""Managed, explicitly enrolled synthetic worlds. No UI dependencies."""

from pathlib import Path
import time, re
from pxr import Usd, UsdGeom as G, Sdf, Gf
from ..world import key, box, managed_store, restore_scope, MANAGED, identity
from ..protocol import require
from .world_usd import metadata, source


def grant(project):
    from .world_store import load

    s = project.spec
    store = managed_store(project.dir.parent.parent)
    task = project.task
    require(
        re.fullmatch("session[0-9a-f]{32}", task)
        and project.dir == store / task / task
        and str(project.dir.parent) == s["root"]
        and (store / "grants").resolve() == store / "grants",
        "BAD_SCOPE",
    )
    ticket = load(store / "grants" / task)
    require(
        ticket["spec"] == key(s)
        and s["session"] == task
        and s["identity"] == identity()
        and s["operations"] == list(MANAGED)
        and s["role"] == "synthetic-editor",
        "INTEGRITY",
    )
    require(time.time() < s["expires"] and project.c["actor"] == s["reviewer"], "REVIEW_REQUIRED")
    project.initial = ticket["initial"]


def history(project):
    from .world_store import load

    rows = project.state["history"]
    require(rows[0] == project.initial, "INTEGRITY")
    for i, r in enumerate(rows[1:], 1):
        require(
            r["revision"] == i
            and r["parent"] == i - 1
            and re.fullmatch("[0-9a-f]{64}", r["approval"]),
            "INTEGRITY",
        )
        a = load(project.dir.parent / ("approval-" + r["approval"] + ".json"))
        require(
            key(a) == r["approval"]
            and a["profile"] == key(project.spec)
            and a["request"] == r["request"]
            and a["expected"] == i - 1
            and a["params"] == r["reason"]
            and a["review"] == r["review"]
            and a["closure"] == key([project.spec, rows[i - 1]["files"]]),
            "INTEGRITY",
        )
        if "restore" in a["params"]:
            target = rows[a["params"]["restore"]]
            require(
                key(target) == r["review"] and a["scope"] == restore_scope(project.spec, target),
                "INTEGRITY",
            )
        else:
            mid = a["params"]["manifest"]
            target = load(project.dir / (mid + ".json"))
            require(key(target) == mid and target["review"] == r["review"], "INTEGRITY")
        require(target["files"] == r["files"] and target["root"] == r["root"], "INTEGRITY")


def derive(s, spec, ops, revision, closure_id):
    op = ops[0]
    path = op["target"]
    parent = spec["allowed"]
    require(
        path.startswith(parent + "/")
        and re.fullmatch("[A-Za-z_][A-Za-z0-9_]{0,39}", path[len(parent) + 1 :]),
        "BAD_SCOPE",
    )
    p = s.GetPrimAtPath(path)
    holder = s.GetPrimAtPath(parent)
    require(holder and holder.IsA(G.Xform), "BAD_PRIM")
    while not holder.IsPseudoRoot():
        require(
            not holder.IsInstance()
            and not holder.IsInstanceProxy()
            and not G.Xformable(holder).GetOrderedXformOps(),
            "BAD_TRANSFORM",
        )
        holder = holder.GetParent()
    unit = G.GetStageMetersPerUnit(s)
    kind = op["kind"]
    dest = Usd.Stage.CreateInMemory()
    if kind in ("create_box@1", "create_profile_mesh@1"):
        require(not p, "CONFLICT")
        prim = G.Xform.Define(dest, path).GetPrim()
        G.Xformable(prim).AddTranslateOp().Set(Gf.Vec3d(*op["center"]) / unit)
        if kind == "create_profile_mesh@1":
            from . import profile

            old, new, origin = profile.apply(s, dest, op)
        else:
            old, new, origin = None, op, []
            mesh = G.Mesh.Define(dest, path + "/Visual")
            shape = box(op["size"], unit)
            for attr in shape:
                mesh.GetPrim().GetAttribute(attr).Set(shape[attr])
            mesh.CreateSubdivisionSchemeAttr("none")
            mesh.CreateDisplayColorAttr([(0.12, 0.48, 0.87)])
        vs = prim.GetVariantSets().AddVariantSet("displayState")
        for name, value in [("hidden", "invisible"), ("shown", "inherited")]:
            vs.AddVariant(name)
            vs.SetVariantSelection(name)
            with vs.GetVariantEditContext():
                G.Imageable(prim).CreateVisibilityAttr().Set(value)
    else:
        require(
            p
            and p.IsA(G.Xform)
            and p.GetChild("Visual")
            and not p.IsInstance()
            and not p.IsInstanceProxy(),
            "BAD_PRIM",
        )
        xf = G.Xformable(p)
        require(
            not xf.GetResetXformStack()
            and list(xf.GetXformOpOrderAttr().Get() or []) == ["xformOp:translate"]
            and not xf.TransformMightBeTimeVarying(),
            "BAD_TRANSFORM",
        )
        prim = dest.OverridePrim(path)
        if kind == "deform_mesh@1":
            from . import profile

            old, new, origin = profile.apply(s, dest, op)
        elif kind == "translate@1":
            attr = p.GetAttribute("xformOp:translate")
            require(
                attr.GetTypeName() == Sdf.ValueTypeNames.Double3 and not attr.GetNumTimeSamples(),
                "BAD_TRANSFORM",
            )
            old = list(attr.Get() * unit)
            new = op["center"]
            prim.CreateAttribute("xformOp:translate", Sdf.ValueTypeNames.Double3, False).Set(
                Gf.Vec3d(*new) / unit
            )
        else:
            attr = G.Imageable(p).GetVisibilityAttr()
            require(
                not attr.GetNumTimeSamples()
                and set(p.GetVariantSet("displayState").GetVariantNames()) == {"hidden", "shown"},
                "BAD_SCOPE",
            )
            old = attr.Get()
            new = op["value"]
            prim.GetVariantSet("displayState").SetVariantSelection(
                "shown" if new == "inherited" else "hidden"
            )
        if kind != "deform_mesh@1":
            origin = source(attr)
        require(old != new, "NO_CHANGE")
    return dest.GetRootLayer().ExportToString(), [
        dict(
            path=path,
            kind=kind,
            old=old,
            new=new,
            source=origin,
            metersPerUnit=unit,
            space="parent",
            revision=revision,
            closure=closure_id,
        )
    ]


def verify(old, new, data, spec):
    op = data["ops"][0]
    path = op["target"]
    text, ev = derive(old, spec, [op], data["expected"], data["closure"])
    patch = Path(new.GetRootLayer().realPath).parent / data["patch"]
    require(
        text == patch.read_text() and ev == data["evidence"] and metadata(old) == metadata(new),
        "INTEGRITY",
    )
    p = new.GetPrimAtPath(path)
    m = G.Mesh(p.GetChild("Visual"))
    unit = G.GetStageMetersPerUnit(new)
    if "center" in op:
        a = p.GetAttribute("xformOp:translate")
        require(
            Gf.IsClose(a.Get() * unit, Gf.Vec3d(*op["center"]), 1e-7)
            and Path(a.GetPropertyStack()[0].layer.realPath).name == patch.name,
            "BAD_TRANSFORM",
        )
    if op["kind"] in ("create_profile_mesh@1", "deform_mesh@1"):
        from . import profile

        profile.verify(new, m, patch, ev[0]["new"])
        if op["kind"] == "deform_mesh@1":
            prev = old.GetPrimAtPath(path)
            require(
                prev.GetAttribute("xformOp:translate").Get()
                == p.GetAttribute("xformOp:translate").Get()
                and prev.GetChild("Visual").GetAttribute("points").Get() != m.GetPointsAttr().Get(),
                "INTEGRITY",
            )
    elif "size" in op:
        shape = box(op["size"], unit)
        for k, v in shape.items():
            actual = m.GetPrim().GetAttribute(k).Get()
            require(
                len(actual) == len(v)
                and all(
                    Gf.IsClose(Gf.Vec3d(x), Gf.Vec3d(*y), 1e-5) if isinstance(y, list) else x == y
                    for x, y in zip(actual, v)
                ),
                "BAD_GEOMETRY",
            )
    else:
        prev = old.GetPrimAtPath(path)
        require(
            G.Mesh(prev.GetChild("Visual")).GetPointsAttr().Get() == m.GetPointsAttr().Get(),
            "INTEGRITY",
        )
        require(
            p.GetAttribute("physics:mass").Get() == prev.GetAttribute("physics:mass").Get(),
            "INTEGRITY",
        )
    if "value" in op:
        require(G.Imageable(p).ComputeVisibility() == op["value"], "BAD_VISIBILITY")
    return dict(
        changes=ev,
        checks=["exact patch", "geometry", "source", "units"],
        V0="PASS",
        V1="NOT_RUN",
        V2="NOT_RUN",
        V3="NOT_RUN",
    )
