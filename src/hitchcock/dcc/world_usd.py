"""Bounded local USDA composition and box opinions for the existing USD authority."""

import math
from pathlib import Path
import re
from pxr import Gf, Sdf, Usd, UsdGeom as G, UsdPhysics as P, UsdSemantics as Sem
from ..protocol import require
from ..sdk_identity import digest, BUILD_ID
from ..world import box, key
from .authoring import protected, guard


def closure(folder: Path, root: str) -> dict:
    """Only flat local text layers. Resolve no payload, expression or external binary."""
    pending = [root]
    seen = {}
    while pending:
        name = pending.pop()
        require(
            isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}\.usda", name), "BAD_PATH"
        )
        if name in seen:
            continue
        require(len(seen) < 40, "RESOURCE_LIMIT")
        path = folder / name
        protected(path, 262144)
        text = path.read_text()
        require(
            text.startswith("#usda 1.0")
            and "payload" not in text
            and "`" not in text
            and "@@@" not in text
            and "clips =" not in text,
            "UNSUPPORTED_COMPOSITION",
        )
        layer = Sdf.Layer.OpenAsAnonymous(str(path))
        require(layer, "BAD_LAYER")
        refs = set(layer.GetExternalReferences()) | set(layer.GetCompositionAssetDependencies())
        require(set(re.findall("@([^@]+)@", text)) <= refs, "UNSUPPORTED_ASSET")
        pending.extend(refs)
        seen[name] = digest(path)
    return seen


def open_stage(folder, root):
    files = closure(folder, root)
    stage = Usd.Stage.Open(str(folder / root), load=Usd.Stage.LoadNone)
    require(stage and not stage.GetCompositionErrors(), "COMPOSITION_ERROR")
    require(
        all(
            l.anonymous or (Path(l.realPath).parent == folder and Path(l.realPath).name in files)
            for l in stage.GetUsedLayers()
        ),
        "BAD_RESOLVER",
    )
    for layer in stage.GetUsedLayers():
        layer.SetPermissionToSave(False)
    guard(stage)
    return stage, files


def metadata(s):
    return {
        k: dict(value=s.GetMetadata(k), authored=s.HasAuthoredMetadata(k))
        for k in (
            "upAxis",
            "metersPerUnit",
            "kilogramsPerUnit",
            "framesPerSecond",
            "timeCodesPerSecond",
            "startTimeCode",
            "endTimeCode",
            "defaultPrim",
        )
    }


def source(attr):
    stack = attr.GetPropertyStack() if attr else []
    return [dict(layer=Path(p.layer.realPath).name, property=str(p.path)) for p in stack]


def mass(prim):
    attr = prim.GetAttribute("physics:mass")
    return attr.Get() if attr and attr.HasAuthoredValueOpinion() else None


def context(s, spec, revision, files):
    items = {}
    cache = G.BBoxCache(Usd.TimeCode.Default(), ["default", "render"])
    for name in spec["targets"]:
        p = s.GetPrimAtPath(name)
        require(p and p.IsA(G.Xform), "BAD_PRIM")
        mesh = p.GetChild("Visual")
        limits = cache.ComputeWorldBound(p).ComputeAlignedRange()
        value = mass(p)
        items[name] = dict(
            type=p.GetTypeName(),
            mass=value,
            massSource=source(p.GetAttribute("physics:mass")),
            provenance="AUTHORED" if value is not None else "UNKNOWN",
            local=[list(r) for r in G.Xformable(p).GetLocalTransformation()],
            world=[
                list(r) for r in G.Xformable(p).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
            ],
            bounds=None if limits.IsEmpty() else [list(limits.GetMin()), list(limits.GetMax())],
            extent=[list(v) for v in G.Mesh(mesh).GetExtentAttr().Get()] if mesh else None,
            pointsSource=source(mesh.GetAttribute("points")) if mesh else [],
            labels={
                str(a.GetName()): list(a.Get())
                for a in p.GetAttributes()
                if str(a.GetName()).startswith("semantics:labels:") and a.Get() is not None
            },
            stack=[Path(r.layer.realPath).name for r in p.GetPrimStack()],
        )
    return dict(
        project=spec["id"],
        asset=spec.get("asset"),
        projectType=spec["type"],
        extensions=spec["extensions"],
        revision=revision,
        root=Path(s.GetRootLayer().realPath).name,
        session="anonymous",
        editTarget=Path(s.GetEditTarget().GetLayer().realPath).name,
        resolver=spec["resolver"],
        dependencies=files,
        closure=key([spec, files]),
        metadata=metadata(s),
        items=items,
        variants={
            str(p.GetPath()): dict(p.GetVariantSets().GetAllVariantSelections())
            for p in s.Traverse()
            if p.GetVariantSets().GetNames()
        },
    )


def physics(prim, dest, op, mpu, kg, rev, spec, closure_id):
    proposal = op["physics"]
    previous = mass(prim)
    prior = source(prim.GetAttribute("physics:mass"))
    ev = dict(
        project=spec["id"],
        asset=spec.get("asset"),
        prim=op["target"],
        revision=rev,
        field="physics:mass",
        type="float",
        unit="kg",
        frame="local",
        prior=prior,
        sourceDigest=closure_id,
        author="synthetic-fixture",
        reviewer=spec["reviewer"],
        synthetic=True,
        review="REVIEW_REQUIRED",
        solverInput=False,
        uncertainty=None,
        kind="UNKNOWN" if previous is None else "AUTHORED",
        value=None if previous is None else previous * kg,
    )
    if proposal is None:
        require(
            not prim.GetChild("Collider")
            and not prim.GetAttribute("physics:diagonalInertia").HasAuthoredValueOpinion(),
            "REVIEW_REQUIRED",
        )
        return ev
    require(
        type(proposal) is dict
        and set(proposal) == {"assumption", "kg", "label", "source"}
        and proposal["assumption"] == "solid-uniform-local"
        and proposal["label"] in ("box", "support"),
        "INVALID_INPUT",
    )
    value = proposal["kg"]
    if previous is not None:
        require(value is None and proposal["source"] == "authored", "MASS_OVERRIDE")
        value = previous * kg
    else:
        require(value is not None and proposal["source"] == "synthetic-test", "REVIEW_REQUIRED")
    require(type(value) in (float, int) and 0 < value <= 1e5 and math.isfinite(value), "BAD_MASS")
    lengths = op["size"]
    inertia = [value * sum(t * t for j, t in enumerate(lengths) if j != i) / 12 for i in range(3)]
    api = P.MassAPI.Apply(dest)
    if previous is None:
        api.CreateMassAttr(value / kg)
    api.CreateCenterOfMassAttr(Gf.Vec3f(0))
    api.CreatePrincipalAxesAttr(Gf.Quatf(1))
    api.CreateDiagonalInertiaAttr(Gf.Vec3f(*(n / (kg * mpu**2) for n in inertia)))
    collider = G.Cube.Define(dest.GetStage(), op["target"] + "/Collider")
    collider.CreatePurposeAttr("proxy")
    collider.CreateVisibilityAttr("invisible")
    collider.CreateSizeAttr(1.0)
    collider.AddScaleOp().Set(Gf.Vec3f(*(v / mpu for v in lengths)))
    P.CollisionAPI.Apply(collider.GetPrim()).CreateCollisionEnabledAttr(True)
    Sem.LabelsAPI.Apply(dest, "category").CreateLabelsAttr([proposal["label"]])
    ev.update(
        value=value,
        kind="AUTHORED",
        source=proposal["source"],
        assumption=proposal["assumption"],
        inertia=dict(
            kind="DERIVED",
            frame="local",
            unit="kg m^2",
            value=inertia,
            formula="m*(side1^2+side2^2)/12",
            inputs=[value, lengths],
        ),
    )
    return ev


def properties(s, path):
    result = {}
    for sub in ("", "/Visual", "/Collider"):
        prim = s.GetPrimAtPath(path + sub)
        if prim:
            for a in prim.GetAuthoredAttributes():
                v = a.Get()
                result[str(a.GetPath())] = dict(
                    type=str(a.GetTypeName()), value=str(v), sources=source(a)
                )
    return result


def derive(s, spec, ops, revision, closure_id):
    meta = metadata(s)
    require(
        all(
            meta[k]["authored"]
            for k in ("upAxis", "metersPerUnit", "timeCodesPerSecond", "framesPerSecond")
        )
        and meta["upAxis"]["value"] in ("Y", "Z"),
        "BAD_UNIT",
    )
    unit = G.GetStageMetersPerUnit(s)
    kg = P.GetStageKilogramsPerUnit(s)
    patch = Usd.Stage.CreateInMemory()
    evidence = []
    require(len({o["target"] for o in ops}) == len(ops), "DUPLICATE_ID")
    for op in ops:
        path = op["target"]
        require(
            path in spec["targets"] and Sdf.Path(path).IsAbsoluteRootOrPrimPath() and path != "/",
            "BAD_SCOPE",
        )
        prim = s.GetPrimAtPath(path)
        require(
            prim
            and prim.IsA(G.Xform)
            and not prim.IsInstanceProxy()
            and not prim.IsInstance()
            and not prim.GetVariantSets().GetNames(),
            "BAD_PRIM",
        )
        require(
            all(
                str(t.GetOpName()) == "xformOp:translate"
                for t in G.Xformable(prim).GetOrderedXformOps()
            ),
            "UNSUPPORTED_TRANSFORM",
        )
        ancestor = prim.GetParent()
        while not ancestor.IsPseudoRoot():
            require(
                not G.Xformable(ancestor) or not G.Xformable(ancestor).GetOrderedXformOps(),
                "UNSUPPORTED_TRANSFORM",
            )
            ancestor = ancestor.GetParent()
        matrix = G.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
        require(
            matrix.RemoveScaleShear() == matrix
            and matrix.ExtractRotationMatrix() == Gf.Matrix3d(1)
            and not G.Xformable(prim).TransformMightBeTimeVarying(),
            "UNSUPPORTED_TRANSFORM",
        )
        for child, typ in [("Visual", G.Mesh), ("Collider", G.Cube)]:
            obj = prim.GetChild(child)
            require(
                not obj or (obj.IsA(typ) and obj.GetCustomDataByKey("worldManaged") == True),
                "BAD_SCOPE",
            )
        dest = patch.OverridePrim(path)
        G.Xformable(dest).AddTranslateOp().Set(Gf.Vec3d(*(v / unit for v in op["center"])))
        mesh = G.Mesh.Define(patch, path + "/Visual")
        mesh.GetPrim().SetCustomDataByKey("worldManaged", True)
        mesh.CreateSubdivisionSchemeAttr("none")
        mesh.CreateDisplayColorAttr([Gf.Vec3f(0.08, 0.36, 0.86)])
        for field, data in box(op["size"], unit).items():
            require(mesh.GetPrim().GetAttribute(field).Set(data), "COMPUTE_ERROR")
        if op["physics"] is not None:
            require(P.StageHasAuthoredKilogramsPerUnit(s) and kg > 0, "BAD_UNIT")
        evidence.append(physics(prim, dest, op, unit, kg, revision, spec, closure_id))
        if dest.GetChild("Collider"):
            dest.GetChild("Collider").SetCustomDataByKey("worldManaged", True)
    return patch.GetRootLayer().ExportToString(), evidence


def compose(s, patch, previous):
    layer = Sdf.Layer.CreateAnonymous(".usda")
    for k, v in s.GetPseudoRoot().GetAllAuthoredMetadata().items():
        if k not in ("subLayers", "subLayerOffsets"):
            layer.pseudoRoot.SetInfo(k, v)
    layer.subLayerPaths = [patch, previous]
    return layer.ExportToString()


def verify_patch(old, new, manifest):
    require(metadata(new) == metadata(old), "METADATA_DRIFT")
    unit = G.GetStageMetersPerUnit(new)
    kg = P.GetStageKilogramsPerUnit(new)
    reports = []
    changes = []
    for op, ev in zip(manifest["ops"], manifest["evidence"], strict=True):
        name = op["target"]
        prim = new.GetPrimAtPath(name)
        mesh = G.Mesh(prim.GetChild("Visual"))
        pts = mesh.GetPointsAttr().Get()
        counts = mesh.GetFaceVertexCountsAttr().Get()
        ids = mesh.GetFaceVertexIndicesAttr().Get()
        require(
            len(pts) == 8
            and list(counts) == [4] * 6
            and set(ids) == set(range(8))
            and len(ids) == 24
            and all(len(set(ids[i : i + 4])) == 4 for i in range(0, 24, 4)),
            "TOPOLOGY",
        )
        require(source(mesh.GetPointsAttr())[0]["layer"] == manifest["patch"], "WRONG_TARGET")
        bounds = G.PointBased.ComputeExtent(pts)
        require(list(bounds) == list(mesh.GetExtentAttr().Get()), "BAD_EXTENT")

        def check(field, actual, want, tol=1e-6, name=name):
            require(
                len(actual) == len(want)
                and all(
                    math.isclose(a, b, rel_tol=2e-6, abs_tol=tol) for a, b in zip(actual, want)
                ),
                "INVALID_" + field,
            )
            reports.append(
                dict(
                    check=field,
                    prim=name,
                    status="PASS",
                    actual=actual,
                    expected=want,
                    absTol=tol,
                    relTol=2e-6,
                    severity="error",
                    source=manifest["patch"],
                    revision=manifest["expected"],
                    backend=BUILD_ID,
                )
            )

        size = [(bounds[1][i] - bounds[0][i]) * unit for i in range(3)]
        check("SIZE", size, op["size"])
        check(
            "CENTER",
            [v * unit for v in G.Xformable(prim).GetLocalTransformation().ExtractTranslation()],
            op["center"],
        )
        if "inertia" in ev:
            proxy = prim.GetChild("Collider")
            require(
                proxy.HasAPI(P.CollisionAPI)
                and G.Imageable(proxy).GetPurposeAttr().Get() == "proxy"
                and G.Imageable(proxy).GetVisibilityAttr().Get() == "invisible"
                and G.Cube(proxy).GetSizeAttr().Get() == 1,
                "COLLIDER",
            )
            coverage = (
                G.BBoxCache(Usd.TimeCode.Default(), ["proxy"], False, True)
                .ComputeRelativeBound(proxy, prim)
                .ComputeAlignedRange()
            )
            check("COVERAGE", [v * unit for v in coverage.GetSize()], size)
            check("PROXY_CENTER", [v * unit for v in coverage.GetMidpoint()], [0.0, 0.0, 0.0])
            check("COM", list(P.MassAPI(prim).GetCenterOfMassAttr().Get()), [0.0, 0.0, 0.0])
            require(
                list(Sem.LabelsAPI(prim, "category").GetLabelsAttr().Get())
                == [op["physics"]["label"]],
                "LABEL",
            )
            check("MASS", [mass(prim) * kg], [ev["value"]])
            x, y, z = size
            check(
                "INERTIA",
                [v * kg * unit**2 for v in P.MassAPI(prim).GetDiagonalInertiaAttr().Get()],
                [ev["value"] * w / 12 for w in (y * y + z * z, x * x + z * z, x * x + y * y)],
                1e-10,
            )
        before = properties(old, name)
        for attr, value in properties(new, name).items():
            if before.get(attr) != value:
                changes.append(
                    dict(
                        path=attr,
                        before=before.get(attr),
                        after=value,
                        override=attr in before,
                        op="box",
                        space="local stage units",
                    )
                )
    return dict(changes=changes, checks=reports, V0="PASS", V1="PASS", V2="NOT_RUN", V3="NOT_RUN")
