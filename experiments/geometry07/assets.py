"""Procedural coupons, separate from managed publishing. Rigid part placement is Z-up SI."""

import sys, json, time, hashlib
from pathlib import Path
from dataclasses import replace
from physical import support
from pxr import Usd, UsdGeom as G, UsdLux as L, Gf
import numpy as np
from hitchcock.geometry.shapes import padded, outline, sweep, loft, revolve
from hitchcock.geometry.model import CurveData, frame
from hitchcock.geometry.kernels import trace, SpatialQuery, far
from hitchcock.geometry.edit import field, deform, chart, seam, refine, proxy, uv_metrics
from hitchcock.geometry.topology import analyze
from hitchcock.geometry.usd import write_mesh, verify_mesh


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parts():
    # Nominal layouts from the Phase 1 measurements. The side clearance is 0.22955 m.
    w = 0.5743
    layouts = {}
    for n, target in [(2, 1.6167), (3, 2.2), (4, 2.7833)]:
        x = (np.arange(n) - (n - 1) / 2) * (w + 0.009)
        total = x[-1] - x[0] + w + 0.4591
        assert (
            abs(total - target) < 0.0005
            and np.allclose(np.diff(x) - w, 0.009, atol=1e-9)
            and np.allclose(-x, x[::-1])
        )
        layouts[n] = dict(x=x.tolist(), width=total, gap=0.009)
    seat = padded(w, 0.7004, 0.149, 0.08, 0.04, 0.010, "Seat")
    lo, hi = seat.extent
    assert (
        np.allclose(hi - lo, [w, 0.7004, 0.159], atol=0.0005)
        and abs(0.291 + hi[2] - lo[2] - 0.450) < 0.0005
    )
    ring = list(range(22 * 80, 23 * 80))
    q = refine(seat, 1, [ring])
    assert np.array_equal(q["mesh"].points[: len(seat.points)], seat.points)
    original = seam(seat, ring, 0.009)
    stitches = seam(q["mesh"], q["paths"][0], 0.009)
    np.testing.assert_allclose(original["stitches"], stitches["stitches"], atol=1e-9, rtol=1e-8)
    back = padded(w, 0.135, 0.48, 0.056, 0.032, part="Back")
    slope = np.tan(np.deg2rad(10))
    back = deform(back, (back.points[:, 2] + 0.24) / 0.48, [0, 1, 0], 0.48 * slope)
    tilt = np.rad2deg(
        np.arctan(
            (
                back.points[back.points[:, 2] > 0.2399, 1].mean()
                - back.points[back.points[:, 2] < -0.2399, 1].mean()
            )
            / 0.48
        )
    )
    assert abs(tilt - 10) < 0.01
    arm = padded(0.18, 0.81, 0.36, 0.075, 0.048, part="Arm")
    assert abs(arm.extent[1, 2] + 0.47 - 0.65) < 1e-9
    foot = revolve([[0, 0.046], [0.24, 0.065]], 24, "Foot")
    # One section, visible piping on the straight front edge.
    path = seat.points[22 * 80 + 49 : 22 * 80 + 60]
    pipe = sweep(CurveData(path), 0.003, 12, "Piping")
    pieces = [
        (seat, (-0.78, 0, 0.3655)),
        (back, (-0.78, 0.247, 0.61)),
        (arm, (-1.17, 0, 0.47)),
        (foot, (-0.99, -0.28, 0.12)),
        (pipe, (-0.78, -0.006, 0.3655)),
    ]
    post = chart(
        loft(outline(0.18, 0.24, 0.04), [[0, 0, 0, 1], [0, 0, 0.52, 1]], part="PostL"),
        "profile",
        80,
    )
    mask = field("ease", post.points[:, 2] / 0.52)
    right = replace(deform(post, mask, [0, 0, 1], 0.06), part="PostR")
    duct = sweep(
        CurveData(
            [
                [0, 0, 0],
                [0, 0, 0.17],
                [0.14, 0, 0.31],
                [0.48, 0, 0.31],
                [0.62, 0, 0.17],
                [0.62, 0, 0.06],
            ]
        ),
        0.044,
        24,
        "Pipe",
    )
    z = np.linspace(0, 0.68, 51)
    tank = chart(
        revolve(np.c_[z, 0.137 + 0.01 * np.sin(2 * np.pi * z / 0.68)], 128, "Vessel"),
        "profile",
        128,
    )
    pieces.extend(
        [
            (post, (0.12, 0, 0.15)),
            (right, (0.74, 0, 0.15)),
            (support(), (0.43, 0, 0.09)),
            (duct, (0.12, 0, 0.67)),
            (tank, (1.14, 0, 0.12)),
        ]
    )
    cage = replace(support(), part="Cage")
    c = [(0, 1, 0.5), (1, 2, 3.0)]
    baked = replace(far(cage, 2, c), part="Bake")
    return layouts, tilt, stitches, pieces, [(cage, (-0.38, 0, 0)), (baked, (0.38, 0, 0))], c


def make(out):
    out.mkdir()
    f = out / "fixtures2"
    f.mkdir()
    layouts, tilt, stitches, pieces, pair, c = parts()
    report = dict(
        layouts=layouts,
        tilt=tilt,
        stitches=len(stitches["stitches"]),
        pitch=stitches["pitch"],
        samples={},
    )
    for name, items, axis, mpu in [
        ("coupon", pieces, "Y", 1.0),
        ("equivalent", pieces, "Z", 0.01),
        ("pair", pair, "Y", 1.0),
    ]:
        path = (f if axis == "Y" else out) / (name + ".usda")
        start = time.monotonic()
        s = Usd.Stage.CreateNew(str(path))
        s.SetDefaultPrim(G.Xform.Define(s, "/World").GetPrim())
        G.SetStageMetersPerUnit(s, mpu)
        G.SetStageUpAxis(s, axis)
        s.SetTimeCodesPerSecond(24 if axis == "Y" else 30)
        s.SetFramesPerSecond(s.GetTimeCodesPerSecond())
        if axis == "Y":
            cam = G.Camera.Define(s, "/World/Cameras/Front")
            cam.CreateFocalLengthAttr(45.0)
            cam.CreateHorizontalApertureAttr(27.0)
            cam.CreateVerticalApertureAttr(15.1875)
            cam.CreateClippingRangeAttr(Gf.Vec2f(0.1, 100))
            cam.AddTranslateOp().Set(
                Gf.Vec3d(0, 1.56, 5.1) if name == "coupon" else Gf.Vec3d(0, 0.64, 2.6)
            )
            cam.AddRotateXOp().Set(-12 if name == "coupon" else -14)
            key = L.DistantLight.Define(s, "/World/Lights/Key")
            key.CreateIntensityAttr(3.0)
            key.CreateNormalizeAttr(True)
            key.AddRotateXYZOp().Set(Gf.Vec3f(-30, 20, 0))
        kwargs = {}
        for m, loc in items:
            parent = "/World/Props/" + m.part
            xf = G.Xform.Define(s, parent)
            xf.AddTranslateOp().Set(Gf.Vec3d(*frame([loc], axis, mpu)[0]))
            obj = G.Mesh.Define(s, parent + "/Visual")
            kw = kwargs[m.part] = (
                dict(cage=True, creases=c)
                if m.part == "Cage"
                else dict(
                    smooth=m.part in ("Seat", "Arm", "Back", "Vessel", "Bake", "Pipe", "Piping")
                )
            )
            write_mesh(obj, m, axis, mpu, **kw)
            color = (0.68, 0.24, 0.09) if loc[0] < 0 else (0.08, 0.42, 0.55)
            if m.part in ("Pipe", "Foot", "Piping"):
                color = (0.85, 0.54, 0.12)
            obj.CreateDisplayColorAttr([Gf.Vec3f(*color)])
        s.GetRootLayer().Save()
        path.chmod(0o444)
        elapsed = time.monotonic() - start
        start = time.monotonic()
        del s, xf, obj
        s = Usd.Stage.Open(str(path))
        assert (
            s
            and not s.GetCompositionErrors()
            and G.GetStageUpAxis(s) == axis
            and G.GetStageMetersPerUnit(s) == mpu
        )
        rows = {}
        for m, loc in items:
            parent = "/World/Props/" + m.part
            obj = G.Mesh.Get(s, parent + "/Visual")
            verify_mesh(obj, m, axis, mpu, **kwargs[m.part])
            xyz = G.Xformable(s.GetPrimAtPath(parent)).GetLocalTransformation().ExtractTranslation()
            np.testing.assert_allclose(
                frame([list(xyz)], axis, mpu, inverse=True), [loc], atol=1e-9
            )
            pts = frame(np.asarray(obj.GetPointsAttr().Get()), axis, mpu, inverse=True)
            read = replace(m, points=pts)
            t = analyze(read)
            assert t.closed and t.components == 1
            if m.part == "Vessel":
                assert 10000 <= len(t.triangles) <= 50000
            p = proxy(m, "box")
            ray = SpatialQuery(name, (read.digest,), [[0.01, 0.01, 2]], [[0, 0, -1]])
            hit = trace([read], ray, name)["hits"][0]
            if m.part in ("Seat", "Vessel", "Support"):
                assert hit
            rows[m.part] = dict(
                hash=m.digest,
                read=read.digest,
                location=loc,
                triangles=len(t.triangles),
                points=len(pts),
                faces=len(m.faces),
                volume=t.volume,
                extent=t.extent.tolist(),
                boxRatio=p.volume_ratio,
                uv=uv_metrics(m) if m.st else None,
                ray=hit,
            )
        report["samples"][name] = dict(
            parts=rows,
            sha=sha(path),
            bytes=path.stat().st_size,
            write=elapsed,
            verify=time.monotonic() - start,
        )
        print(name, elapsed, time.monotonic() - start, flush=True)
    for k, a in report["samples"]["coupon"]["parts"].items():
        b = report["samples"]["equivalent"]["parts"][k]
        np.testing.assert_allclose(a["extent"], b["extent"], atol=2e-6, rtol=2e-6)
        assert a["hash"] == b["hash"]
        if a["ray"]:
            assert abs(a["ray"]["distance"] - b["ray"]["distance"]) < 1e-5
    (out / "assets.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    make(Path(sys.argv[1]))
