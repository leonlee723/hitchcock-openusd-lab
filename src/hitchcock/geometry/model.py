"""Local SI, right handed Z-up. Snapshots own their arrays and corner order."""

from dataclasses import dataclass
from hashlib import sha256
import re
from .arrays import np

MAX = 65536
EPS = 1e-9


def check(ok, reason="INVALID_GEOMETRY"):
    if not ok:
        raise ValueError(reason)


def number(x, low=-1000, high=1000):
    check(type(x) in (int, float, np.float64, np.float32) and low <= x <= high, "BAD_NUMBER")
    return float(x)


def count(n, lo=1, hi=MAX):
    check(type(n) is int and n >= lo, "BAD_COUNT")
    check(n <= hi, "RESOURCE_LIMIT")
    return n


def array(x, width=None, limit=MAX, integer=False):
    check(type(x) in (tuple, list) or (type(x) is np.ndarray and x.ndim in (1, 2)), "BAD_ARRAY")
    count(len(x), 1, limit)
    if type(x) != np.ndarray:
        for row in x:
            if width:
                check(type(row) in (list, tuple, np.ndarray) and len(row) == width, "BAD_SHAPE")
                check(all(type(i) not in (bool, np.bool_) for i in row), "BAD_DTYPE")
            else:
                check(type(row) not in (list, tuple, np.ndarray, bool, np.bool_), "BAD_DTYPE")
    a = np.asarray(x)
    check(
        a.shape == ((len(x), width) if width else (len(x),))
        and a.dtype.kind in ("iu" if integer else "fiu"),
        "BAD_DTYPE",
    )
    check(
        np.isfinite(a).all()
        and a.min() >= (0 if integer else -1000)
        and a.max() <= (300000 if integer else 1000),
        "BAD_RANGE",
    )
    return freeze(a.astype("<i8" if integer else "<f8"))


def freeze(a):
    return np.frombuffer(a.tobytes(), dtype=a.dtype).reshape(a.shape)


def unit(a):
    n = np.linalg.norm(a, axis=-1, keepdims=True)
    check(np.isfinite(n).all() and np.all(n > 1e-14), "ZERO_VECTOR")
    return a / n


def frame(points, axis, mpu, *, inverse=False, normal=False):
    check(type(inverse) == bool and type(normal) == bool, "BAD_FRAME")
    check(axis in ("Y", "Z") and number(mpu) in (1, 0.01), "BAD_FRAME")
    rot = np.eye(3) if axis == "Z" else np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    scale = 1 if normal else mpu
    return array(points, 3) @ (rot * scale if inverse else rot.T / scale)


def normal_transform(normals, matrix):
    m = array(matrix, 3)
    check(
        m.shape == (3, 3) and np.linalg.det(m) > EPS and np.linalg.cond(m) < 1e5,
        "UNSUPPORTED_TRANSFORM",
    )
    return unit(array(normals, 3) @ np.linalg.inv(m))


@dataclass(frozen=True)
class CurveData:
    points: np.ndarray
    closed: bool = False
    width: float = 0.001
    basis = "linear"

    def __post_init__(self):
        p = array(self.points, 3)
        check(
            type(self.closed) == bool and len(p) >= 2 + int(self.closed) and number(self.width) > 0
        )
        check(np.linalg.norm(p[0] - p[-1]) > EPS, "REPEATED_ENDPOINT")
        object.__setattr__(self, "points", p)
        check((np.diff(self.lengths) > EPS).all(), "ZERO_EDGE")

    @property
    def lengths(self):
        p = self.points
        return np.r_[
            0,
            np.cumsum(
                np.linalg.norm(np.diff(np.vstack([p, p[0]]) if self.closed else p, axis=0), axis=1)
            ),
        ]

    @property
    def tangents(self):
        p = self.points
        d = unit(np.diff(np.vstack([p, p[0]]) if self.closed else p, axis=0))
        return (
            unit(d + np.roll(d, 1, axis=0))
            if self.closed
            else unit(np.vstack((d[0], d[:-1] + d[1:], d[-1])))
        )


@dataclass(frozen=True)
class MeshData:
    points: np.ndarray
    faces: tuple
    part: str = "Visual"
    st: tuple | None = None
    baked: bool = False
    orientation = "rightHanded"
    scheme = "none"

    def __post_init__(self):
        check(
            type(self.part) == str
            and re.fullmatch("[A-Za-z_][A-Za-z_0-9]{0,62}", self.part)
            and type(self.baked) == bool,
            "BAD_ID",
        )
        p = array(self.points, 3)
        check(type(self.faces) in (tuple, list, np.ndarray))
        count(len(self.faces), 1, 100000)
        fs = []
        total = 0
        for i, f in enumerate(self.faces):
            check(type(f) in (tuple, list, np.ndarray))
            count(len(f), 3, 256)
            total += len(f) - 2
            check(total <= 100000, "RESOURCE_LIMIT")
            check(
                all(type(j) in (int, np.int64, np.int32) and 0 <= j < len(p) for j in f)
                and len(set(f)) == len(f),
                f"BAD_FACE {i}",
            )
            fs.append(tuple(map(int, f)))
        object.__setattr__(self, "points", p)
        object.__setattr__(self, "faces", tuple(fs))
        if self.st is not None:
            check(type(self.st) in (tuple, list) and len(self.st) == 2, "BAD_ST")
            v, ids = self.st
            v = array(v, 2, 300000)
            ids = array(ids, None, 300000, True)
            self.attribute("faceVarying", v, ids)
            object.__setattr__(self, "st", (v, ids))

    @property
    def extent(self):
        return np.array([self.points.min(0), self.points.max(0)])

    @property
    def counts(self):
        return np.fromiter(map(len, self.faces), dtype="<i8")

    @property
    def indices(self):
        return np.fromiter((i for f in self.faces for i in f), dtype="<i8")

    def attribute(self, mode, values, indices=None):
        size = dict(
            constant=1,
            uniform=len(self.faces),
            vertex=len(self.points),
            varying=len(self.points),
            faceVarying=int(self.counts.sum()),
        )
        check(mode in size and np.isfinite(values).all(), "BAD_ATTRIBUTE")
        if indices is not None:
            indices = array(indices, None, 300000, True)
            check(indices.max() < len(values), "BAD_ATTRIBUTE_INDEX")
        check(size[mode] == len(values if indices is None else indices), "BAD_CARDINALITY")

    @property
    def digest(self):
        h = sha256(f"geometry@1/{self.part}/{self.baked}".encode())
        for a in (self.points, self.counts, self.indices, *(self.st or ())):
            h.update(str(a.shape).encode())
            h.update(a.tobytes())
        return h.hexdigest()
