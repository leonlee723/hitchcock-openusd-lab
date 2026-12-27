"""Independent evidence consumer, run using the official SDK. No World implementation imports."""

import json, hashlib, sys
from pathlib import Path
from pxr import Usd, UsdGeom as G, Gf


def load(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inspect(task):
    d = Path(__file__).resolve().parents[2] / ".lab/world-lab" / task / task
    spec = load(d.parent / ("project-" + task + ".json"))
    parent = spec["allowed"]
    target = parent + "/Box_" + parent.split("/")[-1]
    history = load(d / "current.json")["history"]
    results = []
    for i, row in enumerate(history):
        assert row["revision"] == i and row["parent"] == (i - 1 if i else None)
        assert history[0]["files"].items() <= row["files"].items()
        assert all(sha(d / path) == h for path, h in row["files"].items())
        s = Usd.Stage.Open(str(d / row["root"]))
        assert not s.GetCompositionErrors()
        u = G.GetStageMetersPerUnit(s)
        rate = s.GetTimeCodesPerSecond()
        assert (G.GetStageUpAxis(s), u, rate) in [("Y", 1, 24), ("Z", 0.01, 30)]
        assert bool(s.GetDefaultPrim()) == (u == 1)
        holder = s.GetPrimAtPath(parent)
        assert holder.GetCustomDataByKey("foreign:override") == "director"
        assert holder.GetCustomDataByKey("foreign:note") == "retain"
        assert holder.GetAttribute("foreign:pulse").Get(rate) == 8
        if u < 1:
            assert holder.GetVariantSet("finish").GetVariantSelection() == "dark"
        for j, name in enumerate(spec["targets"]):
            item = s.GetPrimAtPath(name)
            assert list(item.GetAttribute("semantics:labels:legacy").Get()) == ["keep"]
            m = item.GetAttribute("physics:mass")
            if j:
                assert not m.HasAuthoredValueOpinion()
            else:
                assert (
                    m.Get() == 2
                    and Path(m.GetPropertyStack()[0].layer.realPath).name == "original.usda"
                )
        p = s.GetPrimAtPath(target)
        if not p:
            results.append(None)
            continue
        mesh = G.Mesh(p.GetChild("Visual"))
        attr = p.GetAttribute("xformOp:translate")
        points = mesh.GetPointsAttr()
        dims = mesh.GetExtentAttr().Get()
        assert len(points.Get()) == 8 and len(mesh.GetFaceVertexIndicesAttr().Get()) == 24
        assert Gf.IsClose(dims[0], -dims[1], 1e-5)
        results.append(
            dict(
                path=target,
                size=list((dims[1] - dims[0]) * u),
                xyz=list(attr.Get() * u),
                visibility=G.Imageable(p).ComputeVisibility(),
                meshSource=sha(Path(points.GetPropertyStack()[0].layer.realPath)),
                positionSource=sha(Path(attr.GetPropertyStack()[0].layer.realPath)),
                displaySource=sha(
                    Path(p.GetAttribute("visibility").GetPropertyStack()[0].layer.realPath)
                ),
            )
        )
    return results


ui = inspect(sys.argv[1])
direct = inspect(sys.argv[2])
assert len(ui) == 14 and direct == ui[:4] and not ui[0]
assert ui[1]["xyz"] == [0, 0, 0] and ui[2]["xyz"][0] > 0.1
assert all(abs(v - float(sys.argv[3])) < 1e-5 for v in ui[1]["size"])
assert ui[3]["visibility"] == "invisible"
assert ui[4:10] == [ui[2], ui[1], None, ui[1], ui[2], ui[3]]
assert (
    ui[10] == ui[2]
    and ui[11] == ui[3]
    and ui[12]["visibility"] == "inherited"
    and ui[13]["visibility"] == "invisible"
)
assert len({r["meshSource"] for r in ui if r}) == 1
print(json.dumps(dict(ui=ui, direct=direct)))
