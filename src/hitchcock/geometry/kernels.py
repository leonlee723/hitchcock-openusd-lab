"""Single-flight RTC, libigl and Far. No scene cache or external input paths."""

from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import numpy as np
from ..sdk_identity import ROOT, digest
from .model import MeshData, array, check, count, number, unit
from .topology import analyze, validated

LOCK = json.loads(Path(__file__).with_name("native").joinpath("lock.json").read_bytes())


def lines(a):
    return "\n".join(" ".join(map(str, row)) for row in a) + "\n"


def _run(op, p, f, suffix=""):
    for path, sha in LOCK.items():
        file = ROOT / path
        check(
            file.is_file()
            and file.resolve().is_relative_to(ROOT)
            and (file.resolve() == file or path.endswith("libtbb.so.12"))
            and digest(file) == sha,
            "NATIVE_IDENTITY",
        )
    lib = ROOT / ".lab/h"
    data = f"{op} {len(p)} {len(f)}\n" + lines(p) + lines(f) + suffix
    check(len(data) < 32 * 1024**2, "RESOURCE_LIMIT")
    # Shared RTC vertex buffers can read padding beyond the last z value.
    env = dict(LD_LIBRARY_PATH=f"{lib}/sdk/lib:{lib}/extra/lib", LC_ALL="C")
    r = subprocess.run(
        [ROOT / ".lab/geometry07/geometry07"],
        input=data,
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    check(r.returncode == 0 and len(r.stdout) < 32 * 1024**2, "NATIVE_FAILURE")
    for path in list(LOCK)[1:]:
        check(str((ROOT / path).resolve()) in r.stderr, "WRONG_LIBRARY")
    return iter(r.stdout.splitlines()), r.stderr


def igl(mesh: MeshData) -> dict:
    t = analyze(mesh)
    out, maps = _run("igl", mesh.points, t.triangles)
    loops = [list(map(int, next(out).split())) for _ in range(int(next(out)))]
    normals = np.array([list(map(float, row.split())) for row in out])
    check(
        normals.shape == t.triangles.shape
        and np.allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-6, rtol=0)
    )
    return dict(loops=loops, normals=normals, source=t.source, maps=maps)


def budget(mesh, t, level):
    check(mesh.st is None and not mesh.baked and (mesh.counts == 4).all(), "UNSUPPORTED_REFINEMENT")
    v, e, f = len(mesh.points), len(t.edges), len(mesh.faces)
    for _ in range(count(level, 0, 2)):
        v, e, f = v + e + f, 2 * e + 4 * f, 4 * f
        count(v)
        count(f, 1, 50000)
    return v, f


def crease_data(creases, t):
    check(type(creases) in (list, tuple))
    count(len(creases), 0, 4096)
    found = {}
    for a, b, s in creases:
        count(a, 0)
        count(b, 0)
        key = tuple(sorted([a, b]))
        check(key in t.edges and key not in found and number(s, 0, 10) > 0, "BAD_CREASE")
        found[key] = s
    return [(a, b, s) for (a, b), s in found.items()]


def far(mesh: MeshData, level: int, creases=()) -> MeshData:
    t = analyze(mesh)
    expected = budget(mesh, t, level)
    c = crease_data(creases, t)
    out, _ = _run("far", mesh.points, mesh.faces, f"{level} {len(c)}\n" + lines(c))
    check(tuple(map(int, next(out).split())) == expected)
    p = np.array([list(map(float, next(out).split())) for _ in range(expected[0])])
    return validated(
        MeshData(p, [list(map(int, row.split())) for row in out], mesh.part, baked=True)
    )


@dataclass(frozen=True)
class SpatialQuery:
    revision: str
    hashes: tuple
    origins: np.ndarray
    directions: np.ndarray
    near: float = 0
    far: float = 100
    frame: str = "local.Z.RH.m"
    time: int = 0


def trace(meshes, query: SpatialQuery, revision: str) -> dict:
    check(type(query) == SpatialQuery and type(meshes) in (tuple, list))
    count(len(meshes), 1, 16)
    check(
        type(revision) == str
        and revision
        and query.revision == revision
        and query.hashes == tuple(m.digest for m in meshes),
        "STALE_SOURCE",
    )
    check(
        query.frame == "local.Z.RH.m" and type(query.time) == int and query.time == 0, "BAD_FRAME"
    )
    check(len({m.part for m in meshes}) == len(meshes), "DUPLICATE_ID")
    o = array(query.origins, 3, 10000)
    d = unit(array(query.directions, 3, 10000))
    check(
        o.shape == d.shape
        and number(query.near, 0) < number(query.far, 0)
        and np.float32(query.near) < np.float32(query.far),
        "BAD_RAY",
    )
    count(sum(len(m.points) for m in meshes))
    count(sum(int(sum(m.counts - 2)) for m in meshes), 1, 100000)
    views = [analyze(m) for m in meshes]
    offsets = np.cumsum([0] + [len(m.points) for m in meshes])
    triangles = np.vstack([t.triangles + offsets[i] for i, t in enumerate(views)])
    ends = np.cumsum([len(t.source) for t in views])
    payload = np.column_stack([o, d, np.tile([query.near, query.far], (len(o), 1))])
    # Exact half-turn in the query frame for upper slab grazing.
    # Axis-zero rays can fall outside Embree's upper open bounding plane.
    points = np.vstack([m.points for m in meshes])
    flips = (d == 0) & (o == points.max(0))
    odd = np.flatnonzero(flips.sum(axis=1) == 1)
    flips[odd, np.argmax(abs(d[odd]), axis=1)] = True
    groups = flips @ np.array([1, 2, 4])
    rows = [None] * len(o)
    build = cast = 0.0
    for group in np.unique(groups):
        indices = np.flatnonzero(groups == group)
        sign = np.where(flips[indices[0]], -1, 1)
        transformed = payload[indices].copy()
        transformed[:, :6] *= np.tile(sign, 2)
        out, maps = _run(
            "rtc", points * sign, triangles, str(len(indices)) + "\n" + lines(transformed)
        )
        for i in indices:
            rows[i] = (next(out).split(), sign)
        t1, t2 = map(float, next(out).split())
        build += t1
        cast += t2
    results = []
    for row, sign in rows:
        if row == ["-1"]:
            results.append(None)
            continue
        i = int(row[0])
        dist, u, v, *n = map(float, row[1:])
        k = int(np.searchsorted(ends, i, side="right"))
        j = i - (int(ends[k - 1]) if k else 0)
        bary = (1 - u - v, u, v)
        check(min(bary) >= -1e-5 and query.near - 1e-5 <= dist <= query.far + 1e-5)
        results.append(
            dict(
                part=meshes[k].part,
                triangle=j,
                face=int(views[k].source[j]),
                corners=views[k].corners[j].tolist(),
                distance=dist,
                barycentric=bary,
                normal=unit(np.array(n) * sign).tolist(),
                occluded=True,
            )
        )
    return dict(
        hits=results, revision=revision, hashes=query.hashes, build=build, cast=cast, maps=maps
    )
