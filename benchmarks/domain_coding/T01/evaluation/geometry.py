"""Independent rectangular-solid checks in metres. No authoring code."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import hypot, isfinite, sumprod
from typing import Iterable

Vec = tuple[float, float, float]
EPS = 1e-6
TOL = 0.001


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sub(a: Vec, b: Vec) -> Vec:
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def cross(a: Vec, b: Vec) -> Vec:
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a: Vec) -> Vec:
    length = hypot(*a)
    require(length > 1e-12, "E04 degenerate normal")
    return tuple(x/length for x in a)


def span(points: list[Vec], axis: Vec) -> tuple[float, float]:
    values = [sumprod(p, axis) for p in points]
    return min(values), max(values)


@dataclass
class Solid:
    points: list[Vec]
    axes: list[Vec]

    @property
    def bounds(self) -> tuple[Vec, Vec]:
        return tuple(map(min, zip(*self.points))), tuple(map(max, zip(*self.points)))


def inspect_faces(points: list[Vec], faces: Iterable[list[int]], sign: int = 1) -> Solid:
    """Check manifold winding, planar faces, orthogonality and area coverage."""
    require(len(points) >= 8 and all(isfinite(v) for p in points for v in p), "E04 vertices")
    require(len(set(points)) == len(points), "E04 duplicate points")
    edges = Counter()
    axes = []
    areas = Counter()
    for face in faces:
        require(len(set(face)) == len(face) >= 3 and
                all(0 <= i < len(points) for i in face), "E04 face indices")
        pairs = list(zip(face, face[1:] + face[:1]))
        edges.update(pairs)
        anchor = points[face[0]]
        vectors = [cross(sub(points[i], anchor), sub(points[j], anchor)) for i, j in pairs]
        area = tuple(map(sum, zip(*vectors)))
        n = unit(area)
        low, high = span(points, n)
        target = high if sign == 1 else low
        require(all(abs(sumprod(points[i], n)-target) <= EPS for i in face), "E04 winding/plane")
        for k, axis in enumerate(axes):
            cosine = sumprod(axis, n)
            if abs(cosine) > 1-EPS:
                break
            require(abs(cosine) <= EPS, "E04 nonrectangular")
        else:
            k, cosine = len(axes), 1
            axes.append(n)
        areas[k, cosine > 0] += hypot(*area)/2
    require(len(axes) == 3 and len(areas) == 6, "E04 missing sides")
    require({i for i, _ in edges} == set(range(len(points))), "E04 unused point")
    require(all(edges[i,j] == edges[j,i] == 1 for i,j in edges), "E04 nonmanifold edge")
    lengths = [hi-lo for lo, hi in (span(points, a) for a in axes)]
    require(min(lengths) > EPS, "E04 zero thickness")
    for (k, _), area in areas.items():
        expected = lengths[(k+1)%3]*lengths[(k+2)%3]
        require(abs(area-expected) <= max(1e-10, expected*1e-5), "E04 side area")
    return Solid(points, axes)


def overlap(a: Solid, b: Solid) -> bool:
    axes = a.axes + b.axes
    for u in a.axes:
        for v in b.axes:
            w = cross(u, v)
            if hypot(*w) > EPS:
                axes.append(unit(w))
    for axis in axes:
        lo, hi = span(a.points, axis)
        left, right = span(b.points, axis)
        if min(hi-left, right-lo) <= TOL:
            return False
    return True


def layout(parts: dict[str, Solid], width: float, depth: float, height: float) -> None:
    bottom, top = parts["Top"].bounds
    require(max(abs(bottom[0]+width/2), abs(bottom[2]+depth/2),
                abs(top[0]-width/2), abs(top[2]-depth/2), abs(top[1]-height)) <= TOL,
            "E05 top bounds")
    require(all(min(abs(y-bottom[1]), abs(y-top[1])) <= TOL for _, y, _ in parts["Top"].points),
            "E05 slanted top")
    corners = set()
    for key, solid in parts.items():
        if key == "Top":
            continue
        lo, hi = solid.bounds
        require(abs(lo[1]) <= TOL and abs(hi[1]-bottom[1]) <= TOL, "E05 leg contact")
        x, _, z = ((a+b)/2 for a,b in zip(lo, hi))
        corners.add((x > 0, z > 0))
        require(abs(x) >= width/4-TOL and abs(z) >= depth/4-TOL, "E05 corner distance")
        for k in (0, 2):
            require(lo[k] >= bottom[k]-TOL and hi[k] <= top[k]+TOL, "E05 overhang")
    require(len(corners) == 4, "E05 quadrants")
    for a, b in combinations(parts.values(), 2):
        require(not overlap(a, b), "E05 interpenetration")
