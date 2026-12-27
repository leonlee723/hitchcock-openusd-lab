"""Unpublished data handoff through the existing 0.6B box validator."""

from pathlib import Path
import json, sys

sys.path.insert(0, str(Path.cwd() / "src"))
from pxr import Usd, UsdGeom as G, UsdPhysics as P, Sdf
import numpy as np
from hitchcock.dcc import world_usd as existing
from hitchcock.geometry.usd import write_mesh, verify_mesh, write_curve, write_collision
from hitchcock.geometry.model import MeshData, frame, CurveData
from hitchcock.geometry.shapes import loft, outline
from hitchcock.geometry.edit import proxy, chart
from hitchcock.geometry.kernels import far
from hitchcock.world import key, box
from hitchcock.protocol import Failure


def support():
    raw = box([0.5, 0.125, 0.25], 1.0)
    return MeshData(
        frame(raw["points"], "Y", 1.0, inverse=True),
        np.array(raw["faceVertexIndices"]).reshape(-1, 4).tolist(),
        "Support",
    )


def run(d):
    d.mkdir()
    s = Usd.Stage.CreateNew(str(d / "base.usda"))
    G.SetStageMetersPerUnit(s, 1)
    G.SetStageUpAxis(s, "Y")
    P.SetStageKilogramsPerUnit(s, 1)
    s.SetTimeCodesPerSecond(24)
    s.SetFramesPerSecond(24)
    target = "/World/Support"
    prim = G.Xform.Define(s, target).GetPrim()
    prim.CreateAttribute("foreign:note", Sdf.ValueTypeNames.String).Set("retain")
    s.GetRootLayer().Save()
    (d / "base.usda").chmod(0o444)
    m = support()
    value = proxy(m, "box")
    spec = dict(id="physical", reviewer="fixture", targets=[target])
    source = key(existing.closure(d, "base.usda"))
    op = dict(
        target=target,
        size=abs(frame([value.size], "Y", 1)[0]).tolist(),
        center=[0.0, 0.0, 0.0],
        physics=None,
    )
    _, unknown = existing.derive(s, spec, [op], 0, source)
    assert unknown[0]["kind"] == "UNKNOWN"
    op["physics"] = dict(
        assumption="solid-uniform-local", kg=None, label="support", source="synthetic-test"
    )
    try:
        existing.derive(s, spec, [op], 0, source)
    except Failure as e:
        assert e.code == "REVIEW_REQUIRED"
    else:
        raise AssertionError
    op["physics"]["kg"] = 2.0
    text, ev = existing.derive(s, spec, [op], 0, source)
    (d / "patch.usda").write_text(text)
    (d / "entry.usda").write_text(existing.compose(s, "patch.usda", "base.usda"))
    new = Usd.Stage.Open(str(d / "entry.usda"))
    report = existing.verify_patch(
        s, new, dict(expected=0, ops=[op], evidence=ev, patch="patch.usda")
    )
    v = G.Mesh.Get(new, target + "/Visual")
    read = MeshData(
        frame(np.asarray(v.GetPointsAttr().Get()), "Y", 1, inverse=True),
        np.array(v.GetFaceVertexIndicesAttr().Get()).reshape(-1, 4).tolist(),
        "Support",
    )
    assert (
        read.digest == value.source
        and ev[0]["sourceDigest"] == source
        and new.GetPrimAtPath(target).GetAttribute("foreign:note").Get() == "retain"
    )
    assert new.GetPrimAtPath(target + "/Collider").HasAPI(P.CollisionAPI)
    (d / "handoff.json").write_text(
        json.dumps(dict(geometry=m.digest, evidence=ev, unknown=unknown, checks=report), indent=2)
    )
    print(m.digest, len(report["checks"]))
    for axis, mpu in [("Y", 1.0), ("Z", 0.01)]:
        dest = d / (axis + ".usda")
        stage = Usd.Stage.CreateNew(str(dest))
        G.SetStageUpAxis(stage, axis)
        G.SetStageMetersPerUnit(stage, mpu)
        stage.SetFramesPerSecond(24 if axis == "Y" else 30)
        stage.SetTimeCodesPerSecond(stage.GetFramesPerSecond())
        profile = chart(loft(outline(1, 0.6, 0.1), [[0, 0, 0, 1], [0, 0, 0.2, 1]]), "profile", 80)
        c = [(0, 1, 0.5), (1, 2, 10)]
        samples = [
            ("Cage", m, dict(cage=True, creases=c)),
            ("Bake", far(m, 2, c), dict(smooth=True)),
            ("Profile", profile, {}),
        ]
        for name, mesh, kw in samples:
            write_mesh(G.Mesh.Define(stage, "/World/" + name), mesh, axis, mpu, **kw)
        for kind in ["box", "sphere"]:
            write_collision(stage, "/World/" + kind, m, kind)
        for closed in [True, False]:
            write_curve(stage, "/World/C" + str(closed), CurveData(profile.points[:80], closed))
        stage.GetRootLayer().Save()
        stage = None
        reopened = Usd.Stage.Open(str(dest))
        for name, mesh, kw in samples:
            verify_mesh(G.Mesh.Get(reopened, "/World/" + name), mesh, axis, mpu, **kw)
        for closed in [True, False]:
            curve = G.BasisCurves.Get(reopened, "/World/C" + str(closed))
            assert (
                list(curve.GetCurveVertexCountsAttr().Get()) == [80]
                and curve.GetTypeAttr().Get() == "linear"
                and curve.GetWrapAttr().Get() == ("periodic" if closed else "nonperiodic")
            )
            assert abs(curve.GetWidthsAttr().Get()[0] * mpu - 0.001) < 2e-6
            np.testing.assert_allclose(
                frame(np.asarray(curve.GetPointsAttr().Get()), axis, mpu, inverse=True),
                profile.points[:80],
                atol=2e-6,
                rtol=2e-6,
            )
        for kind in ["box", "sphere"]:
            prim = reopened.GetPrimAtPath("/World/" + kind)
            assert (
                prim.HasAPI(P.CollisionAPI)
                and prim.GetCustomDataByKey("hitchcock:source") == m.digest
                and not prim.HasAPI(P.MassAPI)
            )
        print(axis, mpu, "readback")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
