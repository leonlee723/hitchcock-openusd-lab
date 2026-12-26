from pathlib import Path
import sys,json,hashlib
import numpy as np
from pxr import Usd,UsdGeom as G,Gf
root=Path(sys.argv[1])/'scenes0/Newton'
data={}
for k,x,y,z in [('cloth',.22,.23,1.95),('softstiffdrag',.08,.48,.82)]:
    dst=root/('litclose'+k+'.usda')
    s=Usd.Stage.CreateNew(str(dst))
    s.GetRootLayer().subLayerPaths=['lit'+k+'.usda']
    s.SetFramesPerSecond(24)
    s.SetTimeCodesPerSecond(24)
    G.SetStageMetersPerUnit(s,1)
    G.SetStageUpAxis(s,'Y')
    s.SetDefaultPrim(s.GetPrimAtPath('/World'))
    c=G.Camera.Get(s,'/World/Cameras/Front')
    mat=Gf.Matrix4d().SetLookAt(Gf.Vec3d(x,y+z*.55,z),Gf.Vec3d(x,y,-.1),Gf.Vec3d(0,1,0)).GetInverse()
    c.MakeMatrixXform().Set(mat)
    c.CreateClippingRangeAttr((.01,100))
    m=G.Mesh.Get(s,'/World/Props/Result/Visual')
    row=data[k]={}
    for t in (0,12,24):
        pts=np.asarray(m.GetPointsAttr().Get(t))
        idx=np.asarray(m.GetFaceVertexIndicesAttr().Get(t))
        assert np.isfinite(pts).all() and idx.min()>=0 and idx.max()<len(pts)
        row[t]=dict(vertices=len(pts),positions=hashlib.sha256(pts.tobytes()).hexdigest(),topology=hashlib.sha256(idx.tobytes()).hexdigest(),min=pts.min(0).tolist(),max=pts.max(0).tolist())
    assert len({r['topology'] for r in row.values()})==1
    assert s.GetRootLayer().Save()
(root/'close.json').write_text(json.dumps(data,indent=1))
