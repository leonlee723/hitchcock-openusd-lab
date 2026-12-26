"""Frontal patches, fixed plane geometry. Probe texture origin and red/blue control."""
from pxr import Usd,UsdGeom as G,UsdShade as S,Sdf,UsdLux
from pathlib import Path
import sys
folder=Path(sys.argv[1])
T=Sdf.ValueTypeNames
for name in ('raw','flip','srgb','badshader','badport','absent','unbound','reverse','both','flatred','flatblue','matte','polished','conductor'):
    s=Usd.Stage.CreateNew(str(folder/('patch'+name+'.usda')))
    s.GetRootLayer().subLayerPaths=['planes.usda']
    G.SetStageUpAxis(s,'Y')
    G.SetStageMetersPerUnit(s,1)
    s.SetFramesPerSecond(24)
    s.SetTimeCodesPerSecond(24)
    s.SetDefaultPrim(s.GetPrimAtPath('/World'))
    UsdLux.DistantLight.Get(s,'/World/Lights/Key').GetPrim().GetAttribute('xformOp:rotateXYZ').Set((0,0,0))
    for i in (0,1):
        m=G.Mesh.Get(s,f'/World/Props/P{i}/Visual')
        sh=S.Shader.Get(s,f'/World/Looks/P{i}Paint/Surface')
        if name=='unbound':
            S.MaterialBindingAPI(m).UnbindDirectBinding()
        if name in ('reverse','both'):
            if i==0:m.CreateFaceVertexIndicesAttr([3,2,1,0])
            m.CreateDoubleSidedAttr(name=='both')
        if name=='badshader':sh.CreateIdAttr('NotARegisteredShader')
        if name=='badport':sh.CreateInput('invalidPort',T.Float).Set(1.)
        if name in ('flatred','flatblue','matte','polished','conductor'):
            sh.GetInput('diffuseColor').Set((.05,.1,.9) if name=='flatblue' else (.9,.1,.05))
            sh.CreateInput('roughness',T.Float).Set(.1 if name=='polished' else .7)
            sh.CreateInput('metallic',T.Float).Set(1. if name=='conductor' else 0.)
        if name in ('raw','flip','srgb','absent'):
            G.PrimvarsAPI(m).CreatePrimvar('st',T.TexCoord2fArray,'vertex').Set([(1,0),(0,0),(0,1),(1,1)] if name=='flip' else [(0,0),(1,0),(1,1),(0,1)])
            tex=S.Shader.Define(s,f'/World/Looks/P{i}Paint/File')
            tex.CreateIdAttr('UsdUVTexture')
            tex.CreateInput('sourceColorSpace',T.Token).Set('sRGB' if name=='srgb' else 'raw')
            tex.CreateInput('file',T.Asset).Set(Sdf.AssetPath('absent.png' if name=='absent' else 'check.png'))
            reader=S.Shader.Define(s,f'/World/Looks/P{i}Paint/UV')
            reader.CreateIdAttr('UsdPrimvarReader_float2')
            reader.CreateInput('varname',T.Token).Set('st')
            tex.CreateInput('st',T.Float2).ConnectToSource(reader.CreateOutput('result',T.Float2))
            sh.GetInput('diffuseColor').ConnectToSource(tex.CreateOutput('rgb',T.Float3))
    assert s.GetRootLayer().Save()
