from hitchcock.geometry.shapes import loft, outline
from hitchcock.geometry.kernels import igl, far, trace, SpatialQuery

m = loft(outline(1, 1), [[0, 0, 0, 1], [0, 0, 1, 1]])
print(igl(m)["normals"])
for i in range(3):
    b = far(m, i, [(0, 1, 0.5)])
    print(len(b.points), len(b.faces))
r = trace([m], SpatialQuery("a", (m.digest,), [[0, 0, 2], [3, 3, 2]], [[0, 0, -1]] * 2), "a")
print(r)
