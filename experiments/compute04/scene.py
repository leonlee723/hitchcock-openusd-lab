"""Common fixture in the original SDK. Mesh data never leaves the local job."""
from pathlib import Path
from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade, Vt

CAM = "/World/Cameras/Top"
MESH = "/World/Props/Patch"
MAT = "/World/Looks/Surface"
RGB = {"red": (.95,.025,.01), "blue": (.01,.06,.95)}


def create(path: Path, color: str, points, indices, normals, center=0., mx=False):
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    stage = Usd.Stage.CreateNew(str(path))
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, "/World").GetPrim())
    UsdGeom.SetStageUpAxis(stage, "Y")
    UsdGeom.SetStageMetersPerUnit(stage, 1)
    stage.SetFramesPerSecond(24)
    stage.SetTimeCodesPerSecond(24)
    mesh = UsdGeom.Mesh.Define(stage, MESH)
    pts = Vt.Vec3fArray(points)
    mesh.CreatePointsAttr(pts)
    mesh.CreateFaceVertexCountsAttr([4] * (len(indices)//4))
    mesh.CreateFaceVertexIndicesAttr(indices)
    mesh.CreateExtentAttr(UsdGeom.PointBased.ComputeExtent(pts))
    mesh.CreateNormalsAttr(normals)
    mesh.SetNormalsInterpolation("uniform")
    mesh.CreateSubdivisionSchemeAttr("none")
    mesh.CreateDisplayColorAttr([Gf.Vec3f(.01,.99,.01)])
    uv = UsdGeom.PrimvarsAPI(mesh).CreatePrimvar("st", Sdf.ValueTypeNames.TexCoord2fArray,"vertex")
    uv.Set([Gf.Vec2f((p[0]-center+1)/2,p[1]+.5) for p in points])
    mat = UsdShade.Material.Define(stage, MAT)
    if mx:
        mat.GetPrim().GetReferences().AddReference(color + ".mtlx","/MaterialX/Materials/Cloth")
    else:
        shader = UsdShade.Shader.Define(stage, MAT + "/PBR")
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*RGB[color]))
        shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(.65)
        shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
        mat.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(),"surface")
    UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
    camera = UsdGeom.Camera.Define(stage, CAM)
    camera.AddTranslateOp().Set((center,0,6))
    camera.CreateHorizontalApertureAttr(21)
    camera.CreateVerticalApertureAttr(12)
    camera.CreateFocalLengthAttr(50)
    UsdLux.DistantLight.Define(stage, "/World/Lights/Key").CreateIntensityAttr(2)
    assert stage.GetRootLayer().Save()
