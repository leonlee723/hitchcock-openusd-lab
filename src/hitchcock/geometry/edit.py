"""Value operations. No topology change with untransported attributes."""

from dataclasses import replace, dataclass
from .arrays import np
from .model import MeshData, CurveData, check, count, number, array, unit, EPS
from .shapes import frames
from .topology import analyze
from .kernels import budget


def field(kind: str, x, y=None, *, zones=(), asym=0.0, width=0.1, reach=0.2) -> np.ndarray:
    x = array(x)
    if kind == "ease":
        t = np.minimum(np.maximum(x, 0.0), 1.0)
        return (3 - 2 * t) * t * t
    y = array(y)
    check(x.shape == y.shape)
    if kind == "pressure":
        result = np.zeros_like(x)
        a = number(asym, 0, 1)
        for u, v, r, s, w in array(zones, 5, 64):
            check(min(r, s) > EPS and 0 <= w <= 1)
            dx = (x - u) / r
            dy = (y - v) / s
            result += w * np.exp(-1.15 * (dx**2 + dy**2 + dx * dy * a / 4))
        return result
    check(kind == "ridge", "UNKNOWN_FIELD")
    t = x / number(width, EPS)
    d = np.exp(-np.square(y / number(reach, EPS)))
    return np.stack(
        [
            d * (np.exp(-(t**2)) - 0.67 * np.exp(-np.square((t - 1.5) / 1.1))),
            d * np.exp(-0.32 * t**2),
        ]
    )


def deform(mesh: MeshData, mask, direction, amplitude: float) -> MeshData:
    before = analyze(mesh)
    w = array(mask)
    d = array(direction)
    check(
        w.shape == (len(mesh.points),) and len(d) == 3 and w.min() >= 0 and w.max() <= 1, "BAD_MASK"
    )
    delta = w[:, None] * unit(d) * number(amplitude, -0.25, 0.25)
    e = np.array(list(before.edges))
    a, b = e.T
    check(
        (
            np.linalg.norm(delta[a] - delta[b], axis=1)
            < 0.8 * np.linalg.norm(mesh.points[a] - mesh.points[b], axis=1)
        ).all(),
        "UNSAFE_STRAIN",
    )
    result = replace(mesh, points=mesh.points + delta)
    after = analyze(result)
    check((np.sum(before.flat * after.flat, axis=1) > 0).all(), "INVERSION")
    return result


def _loop(ids, t):
    ids = array(ids, None, 8192, True)
    check(len(set(ids)) == len(ids) >= 3, "BAD_LOOP")
    edges = [tuple(sorted(pair)) for pair in zip(ids, np.roll(ids, -1))]
    check(all(e in t.edges for e in edges), "OFF_MESH")
    return ids, edges


def seam(mesh: MeshData, loop, pitch: float) -> dict:
    t = analyze(mesh)
    ids, edges = _loop(loop, t)
    curve = CurveData(mesh.points[ids], True)
    arc = curve.lengths
    number(pitch, EPS, float(arc[-1]))
    n = count(round(float(arc[-1]) / pitch), 1, 20000)
    spacing = arc[-1] / n
    s = (np.arange(n)[:, None] + np.array([0.1, 0.45, 0.8])) * spacing
    idx = np.searchsorted(arc, s, side="right") - 1
    alpha = ((s - arc[idx]) / np.diff(arc)[idx])[..., None]
    p = curve.points
    return dict(
        curve=curve,
        frames=frames(curve),
        edges=edges,
        faces=[[r[0] for r in t.edges[e]] for e in edges],
        edgeIndex=idx,
        stitches=p[idx] * (1 - alpha) + p[(idx + 1) % len(p)] * alpha,
        pitch=spacing,
    )


def refine(mesh: MeshData, level: int, loops=()) -> dict:
    t = analyze(mesh)
    budget(mesh, t, level)
    check(type(loops) in (tuple, list))
    count(len(loops), 0, 16)
    paths = [_loop(loop, t)[0] for loop in loops]
    check(sum(map(len, paths)) * 2**level <= 8192, "RESOURCE_LIMIT")
    parents = np.arange(len(mesh.faces))
    splits = []
    for _ in range(level):
        p = mesh.points
        f = np.array(mesh.faces)
        edges = sorted(t.edges)
        ids = {e: i + len(p) for i, e in enumerate(edges)}
        splits.append(ids)
        mid = np.array([[ids[tuple(sorted(ab))] for ab in zip(row, np.roll(row, -1))] for row in f])
        centers = np.arange(len(f)) + len(p) + len(ids)
        cells = np.stack((f, mid, centers[:, None].repeat(4, 1), np.roll(mid, 1, axis=1)), axis=2)
        points = np.vstack([p, p[np.array(edges)].mean(1), p[f].mean(1)])
        mesh = MeshData(points, cells.reshape(-1, 4), mesh.part)
        paths = [
            np.array(
                [i for a, b in zip(q, np.roll(q, -1)) for i in (a, ids[tuple(sorted((a, b)))])]
            )
            for q in paths
        ]
        t = analyze(mesh)
        parents = parents.repeat(4)
        for path in paths:
            _loop(path, t)
    return dict(mesh=mesh, paths=paths, faceSource=parents, midpoints=splits)


def uv_metrics(mesh: MeshData) -> dict:
    t = analyze(mesh)
    check(mesh.st is not None, "NO_UV")
    values, ids = mesh.st
    offset = np.r_[0, np.cumsum(mesh.counts[:-1])]
    uv = values[ids[offset[t.source, None] + t.corners]]
    d = uv[:, 1:] - uv[:, 0:1]
    det = np.linalg.det(d)
    check(det.min() > 1e-14, "MIRROR_OR_COLLAPSE")
    p = mesh.points[t.triangles]
    singular = np.linalg.svd(np.linalg.inv(d) @ (p[:, 1:] - p[:, 0:1]), compute_uv=False)
    return dict(
        area=float(det.sum() / 2),
        stretch=float((singular[:, 0] / singular[:, 1]).max()),
        seams=len(values) - len(mesh.points),
    )


def chart(mesh: MeshData, mode: str, ring: int = 0, angle: float = 0) -> MeshData:
    check(mesh.st is None, "EXISTING_UV")
    p = mesh.points
    xy = p[:, :2]
    number(angle, -np.pi, np.pi)

    def plane(q):
        span = np.ptp(q, axis=0)
        check(span.min() > EPS, "COLLAPSED")
        return (q - q.min(0)) / span

    if mode == "planar":
        uv = plane(xy)
        indices = mesh.indices
    else:
        check(mode == "profile")
        n = count(ring, 3, 256)
        k = len(p) // n
        check(len(p) == n * k and k >= 2 and len(mesh.faces) in (n * (k - 1), n * (k - 1) + 2))
        z = p[::n, 2]
        check((np.diff(z) > EPS).all() and (p[:, 2] == np.repeat(z, n)).all())
        u = CurveData(p[:n], True).lengths
        uv = np.array([(a, b) for b in (z - z[0]) / (z[-1] - z[0]) for a in u / u[-1]])
        indices = []
        for i, f in enumerate(mesh.faces):
            if i < n * (k - 1):
                j = i // n
                a = i + j
                b = j * n + (i + 1) % n
                check(f == (i, b, b + n, i + n), "BAD_RING")
                indices.extend([a, a + 1, a + n + 2, a + n + 1])
            else:
                bottom = i == n * (k - 1)
                check(
                    f == (tuple(reversed(range(n))) if bottom else tuple(range(len(p) - n, len(p))))
                )
                face = plane(xy[list(f)])
                if bottom:
                    face[:, 0] = 1 - face[:, 0]
                indices.extend(range(len(uv), len(uv) + n))
                uv = np.vstack([uv, face])
    c, s = np.cos(angle), np.sin(angle)
    result = replace(mesh, st=((uv - 0.5) @ np.array([[c, s], [-s, c]]) + 0.5, indices))
    uv_metrics(result)
    return result


@dataclass(frozen=True)
class ProxyData:
    part: str
    source: str
    kind: str
    center: tuple
    size: tuple
    volume_ratio: float
    coverage: float
    frame: str = "local.Z.RH.m"
    mass: str = "unknown"
    material: str = "unknown"


def proxy(mesh: MeshData, kind: str) -> ProxyData:
    t = analyze(mesh)
    check(t.closed, "OPEN_SURFACE")
    lo, hi = t.extent
    center = (lo + hi) / 2
    delta = np.abs(mesh.points - center)
    if kind == "box":
        size = hi - lo
        vol = size.prod()
        inside = (delta <= size / 2 + EPS).all(1)
    else:
        check(kind == "sphere", "UNSUPPORTED_PROXY")
        distances = np.linalg.norm(delta, axis=1)
        r = distances.max()
        size = (r,)
        vol = 4 * np.pi * r**3 / 3
        inside = distances <= r + EPS
    check(inside.all() and vol >= t.volume - 1e-12)
    return ProxyData(
        mesh.part,
        mesh.digest,
        kind,
        tuple(center),
        tuple(size),
        float(vol / t.volume),
        float(inside.mean()),
    )
