"""Independent re-read of frozen runs. No authoring imports, no viewport fallback."""

import hashlib
import json
import math
from pathlib import Path
import sys

from pxr import Usd, UsdGeom, UsdPhysics, UsdSemantics


def read(p: Path) -> dict:
    return json.loads(p.read_bytes())


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(run: Path, task: str, scale: float) -> dict:
    root = run / "projects" / task
    history = read(root / "current.json")["history"]
    assert [r["revision"] for r in history] == [0, 1, 2, 3]
    assert [r["parent"] for r in history] == [None, 0, 1, 2]
    assert history[1]["files"] == history[3]["files"] != history[2]["files"]
    spec = read(root.parent / ("project-" + task + ".json"))
    evidence = []
    for rev, phase in enumerate(["before", "after", "rollback"], 1):
        record = history[rev]
        check = run / (task + "-" + phase)
        v = read(check / "viewport.json")
        assert v["frame"] == sha(check / "frame.png")
        assert v["layers"] == record["files"] and v["root"] == record["root"]
        assert all(sha(root / path) == h for path, h in record["files"].items())
        assert history[0]["files"].items() <= record["files"].items()
        s = Usd.Stage.Open(str(root / record["root"]), load=Usd.Stage.LoadNone)
        assert not s.GetCompositionErrors()
        u, rate, axis = (1.0, 24, "Y") if task == "rack" else (0.01, 30, "Z")
        assert UsdGeom.GetStageMetersPerUnit(s) == u and UsdGeom.GetStageUpAxis(s) == axis
        assert s.GetTimeCodesPerSecond() == rate == s.GetFramesPerSecond()
        assert bool(s.GetDefaultPrim()) == (task == "rack")
        width = scale * (1.55 if rev == 2 else 1.1)
        sides = [width, 0.9, 0.6] if axis == "Y" else [width, 0.6, 0.9]
        for i, target in enumerate(spec["targets"]):
            obj = s.GetPrimAtPath(target)
            parent = obj.GetParent()
            assert parent.GetCustomDataByKey("foreign:override") == "director"
            assert parent.GetAttribute("foreign:pulse").Get(rate) == 8
            if axis == "Z":
                assert parent.GetAttribute("foreign:finish").Get() == "dark"
            assert list(UsdSemantics.LabelsAPI(obj, "legacy").GetLabelsAttr().Get()) == ["keep"]
            mesh = UsdGeom.Mesh(obj.GetChild("Visual"))
            pts = mesh.GetPointsAttr().Get()
            assert len(pts) == len(set(map(tuple, pts))) == 8
            assert all(abs(abs(pt[j] * u) - sides[j] / 2) < 1e-6 for pt in pts for j in range(3))
            ids = mesh.GetFaceVertexIndicesAttr().Get()
            for n in range(0, 24, 4):
                a, b, c, _ = (pts[k] for k in ids[n : n + 4])
                from pxr import Gf

                assert Gf.Dot(Gf.Cross(b - a, c - a), a) > 0
            x = UsdGeom.Xformable(obj).GetLocalTransformation().ExtractTranslation()[0]
            assert abs(x * u - (-0.95 + 1.9 * i)) < 1e-6
            mass = obj.GetAttribute("physics:mass")
            if i == 1 and rev != 2:
                assert not mass.HasAuthoredValueOpinion() and not obj.GetChild("Collider")
                continue
            kg = 2 + i
            assert mass.Get() == kg
            if i == 0:
                assert Path(mass.GetPropertyStack()[0].layer.realPath).name == "original.usda"
            inertia = UsdPhysics.MassAPI(obj).GetDiagonalInertiaAttr().Get()
            for j, val in enumerate(inertia):
                analytic = kg * (sum(a * a for a in sides) - sides[j] ** 2) / 12
                assert math.isclose(val * u * u, analytic, rel_tol=2e-6, abs_tol=1e-10)
            assert obj.GetChild("Collider").GetAttribute("visibility").Get() == "invisible"
            evidence.append(
                dict(
                    revision=rev,
                    path=target,
                    kg=kg,
                    sides=sides,
                    inertiaSI=[v * u * u for v in inertia],
                )
            )
    return dict(task=task, checks=evidence)


if __name__ == "__main__":
    print(
        json.dumps(
            [verify(Path(sys.argv[1]), t, float(sys.argv[2])) for t in ("rack", "container")]
        )
    )
