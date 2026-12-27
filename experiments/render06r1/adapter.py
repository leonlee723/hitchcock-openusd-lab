"""Opt-in, non-destructive compatibility layers for constant analytic shapes."""
import sys,hashlib,json
from pathlib import Path
from pxr import Usd,UsdGeom as G,GeomUtil as U,UsdLux as L,UsdShade as S,Sdf,Gf
folder=Path(sys.argv[1])
src=folder/'instances.usda'
def digest():return hashlib.sha256(src.read_bytes()).hexdigest()
before=digest()
def derive(name):
    s=Usd.Stage.CreateNew(str(folder/(name+'.usda')))
    s.GetRootLayer().subLayerPaths=['instances.usda']
    G.SetStageUpAxis(s,'Y')
    G.SetStageMetersPerUnit(s,1.)
    s.SetFramesPerSecond(24)
    s.SetTimeCodesPerSecond(24)
    s.SetDefaultPrim(s.GetPrimAtPath('/World'))
    return s
def convert(s):
    mapping={}
    for prim in list(s.Traverse()):
        sphere=prim.IsA(G.Sphere)
        if not sphere and not prim.IsA(G.Cube): continue
        prop=G.Sphere(prim).GetRadiusAttr() if sphere else G.Cube(prim).GetSizeAttr()
        assert not prop.ValueMightBeTimeVarying() and prop.Get()>0
        size=prop.Get()
        gen=U.SphereMeshGenerator if sphere else U.CuboidMeshGenerator
        args=(64,32) if sphere else ()
        topology=gen.GenerateTopology(64,32,True) if sphere else gen.GenerateTopology()
        pts=gen.GeneratePoints(64,32,size) if sphere else gen.GeneratePoints(size,size,size)
        counts,idx=topology.GetFaceVertexCounts(),topology.GetFaceVertexIndices()
        assert sum(counts)==len(idx) and min(idx)>=0 and max(idx)<len(pts)
        if sphere:assert max(abs(p.GetLength()-size) for p in pts)<1e-6
        else:assert all(abs(abs(v)-size/2)<1e-6 for p in pts for v in p)
        path=prim.GetPath()
        mapping[str(path)]=dict(source=prim.GetTypeName(),derived=str(path),resolution=args,size=size)
        mesh=G.Mesh.Define(s,path)
        mesh.CreateSubdivisionSchemeAttr('none')
        mesh.CreatePointsAttr(pts)
        mesh.CreateFaceVertexCountsAttr(counts)
        mesh.CreateFaceVertexIndicesAttr(idx)
        mesh.CreateNormalsAttr(gen.GenerateNormals(*args))
        mesh.SetNormalsInterpolation(gen.GetNormalsInterpolation())
        mesh.CreateExtentAttr(G.PointBased.ComputeExtent(pts))
    return mapping
def texture(s,kind):
    sh=S.Shader.Get(s,'/World/Looks/FloorPaint/Surface')
    tex=S.Shader.Define(s,'/World/Looks/FloorPaint/Tex')
    tex.CreateIdAttr('UsdUVTexture')
    T=Sdf.ValueTypeNames
    tex.CreateInput('file',T.Asset).Set(Sdf.AssetPath('check.png'))
    tex.CreateInput('sourceColorSpace',T.Token).Set('sRGB' if kind=='texsrgb' else 'raw')
    uv=S.Shader.Define(s,'/World/Looks/FloorPaint/UV')
    uv.CreateIdAttr('UsdPrimvarReader_float2')
    uv.CreateInput('varname',T.Token).Set('st')
    tex.CreateInput('st',T.Float2).ConnectToSource(uv.CreateOutput('result',T.Float2))
    sh.GetInput('diffuseColor').ConnectToSource(tex.CreateOutput('rgb',T.Float3))
    if kind=='texflip':
        G.PrimvarsAPI(s.GetPrimAtPath('/World/Props/Floor/Visual')).GetPrimvar('st').Set([(1,0),(0,0),(0,1),(1,1)])
for name in ['adapt','complex','tex','texflip','texsrgb','double','expose','unnorm','dark','sphere1','sphere2','standalone','standmesh']:
    s=derive(name)
    key=L.DistantLight.Get(s,'/World/Lights/Key')
    if name.startswith('stand'):
        cube=G.Cube.Define(s,'/World/Props/Parent/Cube')
        cube.CreateSizeAttr(.6)
        parent=G.Xform.Define(s,'/World/Props/Parent')
        parent.AddTranslateOp().Set((0,.35,2))
        cube.AddRotateYOp().Set(30)
        cube.AddScaleOp().Set((.75,1,1))
    if name in ('adapt','complex','tex','texflip','texsrgb','standmesh'):
        mapping=convert(s)
    if name in ('tex','texflip','texsrgb','complex'):texture(s,name)
    if name=='complex':
        G.Mesh.Get(s,'/World/Props/Box/Visual').CreateSubdivisionSchemeAttr('catmullClark')
    if name=='double':key.CreateIntensityAttr(6.)
    if name=='expose':key.CreateExposureAttr(1.)
    if name=='unnorm':key.CreateNormalizeAttr(False)
    if name in ('dark','sphere1','sphere2'):key.CreateIntensityAttr(0.)
    if name in ('sphere1','sphere2','complex'):
        l=L.SphereLight.Define(s,'/World/Lights/Area')
        l.AddTranslateOp().Set((-2,2,3))
        l.CreateRadiusAttr(.5)
        l.CreateNormalizeAttr(True)
        l.CreateIntensityAttr(200 if name=='sphere2' else 100)
    assert s.GetRootLayer().Save()
    stage=Usd.Stage.Open(str(folder/(name+'.usda')))
    assert stage and not stage.GetCompositionErrors()
assert digest()==before
(folder/'mapping.json').write_text(json.dumps(dict(source=before,mapping=mapping,usd=Usd.GetVersion()),indent=2))
