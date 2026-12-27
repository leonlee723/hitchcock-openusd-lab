"""Ordered sections, sampled curves and static surfaces in SI."""

from .arrays import np
from .model import CurveData, MeshData, array, check, count, number, unit, EPS
from .topology import validated


def outline(width: float, depth: float, radius: float = 0) -> np.ndarray:
    a, b = number(width) / 2, number(depth) / 2
    r = number(radius, 0)
    check(r < min(a, b), "BAD_RADIUS")
    check(min(a, b) > EPS and (r == 0 or min(r, a - r, b - r) > 1e-8), "ZERO_EDGE")
    if r == 0:
        return np.array([[a, b], [-a, b], [-a, -b], [a, -b]])
    centers = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]]) * [a - r, b - r]
    # Four equal blocks of 9 arc samples and 11 internal straight samples.
    theta = np.arange(4)[:, None] * np.pi / 2 + np.arange(9) * np.pi / 16
    arcs = centers[:, None] + r * np.stack([np.cos(theta), np.sin(theta)], axis=2)
    d = np.roll(arcs[:, 0], -1, axis=0) - arcs[:, -1]
    bridges = arcs[:, [-1]] + d[:, None] * (np.arange(1, 12) / 12)[None, :, None]
    return np.concatenate([arcs, bridges], axis=1).reshape(-1, 2)


def bezier(controls, samples: int = 12) -> CurveData:
    p = array(controls, 3, 4)
    check(len(p) == 4)
    t = np.linspace(0, 1, count(samples, 2, 4096) + 1)[:, None]
    for _ in range(3):
        p = (1 - t[:, None]) * p[..., :-1, :] + t[:, None] * p[..., 1:, :]
    curve = CurveData(p[:, 0])
    curve.tangents
    return curve


def _join(rings, caps, part):
    check(type(caps) == bool)
    n = len(rings[0])
    end = n * (len(rings) - 1)
    fs = []
    for k in range(0, end, n):
        for j in range(n):
            a = k + j
            b = k + (j + 1) % n
            fs.append((a, b, b + n, a + n))
    if caps:
        fs.extend((tuple(reversed(range(n))), tuple(range(end, end + n))))
    return MeshData(np.vstack(rings), fs, part)


def loft(profile, sections, caps: bool = True, part: str = "Visual") -> MeshData:
    """One convex CCW section, with (cx,cy,z,uniform scale) rows."""
    p = array(profile, 2, 256)
    s = array(sections, 4)
    count(len(p), 3)
    count(len(s), 2)
    count(len(p) * len(s), 1, 50000)
    check((np.diff(s[:, 2]) > EPS).all() and s[:, 3].min() > EPS, "BAD_SECTIONS")
    validated(MeshData(np.c_[p, np.zeros(len(p))], [tuple(range(len(p)))]))
    check((p[:, 0] @ np.roll(p[:, 1], -1) - p[:, 1] @ np.roll(p[:, 0], -1)) > EPS, "REVERSED")
    return validated(
        _join([np.c_[p * r + [x, y], np.full(len(p), z)] for x, y, z, r in s], caps, part)
    )


def revolve(profile, segments: int = 32, part: str = "Visual") -> MeshData:
    """Full local Z revolution, (z,r) samples. One optional upper pole."""
    p = array(profile, 2)
    n = count(segments, 3, 256)
    count(len(p), 2)
    count(len(p) * n, 1, 50000)
    check(np.all(np.diff(p[:, 0]) > EPS) and (p[:-1, 1] > 0).all() and p[-1, 1] >= 0, "BAD_AXIS")
    a = np.arange(n) * 2 * np.pi / n
    ring = np.column_stack([np.cos(a), np.sin(a)])
    if p[-1, 1] > 0:
        return loft(ring, np.c_[np.zeros((len(p), 2)), p], True, part)
    rings = [np.c_[ring * r, np.full(n, z)] for z, r in p[:-1]]
    m = len(rings) * n
    fs = list(_join(rings, False, part).faces) if len(rings) > 1 else []
    fs.append(tuple(reversed(range(n))))
    fs.extend((m - n + i, m - n + (i + 1) % n, m) for i in range(n))
    return validated(MeshData(np.vstack([*rings, [0, 0, p[-1, 0]]]), fs, part))


def frames(path: CurveData) -> np.ndarray:
    t = path.tangents
    u = unit(np.cross(t[0], np.eye(3)[np.argmin(abs(t[0]))]))
    basis = [u]
    for a, b in zip(t, t[1:]):
        check(a @ b > -0.99, "REVERSAL")
        v = np.cross(a, b)
        u = unit(u + np.cross(v, u) + np.cross(v, np.cross(v, u)) / (1 + a @ b))
        basis.append(u)
    return np.stack([basis, np.cross(t, basis), t], axis=1)


def sweep(path: CurveData, radius: float, segments: int = 16, part: str = "Visual") -> MeshData:
    check(type(path) == CurveData and not path.closed, "OPEN_PATH_ONLY")
    n = count(segments, 3, 128)
    count(len(path.points), 2, 1024)
    count(n * len(path.points), 1, 50000)
    r = number(radius, EPS)
    p = path.points
    d = unit(np.diff(p, axis=0))
    check(
        np.diff(path.lengths).min() > 2 * r and (np.sum(d[1:] * d[:-1], axis=1) >= 0).all(),
        "TIGHT_BEND",
    )
    # Each segment capsule lies inside this bounding sphere.
    mid = (p[1:] + p[:-1]) / 2
    bound = np.diff(path.lengths) / 2 + r
    for i in range(2, len(mid)):
        check(
            (np.linalg.norm(mid[: i - 1] - mid[i], axis=1) > bound[: i - 1] + bound[i]).all(),
            "SELF_CONTACT_RISK",
        )
    a = 2 * np.pi * np.arange(n) / n
    circle = r * np.column_stack([np.cos(a), np.sin(a)])
    return validated(_join(p[:, None] + circle @ frames(path)[:, :2], True, part))


def padded(width, depth, thickness, radius, edge, crown=0.0, part="Visual") -> MeshData:
    """Rounded shell with harmonic quad end patches. Sample stations follow historical measurements."""
    t = number(thickness)
    e = number(edge, EPS)
    h = number(crown, 0)
    outline(width, depth, radius)
    check(e < min(radius, t / 2) and h <= t / 4, "BAD_ROLL")
    angles = (
        np.array(
            [
                0,
                0.14,
                0.27,
                0.36,
                0.4,
                0.435,
                0.48,
                0.525,
                0.56,
                0.6,
                0.68,
                0.84,
                1.01,
                1.2,
                1.39,
                np.pi / 2,
            ]
        )
        if h
        else np.linspace(0, np.pi / 2, 10)
    )
    roll = np.full_like(angles, e)
    if h:
        for gain, sigma in ((0.0038, 0.065), (-0.0015, 0.135)):
            roll += gain * np.exp(-np.square((angles - 0.48) / sigma))
    heights = t / 2 - e + roll * np.sin(angles)
    check((np.diff(heights) > 0).all(), "FOLDED_ROLL")
    contours = []
    for inset in e - roll * np.cos(angles):
        contours.append(outline(width - 2 * inset, depth - 2 * inset, radius - inset))
    rings = [
        np.c_[xy, np.full(80, z)]
        for xy, z in zip(contours[::-1] + contours, np.r_[-heights[::-1], heights])
    ]
    shell = _join(rings, False, part)
    points = shell.points
    faces = list(shell.faces)
    grid = np.zeros((21, 21), int)
    boundary = np.r_[grid.size * 0 : 20, 20:420:21, 440:420:-1, 420:0:-21]
    grid.flat[boundary] = (np.arange(80) + 4) % 80
    uv = contours[-1][grid].copy()
    uv[1:-1, 1:-1] = 0
    for _ in range(240):
        uv[1:-1, 1:-1] = (
            sum(np.roll(uv, i, axis=j)[1:-1, 1:-1] for i in (-1, 1) for j in (0, 1)) * 0.25
        )
    xy = uv[1:-1, 1:-1].reshape(-1, 2)
    for top in (False, True):
        idx = grid.copy() + int(top) * (len(shell.points) - 80)
        idx[1:-1, 1:-1] = np.arange(361).reshape(19, 19) + len(points)
        z = (
            t / 2 + h * np.prod(1 - np.square(xy / contours[-1].max(0)), axis=1)
            if top
            else np.full(361, -t / 2)
        )
        points = np.vstack([points, np.c_[xy, z]])
        cells = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(
            -1, 4
        )
        faces.extend(cells if top else cells[:, ::-1])
    return validated(MeshData(points, faces, part))
