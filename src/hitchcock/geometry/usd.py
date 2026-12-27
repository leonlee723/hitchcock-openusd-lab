"""Author only into caller-owned anonymous patches or isolated fixture stages."""

from .arrays import np
from pxr import UsdGeom as G, Sdf, UsdPhysics as P, Gf
from .model import frame, MeshData, CurveData, check
from .topology import analyze
from .edit import uv_metrics, proxy
from .kernels import crease_data


def units(stage):
    return str(G.GetStageUpAxis(stage)), G.GetStageMetersPerUnit(stage)


def write_mesh(m, mesh: MeshData, axis, mpu, *, cage=False, creases=(), smooth=False, edit=False):
    t = analyze(mesh)
    check(not cage or (not mesh.baked and mesh.st is None and (mesh.counts == 4).all()), "BAD_CAGE")
    check(not creases or cage, "BAD_CREASE")
    if mesh.st is not None:
        uv_metrics(mesh)
    p = frame(mesh.points, axis, mpu)
    m.CreatePointsAttr().Set(p.tolist())
    m.CreateExtentAttr().Set([p.min(0).tolist(), p.max(0).tolist()])
    m.GetPrim().SetCustomDataByKey("hitchcock:geometry", mesh.digest)
    if not cage:
        normals = t.smooth(mesh) if smooth else t.flat
        m.CreateNormalsAttr().Set(frame(normals, axis, mpu, normal=True).tolist())
        m.SetNormalsInterpolation("vertex" if smooth else "uniform")
    if edit:
        return
    m.CreateOrientationAttr("rightHanded")
    m.CreateFaceVertexCountsAttr(mesh.counts.tolist())
    m.CreateFaceVertexIndicesAttr(mesh.indices.tolist())
    m.CreateSubdivisionSchemeAttr("catmullClark" if cage else "none")
    if cage:
        m.CreateInterpolateBoundaryAttr("edgeOnly")
        if creases:
            c = crease_data(creases, t)
            m.CreateCreaseLengthsAttr([2] * len(c))
            m.CreateCreaseIndicesAttr([i for a, b, s in c for i in (a, b)])
            m.CreateCreaseSharpnessesAttr([s for a, b, s in c])
    if mesh.st is not None:
        st = G.PrimvarsAPI(m).CreatePrimvar("st", Sdf.ValueTypeNames.TexCoord2fArray, "faceVarying")
        st.Set(mesh.st[0].tolist())
        st.SetIndices(mesh.st[1].tolist())


def verify_mesh(m, expected, axis, mpu, *, cage=False, creases=(), smooth=False):
    def close(a, b, tol=2e-6, rel=2e-6):
        check(np.shape(a) == np.shape(b) and np.allclose(a, b, atol=tol, rtol=rel), "READBACK")

    check(m and m.GetPrim().GetCustomDataByKey("hitchcock:geometry") == expected.digest, "HASH")
    check(not any(a.GetNumTimeSamples() for a in m.GetPrim().GetAttributes()), "ANIMATED")
    check(
        m.GetOrientationAttr().Get() == "rightHanded"
        and m.GetSubdivisionSchemeAttr().Get() == ("catmullClark" if cage else "none")
    )
    check(
        np.array_equal(m.GetFaceVertexCountsAttr().Get(), expected.counts)
        and np.array_equal(m.GetFaceVertexIndicesAttr().Get(), expected.indices),
        "TOPOLOGY",
    )
    points = np.asarray(m.GetPointsAttr().Get(), dtype=float)
    close(frame(points, axis, mpu, inverse=True), expected.points)
    close(np.asarray(m.GetExtentAttr().Get()) * mpu, np.array([points.min(0), points.max(0)]) * mpu)
    t = analyze(expected)
    if cage:
        check(
            m.GetInterpolateBoundaryAttr().Get() == "edgeOnly"
            and not m.GetNormalsAttr().HasAuthoredValueOpinion()
        )
        c = crease_data(creases, t)
        check(
            list(m.GetCreaseLengthsAttr().Get() or []) == [2] * len(c)
            and list(m.GetCreaseIndicesAttr().Get() or []) == [i for a, b, s in c for i in (a, b)]
        )
        close(list(m.GetCreaseSharpnessesAttr().Get() or []), [s for a, b, s in c])
    else:
        check(m.GetNormalsInterpolation() == ("vertex" if smooth else "uniform"))
        close(
            frame(np.asarray(m.GetNormalsAttr().Get()), axis, mpu, inverse=True, normal=True),
            t.smooth(expected) if smooth else t.flat,
            1e-5,
            0,
        )
    st = G.PrimvarsAPI(m).GetPrimvar("st")
    if expected.st is not None:
        check(
            st
            and st.GetInterpolation() == "faceVarying"
            and st.GetUnauthoredValuesIndex() == -1
            and np.array_equal(st.GetIndices(), expected.st[1]),
            "BAD_ST",
        )
        close(st.Get(), expected.st[0], 1e-6, 0)
    else:
        check(not st, "UNEXPECTED_ST")


def write_curve(stage, path, curve: CurveData):
    axis, mpu = units(stage)
    c = G.BasisCurves.Define(stage, path)
    c.CreateTypeAttr("linear")
    c.CreateWrapAttr("periodic" if curve.closed else "nonperiodic")
    c.CreateCurveVertexCountsAttr([len(curve.points)])
    c.CreateWidthsAttr([curve.width / mpu])
    c.SetWidthsInterpolation("constant")
    c.CreatePointsAttr(frame(curve.points, axis, mpu).tolist())
    return c


def write_collision(stage, path, mesh, kind):
    check(not stage.GetPrimAtPath(path), "EXISTING_COLLISION")
    axis, mpu = units(stage)
    value = proxy(mesh, kind)
    shape = (G.Cube if kind == "box" else G.Sphere).Define(stage, path)
    shape.AddTranslateOp().Set(Gf.Vec3d(*frame([value.center], axis, mpu)[0]))
    if kind == "box":
        shape.CreateSizeAttr(1.0)
        shape.AddScaleOp().Set(Gf.Vec3f(*map(float, abs(frame([value.size], axis, mpu)[0]))))
    else:
        shape.CreateRadiusAttr(float(value.size[0]) / mpu)
    shape.CreatePurposeAttr("proxy")
    shape.CreateVisibilityAttr("invisible")
    prim = shape.GetPrim()
    prim.SetCustomDataByKey("hitchcock:source", value.source)
    P.CollisionAPI.Apply(prim).CreateCollisionEnabledAttr(True)
    return value
