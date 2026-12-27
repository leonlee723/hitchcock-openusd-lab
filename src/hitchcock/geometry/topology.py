"""Triangle views retain face-local corner numbers. No general self-intersection proof."""

from dataclasses import dataclass
from collections import defaultdict
from .arrays import np
from .model import MeshData, EPS, check, unit


@dataclass(frozen=True)
class TopologyReport:
    edges: dict
    adjacency: tuple
    components: int
    boundary: tuple
    triangles: np.ndarray
    source: np.ndarray
    corners: np.ndarray
    area: float
    volume: float | None
    flat: np.ndarray
    extent: np.ndarray

    @property
    def closed(self):
        return not self.boundary

    def smooth(self, mesh):
        out = np.zeros_like(mesh.points)
        np.add.at(out, mesh.indices, np.repeat(self.flat, mesh.counts, axis=0))
        return unit(out)


def polygon(p):
    # Convex half-space test in dominant projection, including collinear edge runs.
    n = np.cross(p, np.roll(p, -1, axis=0)).sum(0)
    axis = np.argmax(abs(n))
    q = np.delete(p, axis, axis=1)

    def cross(a, b):
        return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

    sign = np.sign(cross(q, np.roll(q, -1, axis=0)).sum())
    d = np.roll(q, -1, axis=0) - q
    check(
        sign != 0 and np.min(sign * cross(d[:, None], q[None] - q[:, None])) >= -1e-13, "NON_CONVEX"
    )
    remaining = list(range(len(q)))
    while len(remaining) > 3:
        v = q[remaining]
        areas = sign * cross(v - np.roll(v, 1, axis=0), np.roll(v, -1, axis=0) - v)
        i = int(np.argmin(np.where(areas > 1e-14, areas, np.inf)))
        check(areas[i] > 1e-14, "ZERO_EAR")
        yield remaining[i - 1], remaining[i], remaining[(i + 1) % len(v)]
        del remaining[i]
    yield tuple(remaining)


def analyze(mesh: MeshData) -> TopologyReport:
    check(type(mesh) == MeshData)
    p = mesh.points
    check(len(np.unique(p, axis=0)) == len(p), "DUPLICATE_POINT")
    edges = {}
    links = defaultdict(list)
    adj = [set() for _ in mesh.faces]
    tri = []
    src = []
    corn = []
    seen = set()
    for i, f in enumerate(mesh.faces):
        key = tuple(sorted(f))
        check(key not in seen, f"DUPLICATE_FACE {i}")
        seen.add(key)
        for j, b in enumerate(f):
            a = f[j - 1]
            e = (min(a, b), max(a, b))
            links[b].append(i)
            if e in edges:
                prev = edges[e]
                check(len(prev) == 1 and prev[0][1] != a, f"NONMANIFOLD_OR_WINDING {i}/{j}")
                k = prev[0][0]
                adj[k].add(i)
                adj[i].add(k)
            else:
                edges[e] = []
            edges[e].append((i, a, b))
        order = (
            [(0, 1, 2)]
            if len(f) == 3
            else [(0, 1, 2), (0, 2, 3)]
            if len(f) == 4
            else polygon(p[list(f)])
        )
        for c in order:
            tri.append(tuple(f[j] for j in c))
            src.append(i)
            corn.append(c)
    check(len(links) == len(p), "ISOLATED")

    def visit(group):
        group = set(group)
        stack = [group.pop()]
        while stack:
            more = adj[stack.pop()] & group
            stack.extend(more)
            group -= more
        return group

    for node, fan in links.items():
        check(not visit(fan), f"NONMANIFOLD_VERTEX {node}")
    left = set(range(len(adj)))
    components = 0
    while left:
        components += 1
        check(components <= 128, "RESOURCE_LIMIT")
        left = visit(left)
    boundary = tuple(e for e, v in edges.items() if len(v) == 1)
    tri = np.array(tri)
    src = np.array(src)
    a, b, c = p[tri].transpose(1, 0, 2)
    cross = np.cross(b - a, c - a)
    sizes = np.linalg.norm(cross, axis=1)
    check(sizes.min() > 1e-14, f"ZERO_AREA {src[sizes.argmin()]}")
    check(all(np.min(np.linalg.norm(d, axis=1)) > EPS for d in (b - a, c - b, a - c)), "ZERO_EDGE")
    flat = unit(np.add.reduceat(cross, np.r_[0, np.cumsum(mesh.counts - 2)[:-1]]))
    check((np.einsum("ij,ij->i", cross, flat[src]) > 1e-14).all(), "FOLDED_FACE")
    quads = np.where(mesh.counts == 4)[0]
    if len(quads):
        q = p[np.array([mesh.faces[i] for i in quads])]
        d = np.roll(q, -1, axis=1) - q
        check(
            (
                np.einsum("ijk,ik->ij", np.cross(d, np.roll(d, -1, axis=1)), flat[quads]) > 1e-14
            ).all(),
            "CONCAVE_QUAD",
        )
    vol = None
    if not boundary:
        check(components == 1, "MULTIPLE_SOLIDS")
        vol = float(np.sum((a - p[0]) * cross) / 6)
        check(vol > 1e-15, "INWARD")
    return TopologyReport(
        edges,
        tuple(map(sorted, adj)),
        components,
        boundary,
        tri,
        src,
        np.array(corn),
        float(sizes.sum() / 2),
        vol,
        flat,
        mesh.extent,
    )


def validated(mesh):
    analyze(mesh)
    return mesh
