import sys
from hitchcock.geometry.shapes import outline, loft, padded, bezier, sweep, revolve
from hitchcock.geometry.model import CurveData
from hitchcock.geometry.topology import analyze
import numpy as np

old = np.load(sys.argv[1])
p = outline(1, 0.6, 0.1)


def compare(name, value):
    err = np.max(abs(old[name] - value))
    print(name, err)
    np.testing.assert_allclose(value, old[name], atol=1e-9, rtol=1e-8)


compare("outline", p)
compare("cubic", bezier([[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]], 4).points[:-1, :2])
for m in [
    loft(p, [[0, 0, 0, 1], [0, 0, 0.2, 1]]),
    revolve([[0, 1], [1, 0]], 12),
    sweep(CurveData([[0, 0, 0], [0, 0, 1], [1, 0, 1]]), 0.1),
]:
    print(len(m.points), len(m.faces), analyze(m).volume)
m = padded(0.6, 0.5, 0.15, 0.08, 0.04, 0.01)
compare("padded", m.points)
compare("cells", m.faces)
from hitchcock.geometry.provider import invoke, Context
from hitchcock.geometry.model import MeshData
from hitchcock.world import effective

print(len(effective(geometry=True)["schema"]["geometry"]))


def call(method, **kw):
    return invoke("geometry." + method + "@1", Context("fixture"), **kw).value


patch = MeshData([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [[0, 1, 2, 3]])
q = call("refine", mesh=patch, level=2, loops=[[0, 1, 2, 3]])
compare("points", q["mesh"].points)
compare("faces", q["mesh"].faces)
compare("path", q["paths"][0])
compare("stitches", call("seam", mesh=q["mesh"], loop=q["paths"][0], pitch=0.1)["stitches"])
x = np.linspace(-1, 1, 101)
compare("ease", call("field", kind="ease", x=x))
compare("pressure", call("field", kind="pressure", x=x, y=x, zones=[[0, 0, 0.1, 0.1, 1]], asym=0.2))
compare("ridge", call("field", kind="ridge", x=x, y=x))
print(
    call(
        "uv_metrics",
        mesh=call("chart", mesh=loft(p, [[0, 0, 0, 1], [0, 0, 0.2, 1]]), mode="profile", ring=80),
    )
)
