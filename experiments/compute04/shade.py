from pathlib import Path
import sys
import runpy
import json
import ctypes
import statistics
import re
import os

root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).parent))
from pxr import Gf, Usd, UsdGeom, UsdShade, Sdr, Sdf, UsdAppUtils
from scene import create, RGB, CAM, MESH, MAT

mode, folder = sys.argv[1:]
out = Path(folder).absolute()
sdk = Path(os.environ["C04_SDK"])
assert Path(Usd.__file__).is_relative_to(sdk)
assert out.parent==root/".lab/compute04" and out.is_dir() and out.resolve()==out
assert re.fullmatch(r"mat\.[A-Za-z0-9]{8}",out.name)
assert all(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 for p in out.iterdir())
has_mx = mode == "candidate"
print("pid",os.getpid(), "sdk",sdk,"api",Usd.GetVersion(),flush=True)
if mode == "discovery":
    print("format", Sdf.FileFormat.FindByExtension("mtlx"))
    print("Sdr",Sdr.Registry().GetShaderNodeByIdentifier("ND_standard_surface_surfaceshader"))
    try:
        print(Usd.Stage.Open(str(out/"red.mtlx")))
    except Exception as err:
        print(err)
        sys.exit(2)
    sys.exit(0)
assert mode in ("preview","candidate")
if has_mx:
    from pxr import UsdMtlx
    for key in ["ND_standard_surface_surfaceshader","ND_noise3d_float","ND_mix_color3"]:
        node = Sdr.Registry().GetShaderNodeByIdentifier(key)
        print("Sdr",key,node,flush=True)
        assert node
from PySide6.QtGui import QImage
ctx = runpy.run_path(str(sdk/"bin/usdrecord"))["_SetupOpenGLContext"]()
gl = ctypes.CDLL("libGL.so.1")
gl.glGetString.restype = ctypes.c_char_p
gpu = gl.glGetString(0x1F01).decode()
assert "NVIDIA" in gpu
print("GL",gpu,gl.glGetString(0x1F02).decode())
def producer(node, name):
    attr, = node.GetInput(name).GetValueProducingAttributes()
    return UsdShade.Shader(attr.GetPrim())


palette = dict(RGB, flat=RGB["red"]) if has_mx else RGB
results = {}
for color, rgb in palette.items():
    path = out / (mode+"-"+color+".usda")
    assert not path.with_suffix(".png").exists() and not path.with_suffix(".maps").exists()
    if has_mx:
        imported = Usd.Stage.Open(str(out/(color+".mtlx")))
        assert not imported.GetCompositionErrors()
        print("imported", [(str(p.GetPath()),str(p.GetTypeName())) for p in imported.Traverse()],flush=True)
        assert UsdShade.Material.Get(imported,"/MaterialX/Materials/Cloth")
    create(path,color,[(-1,-.5,0),(1,-.5,0),(1,.5,0),(-1,.5,0)],[0,1,2,3],[(0,0,1)],mx=has_mx)
    s = Usd.Stage.Open(str(path))
    mesh = UsdGeom.Mesh.Get(s,MESH)
    mat = UsdShade.MaterialBindingAPI(mesh).ComputeBoundMaterial()[0]
    assert str(mat.GetPath()) == MAT and not s.GetCompositionErrors()
    source = mat.GetSurfaceOutput("mtlx" if has_mx else "").GetConnectedSource()
    assert source
    shader = UsdShade.Shader(source[0].GetPrim())
    print("binding",mat.GetPath(),"shader",shader.GetIdAttr().Get(), flush=True)
    if has_mx:
        assert not mat.GetSurfaceOutput().GetConnectedSource() and shader.GetIdAttr().Get() == "ND_standard_surface_surfaceshader"
        tint = producer(shader,"base_color")
        assert tint.GetIdAttr().Get()=="ND_mix_color3" and tint.GetInput("fg").Get()==Gf.Vec3f(*rgb)
        grain = producer(tint,"mix")
        assert grain.GetIdAttr().Get()=="ND_noise3d_float"
        assert abs(grain.GetInput("amplitude").Get() - (0 if color=="flat" else .7)) < 1e-6
        print("mtlx graph",grain.GetPath(),tint.GetPath(),tint.GetInput("fg").Get(),flush=True)
    else:
        assert shader.GetIdAttr().Get()=="UsdPreviewSurface" and shader.GetInput("diffuseColor").Get()==Gf.Vec3f(*rgb)
    recorder = UsdAppUtils.FrameRecorder("HdStormRendererPlugin",True)
    recorder.SetImageWidth(840)
    recorder.SetColorCorrectionMode("sRGB")
    recorder.SetCameraLightEnabled(True)
    assert recorder.GetCurrentRendererId()=="HdStormRendererPlugin"
    print("renderer",recorder.GetCurrentRendererId(),flush=True)
    png = path.with_suffix(".png")
    assert recorder.Record(s, UsdGeom.Camera.Get(s,CAM), Usd.TimeCode.Default(), str(png))
    im = QImage(str(png))
    assert not im.isNull()
    samples = [im.pixelColor(i,j).getRgb()[:3] for i in range(160,680,20) for j in range(140,340,20)]
    mean = [round(sum(c)/len(c),2) for c in zip(*samples)]
    print(color, im.width(), im.height(), mean, "distinct", len(set(samples)),flush=True)
    (out/(mode+"-"+color+".maps")).write_text(Path("/proc/self/maps").read_text())
    primary = 2 if color=="blue" else 0
    assert mean[primary] > max(mean[1],mean[2-primary])+30
    results[color] = [s[primary] for s in samples]
    print("primary stddev",statistics.pstdev(results[color]),flush=True)
    del recorder

if has_mx:
    delta = [abs(a-b) for a,b in zip(results["red"], results["flat"])]
    print("amplitude control mean absolute difference", statistics.mean(delta),flush=True)
    assert statistics.pstdev(results["red"]) > statistics.pstdev(results["flat"])+2
    assert statistics.mean(delta)>2
