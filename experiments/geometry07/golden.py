"""Run under the archival lab interpreter, never import candidate code."""

from hitchcock_blender_lab.dcc import geometry as g, fields
from pathlib import Path
import numpy as np
import sys

assert "bpy" not in sys.modules
v = np.array([[0.0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]])
q, faces, paths = g.refine_quads(v, [[0, 1, 2, 3]], [[0, 1, 2, 3]], 2)
x = np.linspace(-1, 1, 101)
p, f = g.padded(0.6, 0.5, 0.15, 0.08, 0.04, 0.01)
with Path(sys.argv[1]).open("xb") as out:
    np.savez(
        out,
        outline=g.outline(1, 0.6, 0.1),
        cubic=g.bezier(np.array([[[0.0, 0], [0, 1], [1, 1], [1, 0]]]), 4),
        padded=p,
        cells=f,
        points=q,
        faces=faces,
        path=paths[0],
        stitches=g.stitches(q[paths[0]], 0.1),
        ease=fields.ease(x),
        pressure=fields.pressure_map(x, x, [(0, 0, 0.1, 0.1, 1)], 0.2),
        ridge=fields.ridge(x, x, 0.1, 0.2),
    )
