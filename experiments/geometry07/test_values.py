import sys
from threading import Event
from dataclasses import replace
import numpy as np
import pytest
from hitchcock.geometry.provider import invoke, Context
from hitchcock.geometry.model import MeshData, CurveData, normal_transform, frame
from hitchcock.geometry.shapes import outline, loft, sweep, frames, padded, revolve, bezier
from hitchcock.geometry.topology import analyze
from hitchcock.geometry.kernels import trace, SpatialQuery, far, igl
from hitchcock.geometry.edit import proxy, deform, refine, chart, seam, field, uv_metrics
from hitchcock import world
from hitchcock.protocol import Failure

square = MeshData([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [[0, 1, 2, 3]])
cube = loft(outline(1, 1), [[0, 0, 0, 1], [0, 0, 1, 1]])


def test_catalog():
    assert len(world.effective()["legacy"]) == 97 and world.effective()["gaps"] == 61
    assert not {"pxr", "bpy", "PySide6"} & sys.modules.keys()
    reg = world.effective(geometry=True)["schema"]["geometry"]
    assert len(reg) == 22
    for k in reg:
        assert not world.resolve(k).tool
    with pytest.raises(Failure):
        world.resolve("geometry.missing@1")
    assert (
        len({invoke("geometry.analyze@1", Context("test"), mesh=cube).digest for i in range(3)})
        == 1
    )


@pytest.mark.parametrize(
    "params",
    [
        dict(permission="publish"),
        dict(frame="world"),
        dict(seconds=0),
        dict(seconds=1e-12),
        dict(version="2"),
        dict(revision="../"),
    ],
)
def test_failure(params):
    with pytest.raises(Failure):
        invoke("geometry.outline@1", replace(Context("a"), **params), width=1, depth=1)


def test_cancel():
    e = Event()
    e.set()
    with pytest.raises(Failure):
        invoke("geometry.outline@1", Context("test", cancel=e), width=1, depth=1)


@pytest.mark.parametrize(
    "f",
    [
        lambda: MeshData([[False, 0, 1]], []),
        lambda: MeshData(np.ones((65537, 3)), []),
        lambda: MeshData(square.points, [[1, 2, 2]]),
        lambda: MeshData(square.points, [[0, 1, 2**64]]),
        lambda: analyze(MeshData(square.points, [[0, 1, 2]])),
        lambda: analyze(MeshData(square.points, [[0, 2, 1, 3]])),
        lambda: analyze(MeshData(square.points, [[0, 1, 2], [2, 1, 0]])),
        lambda: analyze(MeshData([[0, 0, 0], [1, 0, 0], [2, 0, 0]], [[0, 1, 2]])),
        lambda: analyze(
            MeshData(
                [[0, 0, 0], [1, 0, 0], [2, 0, 0], [0, 1, 0], [0, -1, 0]],
                [[0, 1, 3], [1, 0, 4], [0, 1, 2]],
            )
        ),
        lambda: analyze(replace(cube, faces=[cube.faces[0][::-1], *cube.faces[1:]])),
        lambda: analyze(replace(cube, faces=[f[::-1] for f in cube.faces])),
        lambda: normal_transform([[1, 1, 1]], np.diag([-1, 1, 1])),
        lambda: frame(square.points, "Y", 0.001),
        lambda: outline(True, 2),
        lambda: outline(1, 1, 0.5),
        lambda: loft([[0, 0], [1, 0], [0.4, 0.4], [1, 1], [0, 1]], [[0, 0, 0, 1], [0, 0, 1, 1]]),
        lambda: loft([[0, 0], [1, 1], [1, 0], [0, 1]], [[0, 0, 0, 1], [0, 0, 1, 1]]),
        lambda: loft(outline(1, 1), [[0, 0, 0, 1], [0, 0, 0, 1]]),
        lambda: CurveData([[0, 0, 0]] * 2),
        lambda: bezier([[0, 0, 0]] * 4),
        lambda: revolve([[0, 0], [1, 0]]),
        lambda: revolve([[0, 1], [1, 1]], 257),
        lambda: sweep(CurveData([[0, 0, 0], [1, 0, 0], [0.2, 0, 0]]), 0.1),
        lambda: sweep(CurveData([[0, 0, 0], [1, 0, 0], [1, 1, 0]], True), 0.1),
        lambda: sweep(CurveData([[0, 0, 0], [1, 0, 0]]), 0.6),
        lambda: padded(1, 1, 0.1, 0.1, 0.05),
        lambda: far(cube, 3),
        lambda: far(cube, 1, [(0, 2, 1)]),
        lambda: far(cube, 1, [(0, 1, float("nan"))]),
        lambda: far(chart(square, "planar"), 1),
        lambda: far(far(square, 1), 1),
        lambda: refine(square, 1, [[0, 2, 3]]),
        lambda: seam(square, [0, 1, 2, 3], 1e-8),
        lambda: field("pressure", [1], [0], zones=[[0, 0, 0, 1, 1]]),
        lambda: field("ridge", [0], [np.inf]),
        lambda: deform(square, [0, 1, 1, -1], [0, 0, 1], 0.1),
        lambda: deform(square, [0, 1, 1, 0], [1, 0, 0], 2),
        lambda: chart(cube, "planar"),
        lambda: chart(cube, "profile", 3),
        lambda: uv_metrics(replace(square, st=(np.zeros((4, 2)), [0, 1, 2, 3]))),
        lambda: square.attribute("uniform", [1, 2]),
        lambda: proxy(square, "box"),
        lambda: proxy(cube, "capsule"),
    ],
)
def test_reject(f):
    with pytest.raises(ValueError):
        f()


def test_units():
    for a, m in [("Y", 1), ("Z", 0.01)]:
        np.testing.assert_allclose(
            frame(frame(cube.points, a, m), a, m, inverse=True), cube.points, atol=1e-9, rtol=1e-8
        )
    np.testing.assert_allclose(
        normal_transform([[1, 1, 0]], np.diag([2, 1, 1])),
        [[1 / np.sqrt(5), 2 / np.sqrt(5), 0]],
        atol=1e-9,
    )
    for k, n in dict(constant=1, uniform=6, varying=8, vertex=8, faceVarying=24).items():
        cube.attribute(k, [1] * n)


def test_sections():
    t = analyze(cube)
    assert t.closed and t.components == 1 and t.area == 6 and t.volume == 1
    assert len(t.edges) == 12 and len(t.triangles) == 12
    for n in (3, 12, 64):
        for end in (0, 1):
            m = revolve([[0, 1], [1, end]], n)
            assert analyze(m).volume == pytest.approx(
                n * np.sin(2 * np.pi / n) / 2 / (1 if end else 3), rel=1e-6
            )
    for w, d in ((0.8, 0.3), (0.4, 0.4)):
        m = padded(w, d, 0.12, 0.06, 0.025)
        assert analyze(m).closed and (m.counts == 4).all()
        np.testing.assert_allclose(np.ptp(m.points, axis=0), [w, d, 0.12], atol=1e-9, rtol=1e-8)
    for p in ([[0, 0, 0], [0, 0, 1]], [[0, 0, 0], [0, 0, 1], [1, 0, 1]]):
        path = CurveData(p)
        assert analyze(sweep(path, 0.1)).closed
        np.testing.assert_allclose(np.linalg.det(frames(path)), 1, atol=1e-9)


def test_igl():
    ring = loft(outline(1, 1), [[0, 0, 0, 1], [0, 0, 1, 1]], False)
    loops = igl(ring)["loops"]
    assert {frozenset(l) for l in loops} == {frozenset(range(4)), frozenset(range(4, 8))}
    for m in (square, cube, ring):
        t = analyze(m)
        np.testing.assert_allclose(igl(m)["normals"], t.flat[t.source], atol=1e-5)
    pair = MeshData(np.vstack([square.points, square.points + 2]), [[0, 1, 2, 3], [4, 5, 6, 7]])
    assert analyze(pair).components == 2 and not analyze(pair).closed


def test_far():
    for level in range(3):
        for m in (square, cube, refine(square, 1)["mesh"]):
            out = [far(m, level) for i in range(3)]
            assert (
                len({v.digest for v in out}) == 1 and len(out[0].faces) == len(m.faces) * 4**level
            )
            np.testing.assert_allclose(out[0].points.mean(0), m.points.mean(0), atol=1e-6)
    assert np.allclose(far(square, 1).points[0], [0.125, 0.125, 0])
    positions = [
        far(cube, 1, [(i, (i + 1) % 4, s) for i in range(4)] if s else ()).points[0, 2]
        for s in (0, 0.5, 10)
    ]
    assert positions[0] > positions[1] > positions[2] == 0


def test_fields():
    m = refine(square, 1)["mesh"]
    w = [0] * 8 + [1]
    changed = deform(m, w, [0, 0, 1], 0.05)
    assert np.array_equal(changed.points[:8], m.points[:8]) and changed.points[8, 2] == 0.05
    assert changed.faces == m.faces and not np.array_equal(analyze(m).flat, analyze(changed).flat)
    assert seam(square, [0, 1, 2, 3], 0.1)["pitch"] == 0.1
    for m in (square, MeshData(square.points[:3], [[0, 1, 2]])):
        for angle in (0, 0.5):
            assert uv_metrics(chart(m, "planar", angle=angle))["area"] == pytest.approx(
                analyze(m).area
            )
    assert uv_metrics(chart(cube, "profile", 4))["seams"] == 10
    for kind in ("sphere", "box"):
        p = proxy(cube, kind)
        assert p.coverage == 1 and p.mass == "unknown" and p.volume_ratio >= 1


def query(meshes, origins, dirs):
    return SpatialQuery("r", tuple(m.digest for m in meshes), origins, dirs)


def test_trace():
    shifted = replace(cube, points=cube.points + [0, 0, 2], part="B")
    ms = [cube, shifted]
    q = query(ms, [[0, 0, 5], [0.5, 0.5, 2], [0, 0, 0.5], [2, 2, 5]], [[0, 0, -2]] * 4)
    assert trace(ms, q, "r")["hits"][1]["distance"] == 0
    q = replace(q, near=1e-5)
    hits = trace(ms, q, "r")["hits"]
    assert hits[0]["part"] == "B" and hits[0]["distance"] == pytest.approx(2)
    assert (
        hits[1]["distance"] == pytest.approx(1)
        and hits[2]["distance"] == pytest.approx(0.5)
        and hits[3] is None
    )
    assert trace(ms, replace(q, far=0.4), "r")["hits"] == [None] * 4
    for bad in [
        replace(q, near=-1),
        replace(q, directions=[[0, 0, 0]] * 4),
        replace(q, revision="s"),
        replace(q, origins=np.zeros((10001, 3))),
        replace(q, origins=[[0, np.nan, 0]] * 4),
    ]:
        with pytest.raises(ValueError):
            trace(ms, bad, "r")
    with pytest.raises(ValueError):
        trace([cube, cube], q, "r")
    for m in (
        square,
        refine(square, 2)["mesh"],
        replace(square, points=square.points + [0, 0, 0.2]),
    ):
        ray = query([m], [[0.4, 0.3, 1], [0.1, 0.1, 0.0001]], [[0, 0, -1], [1, 0, -1e-7]])
        a, b = trace([m], ray, "r")["hits"]
        assert a["distance"] == pytest.approx(1 - m.points[0, 2], abs=1e-5) and b is None


def test_scalar():
    rng = np.random.default_rng(707)
    m = revolve([[0, 1], [1, 0.4]], 9)
    tri = m.points[analyze(m).triangles]
    starts = rng.uniform(-2, 2, (100, 3))
    dirs = rng.uniform(-1, 1, (100, 3))
    rows = trace([m], query([m], starts, dirs), "r")["hits"]
    for o, d, hit in zip(starts, dirs, rows):
        candidates = []
        for i, (a, b, c) in enumerate(tri):
            u, v, t = np.linalg.solve(
                np.column_stack([b - a, c - a, -d / np.linalg.norm(d)]), o - a
            )
            if min(u, v, 1 - u - v, t) >= 0 and t <= 100:
                candidates.append((t, i, u, v))
        if not candidates:
            assert hit is None
        else:
            t, i, u, v = min(candidates)
            assert hit["triangle"] == i and np.isclose(hit["distance"], t, atol=1e-5, rtol=1e-5)
            np.testing.assert_allclose(hit["barycentric"], [1 - u - v, u, v], atol=1e-5)


def test_discovery_and_reproducibility():
    path = CurveData([[0, 0, 0], [0, 0, 1]])
    calls = dict(
        meshdata=dict(points=square.points, faces=square.faces),
        curvedata=dict(points=path.points),
        frame=dict(points=cube.points, axis="Y", mpu=1),
        normal_transform=dict(normals=[[0, 0, 1]], matrix=np.eye(3)),
        analyze=dict(mesh=cube),
        outline=dict(width=0.5, depth=0.4, radius=0.03),
        bezier=dict(controls=[[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]]),
        loft=dict(profile=outline(1, 1), sections=[[0, 0, 0, 1], [0, 0, 1, 0.8]]),
        sweep=dict(path=path, radius=0.1),
        padded=dict(width=0.6, depth=0.5, thickness=0.15, radius=0.08, edge=0.04, crown=0.01),
        revolve=dict(profile=[[0, 1], [1, 0.7]]),
        frames=dict(path=path),
        chart=dict(mesh=square, mode="planar"),
        deform=dict(mesh=cube, mask=[0] * 4 + [1] * 4, direction=[0, 0, 1], amplitude=0.1),
        field=dict(kind="ease", x=[0, 0.5, 1]),
        refine=dict(mesh=square, level=1),
        seam=dict(mesh=square, loop=[0, 1, 2, 3], pitch=0.1),
        proxy=dict(mesh=cube, kind="box"),
        uv_metrics=dict(mesh=chart(square, "planar")),
        igl=dict(mesh=cube),
        far=dict(mesh=cube, level=1),
        trace=dict(meshes=[cube], query=query([cube], [[0, 0, 2]], [[0, 0, -1]]), revision="r"),
    )
    assert {"geometry." + k + "@1" for k in calls} == set(
        world.effective(geometry=True)["schema"]["geometry"]
    )
    for k, params in calls.items():
        name = "geometry." + k + "@1"
        results = [invoke(name, Context("r"), **params) for _ in range(3)]
        assert len({x.digest for x in results}) == 1 and results[0].status == "unpublished"
        print(name, results[0].digest)


def test_rebuild_and_attribute_rejections():
    q = query([cube], [[0, 0, 3]], [[0, 0, -1]])
    moved = deform(cube, [0] * 4 + [1] * 4, [0, 0, 1], 0.2)
    for m in [moved, refine(cube, 1)["mesh"]]:
        with pytest.raises(ValueError):
            trace([m], q, "r")
        hit = trace([m], replace(q, hashes=(m.digest,)), "r")["hits"][0]
        assert abs(hit["distance"] - (1.8 if m is moved else 2)) < 1e-5
    with pytest.raises(ValueError):
        igl(MeshData([[1, 0, 0], [2, 0, 0], [3, 0, 0]], [[0, 1, 2]]))
    with pytest.raises(ValueError):
        refine(MeshData(square.points[:3], [[0, 1, 2]]), 1)
    with pytest.raises(ValueError):
        square.attribute("faceVarying", [1], [0, 0, 0, 2])
    with pytest.raises(ValueError):
        frames(CurveData([[0, 0, 0], [1, 0, 0], [0.1, 0, 0]]))
