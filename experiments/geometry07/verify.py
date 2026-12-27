"""Independent composed USD comparison. Does not import the provider."""

import json, sys, hashlib
from pathlib import Path
import numpy as np
from pxr import Usd, UsdGeom as G


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_bytes())


def inspect(store, task):
    d = store / task / task
    spec = load(d.parent / f"project-{task}.json")
    parent = spec["allowed"]
    rows = load(d / "current.json")["history"]
    out = []
    for i, row in enumerate(rows):
        assert row["revision"] == i and row["parent"] == (i - 1 if i else None)
        assert len(row["files"]) <= 40 and all(
            sha(d / name) == h for name, h in row["files"].items()
        )
        assert rows[0]["files"].items() <= row["files"].items()
        if i:
            ticket = load(d.parent / ("approval-" + row["approval"] + ".json"))
            assert ticket["request"] == row["request"] and ticket["expected"] == i - 1
            if "restore" in row["reason"]:
                restore = rows[row["reason"]["restore"]]
                assert (
                    restore["root"] == row["root"]
                    and restore["files"] == row["files"]
                    and ticket["scope"] == [parent, row["root"]]
                )
            else:
                manifest = load(d / (row["reason"]["manifest"] + ".json"))
                assert manifest["files"] == row["files"] and ticket["scope"] == [
                    manifest["ops"][0]["target"]
                ]
        stage = Usd.Stage.Open(str(d / row["root"]))
        assert not stage.GetCompositionErrors() and {
            Path(l.realPath).name for l in stage.GetUsedLayers() if l.realPath
        } == set(row["files"])
        u = G.GetStageMetersPerUnit(stage)
        rate = stage.GetTimeCodesPerSecond()
        axis = G.GetStageUpAxis(stage)
        assert (axis, u, rate) in [
            ("Y", 1, 24),
            ("Z", 0.01, 30),
        ] and stage.GetFramesPerSecond() == rate
        p = stage.GetPrimAtPath(parent)
        assert (
            p.GetCustomDataByKey("foreign:override") == "director"
            and p.GetCustomDataByKey("foreign:note") == "retain"
        )
        assert (
            p.GetAttribute("foreign:pulse").GetTimeSamples() == [0, rate]
            and p.GetAttribute("foreign:pulse").Get(rate) == 8
        )
        if axis == "Z":
            assert p.GetVariantSet("finish").GetVariantSelection() == "dark"
        assert p.GetChild("Foot").IsA(G.Cube)
        mass = stage.GetPrimAtPath(spec["targets"][0]).GetAttribute("physics:mass")
        assert (
            mass.Get() == 2
            and Path(mass.GetPropertyStack()[0].layer.realPath).name == "original.usda"
        )
        objects = {}
        for child in p.GetChildren():
            if not child.GetChild("Visual"):
                continue
            m = G.Mesh(child.GetChild("Visual"))
            pts = m.GetPointsAttr()
            xyz = np.array(pts.Get(), float) * u
            assert (
                not pts.GetNumTimeSamples()
                and np.isfinite(xyz).all()
                and m.GetSubdivisionSchemeAttr().Get() == "none"
            )
            np.testing.assert_allclose(
                np.array(m.GetExtentAttr().Get()) * u,
                [xyz.min(0), xyz.max(0)],
                atol=2e-6,
                rtol=2e-6,
            )
            digest = m.GetPrim().GetCustomDataByKey("hitchcock:geometry")
            if digest:
                recipe = json.loads(m.GetPrim().GetCustomDataByKey("hitchcock:profile"))
                w, depth, height = recipe["size"]
                if axis == "Y":
                    xyz = xyz[:, [0, 2, 1]] * [1, -1, 1]
                np.testing.assert_allclose(
                    [xyz.min(0), xyz.max(0)],
                    [
                        [-w / 2, -depth / 2, -height / 2],
                        [w / 2, depth / 2, height / 2 + recipe["lift"]],
                    ],
                    atol=2e-6,
                    rtol=2e-6,
                )
                assert len(xyz) == 160 and list(m.GetFaceVertexCountsAttr().Get()) == [4] * 80 + [
                    80,
                    80,
                ]
                ids = (
                    [v for j in range(80) for v in (j, (j + 1) % 80, 80 + (j + 1) % 80, 80 + j)]
                    + list(reversed(range(80)))
                    + list(range(80, 160))
                )
                assert list(m.GetFaceVertexIndicesAttr().Get()) == ids
                normals = np.array(m.GetNormalsAttr().Get())
                assert m.GetNormalsInterpolation() == "uniform" and len(normals) == 82
                np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-5, rtol=0)
                st = G.PrimvarsAPI(m).GetPrimvar("st")
                assert (
                    st.GetInterpolation() == "faceVarying"
                    and len(st.Get()) == 322
                    and len(st.GetIndices()) == 480
                )
                assert list(st.GetIndices())[:320] == [
                    v for j in range(80) for v in (j, j + 1, j + 82, j + 81)
                ]
                assert st.Get()[0][0] == 0 and st.Get()[80][0] == 1
            objects[child.GetName()] = dict(
                digest=digest,
                points=sha(Path(pts.GetPropertyStack()[0].layer.realPath)),
                attributes={a.GetName(): str(a.Get()) for a in m.GetPrim().GetAuthoredAttributes()},
                pos=list(child.GetAttribute("xformOp:translate").Get()),
                visible=G.Imageable(child).ComputeVisibility(),
            )
        out.append(objects)
    return out


if __name__ == "__main__":
    root, task, *other = sys.argv[1:]
    a = inspect(Path(root) / "world-lab", task)
    if other:
        assert a == inspect(Path(root) / "world-lab", other[0])
        assert len(a) == 9 and a[2] == a[4] and a[3] == a[5] and a[6] == a[8]
        assert (
            a[3]["Loft_A"] == a[6]["Loft_A"]
            and a[5]["Box_B"] != a[6]["Box_B"]
            and a[7]["Box_B"]["visible"] == "invisible"
        )
    else:
        assert len(a) == 6 and a[2] == a[4] and a[3] == a[5]
    first, second = a[2]
    assert (
        a[2][second] == a[3][second]
        and a[2][first]["pos"] == a[3][first]["pos"]
        and a[2][first]["digest"] != a[3][first]["digest"]
    )
    print(json.dumps([{k: (v["digest"], v["points"]) for k, v in row.items()} for row in a]))
