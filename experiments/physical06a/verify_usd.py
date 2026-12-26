"""Run under all three USD installations, independent from writer."""
from pxr import Usd,UsdGeom as G,UsdShade,Gf
from contract import *
import sys,struct
root=Path(sys.argv[1])
h=read(root/'handoff.json')
require(h['project']==root.name and all(sha(root/k)==v for k,v in h['files'].items()),'closure')
snap=read(root/'snap.json')
require(h['revision']==key(snap['closure'])==snap['session']['revision'],'stale')
def stage(name):
    s=Usd.Stage.Open(str(root/(name+'.usda')))
    require(s and not s.GetCompositionErrors() and s.GetTimeCodesPerSecond()==24 and
        G.GetStageUpAxis(s)=='Y' and G.GetStageMetersPerUnit(s)==1,'stage')
    c=G.Camera.Get(s,h['camera'])
    require(c.GetFocalLengthAttr().Get()==45 and c.GetHorizontalApertureAttr().Get()==27 and
        c.GetVerticalApertureAttr().Get()==15.1875 and
        tuple(c.ComputeLocalToWorldTransform(0.).ExtractTranslation())==(0,1.2,12),'camera')
    return s

s=stage('motion')
for k,name in enumerate(['LightBox','HeavyBox']):
    p=s.GetPrimAtPath('/World/Props/'+name)
    obj=G.Xformable(p)
    require(p.GetAttribute('physics:mass').Get()==[2,6][k] and
        p.GetAttribute('xformOp:translate').GetTimeSamples()==list(range(49)) and
        str(UsdShade.MaterialBindingAPI(p.GetChild('Visual')).ComputeBoundMaterial()[0].GetPath())
           =='/World/Looks/'+name+'Paint','binding')
    for i,row in enumerate(snap['frames']):
        x,y,z,a,b,c,w,*v=row['state'][k]
        mat=obj.ComputeLocalToWorldTransform(float(i))
        center=(x,z,-y)
        cache=G.BBoxCache(float(i),['default'])
        box=cache.ComputeWorldBound(p.GetChild('Visual')).ComputeAlignedRange()
        require(row['step']==10*i and abs(row['seconds']*24-i)<1e-6 and
            math.dist(mat.ExtractTranslation(),center)<1e-5 and math.dist(box.GetMidpoint(),center)<1e-5 and
            math.dist(box.GetSize(),(2,1,1))<.05 and
            math.dist(mat.TransformDir(Gf.Vec3d(1,0,0)),(1-2*(b*b+c*c),2*(a*c-w*b),-2*(a*b+w*c)))<1e-5 and
            math.dist(p.GetAttribute('physics:velocity').Get(float(i)),(v[0],v[2],-v[1]))<1e-5,'pose')
for name in ['cloth','softstiffdrag','quadrants']:
    s=stage(name)
    m=G.Mesh.Get(s,'/World/Props/Result/Visual')
    if name=='quadrants':
        src=[[v[:3] for v in struct.iter_unpack('<4f',(root/'q-exec-cuda-2.bin').read_bytes())]]
        ids=[0,1,2,3]
    else:
        data=read(root/(name+'.json'))
        ids=data['tri']
        src=[[(x,z,-y) for x,y,z in r] for r in data['points'][::10]]
        require(m.GetPointsAttr().GetTimeSamples()==list(range(25)),'time')
    require(list(m.GetFaceVertexIndicesAttr().Get())==ids and
        sum(m.GetFaceVertexCountsAttr().Get())==len(ids) and 0<=min(ids)<=max(ids)<len(src[0]),'topology')
    for i,row in enumerate(src):
        pts=m.GetPointsAttr().Get(float(i))
        require(len(pts)==len(row) and max(map(math.dist,pts,row))<1e-6 and
            m.GetExtentAttr().Get(float(i))==G.PointBased.ComputeExtent(pts),'points')
print(Usd.GetVersion(),h['run'],h['revision'],'PASS')
