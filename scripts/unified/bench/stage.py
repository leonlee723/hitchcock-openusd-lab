"""Two sizes of generated, layered benchmark. Never open an existing project."""
import gc
import json
from pathlib import Path
import resource
import statistics
import sys
import time

root, output = map(Path,sys.argv[1:3])
sdk = root / "sdk"
lock = json.loads((sdk/"usd-sdk-manifest.json").read_text())
sys.path.insert(0, str(sdk/lock["configuration"]["python_path"]))
from pxr import Gf, Sdf, Usd, UsdGeom, Vt

assert Path(Usd.__file__).resolve().is_relative_to(sdk.resolve())
clock = time.perf_counter


def generate(folder, side, cells):
    folder.mkdir()
    base = Usd.Stage.CreateNew(str(folder/"mesh.usdc"))
    base.SetDefaultPrim(UsdGeom.Xform.Define(base,"/Asset").GetPrim())
    mesh = UsdGeom.Mesh.Define(base,"/Asset/Grid")
    mesh.CreateSubdivisionSchemeAttr("none")
    points = Vt.Vec3fArray([Gf.Vec3f(x/cells-.5,y/cells-.5,0)
                            for y in range(cells+1) for x in range(cells+1)])
    ids = [y*(cells+1)+x for y in range(cells) for x in range(cells)]
    mesh.CreateFaceVertexIndicesAttr([k for i in ids for k in (i,i+1,i+cells+2,i+cells+1)])
    mesh.CreateFaceVertexCountsAttr([4]*len(ids))
    mesh.CreatePointsAttr(points)
    mesh.CreateDisplayColorAttr([(0.04,.46,.75)])
    assert base.GetRootLayer().Save()
    stage = Usd.Stage.CreateNew(str(folder/"scene.usdc"))
    UsdGeom.SetStageUpAxis(stage,"Z")
    UsdGeom.SetStageMetersPerUnit(stage,1)
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage,"/World").GetPrim())
    cam = UsdGeom.Camera.Define(stage,"/World/Top")
    cam.AddTranslateOp().Set((0,0,side*6))
    for i in range(side*side):
        prim = stage.OverridePrim(f"/World/M{i}")
        assert prim.GetReferences().AddReference("mesh.usdc")
        prim.SetInstanceable(i % 2 == 1)
        UsdGeom.Xformable(prim).AddTranslateOp().Set(
            ((i%side-(side-1)/2)*1.12,(i//side-(side-1)/2)*1.12,0))
    assert stage.GetRootLayer().Save()


def sample(folder, count, cells):
    elapsed = {}
    start = clock()
    stage = Usd.Stage.Open(str(folder/"scene.usdc"))
    elapsed["open"] = clock()-start
    prims = list(stage.Traverse())
    instances = [p for p in prims if p.IsInstance()]
    assert len(instances)==count//2 and len(prims)==count*3//2+2
    start = clock()
    for p in stage.GetDefaultPrim().GetChildren():
        if p.IsA(UsdGeom.Camera):
            continue
        p.GetAttribute("xformOp:translate").Set(Gf.Vec3d(0,0,1))
        if not p.IsInstance():
            UsdGeom.Mesh(p.GetChild("Grid")).CreateDisplayColorAttr([(.75,.15,.04)])
    elapsed["author"] = clock()-start
    start = clock()
    assert stage.GetRootLayer().Export(str(folder/"result.usdc"))
    elapsed["save"] = clock()-start
    del prims, instances, stage, p
    start = clock()
    check = Usd.Stage.Open(str(folder/"result.usdc"))
    elapsed["reopen"] = clock()-start
    start = clock()
    assert not check.GetCompositionErrors()
    meshes = [UsdGeom.Mesh(p.GetChild("Grid")) for p in check.GetDefaultPrim().GetChildren() if p.IsA(UsdGeom.Xform)]
    assert len(meshes)==count
    for m in meshes:
        assert m.GetPrim().GetParent().GetAttribute("xformOp:translate").Get()==Gf.Vec3d(0,0,1)
        assert abs(m.GetDisplayColorAttr().Get()[0][0] - (.04 if m.GetPrim().IsInstanceProxy() else .75)) < 1e-6
        assert len(m.GetPointsAttr().Get())==(cells+1)**2
        assert len(m.GetFaceVertexIndicesAttr().Get())==4*cells**2
    elapsed["inspect"] = clock()-start
    start = clock()
    bbox = UsdGeom.BBoxCache(Usd.TimeCode.Default(),[UsdGeom.Tokens.default_])
    assert not bbox.ComputeWorldBound(check.GetDefaultPrim()).ComputeAlignedRange().IsEmpty()
    elapsed["bounds"] = clock()-start
    return {k: v*1000 for k,v in elapsed.items()}


for side, cells in [(16,16),(40,32)]:
    folder = output/str(side)
    generate(folder, side, cells)
    times = []
    for _ in range(6):
        gc.collect()
        times.append(sample(folder, side**2,cells))
    summary = {k:[min(v),statistics.median(v),max(v)] for k in times[0]
               for v in [[x[k] for x in times[1:]]]}
    print(json.dumps(dict(sdk=lock["build_id"], python=sys.version, module=Usd.__file__,
        prims=side**2*3//2+2, instances=side**2//2, meshes=side**2, unique_mesh=1,
        points=side**2*(cells+1)**2, triangles=2*side**2*cells**2,
        bytes_by_layer={f.name:f.stat().st_size for f in folder.glob("*.usdc")},
        samples_ms=times, warm_min_median_max_ms=summary,
        peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)
