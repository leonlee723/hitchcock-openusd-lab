"""Bounded CPU runs on regular panels. Times in seconds, no BVH retained."""

from time import monotonic
import json, sys
from pathlib import Path
import numpy as np
from hitchcock.geometry.model import MeshData
from hitchcock.geometry.kernels import trace, SpatialQuery
from hitchcock.geometry.topology import analyze

root = Path(sys.argv[1])
root.mkdir()
for w, h, n in [(25, 20, 100), (100, 50, 1000), (200, 125, 10000)]:
    start = monotonic()
    y, x = np.mgrid[0 : h + 1, 0 : w + 1]
    ids = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()
    m = MeshData(
        np.column_stack([x.ravel() / w, y.ravel() / h, np.zeros(x.size)]),
        np.stack([ids, ids + 1, ids + w + 2, ids + w + 1], axis=1),
    )
    constructed = monotonic() - start
    q = SpatialQuery(
        "perf",
        (m.digest,),
        np.random.default_rng(707).uniform([0.01, 0.01, 1], [0.99, 0.99, 1], (n, 3)),
        np.tile([0, 0, -1], (n, 1)),
    )
    rows = []
    for i in range(int(sys.argv[2])):
        start = monotonic()
        view = analyze(m)
        validation = monotonic() - start
        start = monotonic()
        r = trace([m], q, "perf")
        total = monotonic() - start
        assert all(abs(v["distance"] - 1) < 1e-5 for v in r["hits"])
        if i == 0:
            (root / f"{n}.maps").write_text(r["maps"])
        rows.append(
            dict(
                validation=validation,
                build=r["build"],
                cast=r["cast"],
                total=total,
                includingIO=total - r["cast"] - r["build"],
            )
        )
    data = dict(
        mesh=m.digest,
        points=len(m.points),
        triangles=len(view.triangles),
        rays=n,
        bytes=m.points.nbytes + m.indices.nbytes + m.counts.nbytes,
        construction=constructed,
        rows=rows,
        stats={k: np.percentile([r[k] for r in rows], [50, 95]).tolist() for k in rows[0]},
    )
    (root / f"{n}.json").write_text(json.dumps(data, indent=2))
    print(n, data["stats"], flush=True)
