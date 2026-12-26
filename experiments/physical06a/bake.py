"""Consume immutable worker copies in the production SDK process."""
from world import *
import struct

root=Path(sys.argv[1])
snap=read(root/'snap.json')
verify_snapshot(root,snap)
session=snap['session']
src=read(root/'A.json')
require(snap['project']==root.name and session==read(root/session['run_id']/'session.json')
    and session['revision']==key(src['closure']) and session['projection']==src['model']
    and all(sha(root/k)==v for k,v in src['closure'].items()),'stale')
inputs=read(root/'exec.json')
def check_bridge():
    for device in ['cpu','cuda']:
        for mode in ['warm','cold']:
            rows=read(root/f'bridge-{device}-{mode}.json')
            require(len(rows)==(10 if mode=='warm' else 2),'incomplete')
            for r in rows:
                i=r['version']
                item=inputs[str(i)]
                require(r['source']==item and item['revision']==session['revision'],'revision')
                p=check_ref(root,item[r['path']],r['path']+str(i)+'.bin','xy-4x3-f32le-m/v1')
                q=check_ref(root,r['output'],f"q-{r['path']}-{device}-{i}.bin",'xyzr-4x4-f32le-m/v1')
                out=list(struct.iter_unpack('<4f',q.read_bytes()))
                pts=list(struct.iter_unpack('<3f',p.read_bytes()))
                require(len(out)==len(pts)==4 and all(math.dist(o,(.25-y,x-.125,z+.5,math.hypot(x,y,z)))<3e-6
                   for o,(x,y,z) in zip(out,pts)),'oracle')
                if i==2 and device=='cuda' and r['path']=='exec':selected=out
    return selected

def y_up(v):return (v[0],v[2],-v[1])
def timed(name,end,parent):
    s=fresh(root/name,False,root/parent)
    s.SetStartTimeCode(0)
    s.SetEndTimeCode(end)
    return s

pts=check_bridge()
s=timed('motion.usda',48,'A.usda')
for row in snap['frames']:
    tc=Usd.TimeCode(row['frame'])
    for obj,v in zip(session['projection']['objects'][1:],row['state']):
        p=s.GetPrimAtPath(obj['path'])
        p.GetAttribute('xformOp:translate').Set(Gf.Vec3d(*y_up(v)),tc)
        if not row['frame']:
            xf=G.Xformable(p)
            shift=xf.GetOrderedXformOps()[0]
            rot=xf.AddOrientOp(G.XformOp.PrecisionDouble,'snapshot')
            xf.SetXformOpOrder([shift,rot])
        p.GetAttribute('xformOp:orient:snapshot').Set(Gf.Quatd(v[6],*y_up(v[3:6])).GetNormalized(),tc)
        body=P.RigidBodyAPI(p)
        body.GetVelocityAttr().Set(Gf.Vec3f(*y_up(v[7:])),tc)
        body.GetAngularVelocityAttr().Set(Gf.Vec3f(*map(math.degrees,y_up(v[10:]))),tc)
s.GetRootLayer().Save()
for name in ['quadrants','cloth','softstiffdrag']:
    s=timed(name+'.usda',24,'AVisual.usda')
    # Keep camera/light, deactivate boxes for the independent geometry sample.
    for obj in NAMES[1:]:s.GetPrimAtPath(BASE+obj).SetActive(False)
    parent=G.Xform.Define(s,BASE+'Result')
    parent.AddTranslateOp().Set(Gf.Vec3d(0,1 if name=='quadrants' else 0,0))
    path=BASE+'Result/Visual'
    if name=='quadrants':
        mesh(s,path,[p[:3] for p in pts],[0,1,2,3],(.8,.3,.1))
    else:
        data=read(root/(name+'.json'))
        tri=data['tri']
        m=mesh(s,path,[y_up(p) for p in data['points'][0]],tri,(.2,.6,.2))
        m.GetFaceVertexCountsAttr().Set([3]*(len(tri)//3))
        m.CreateDoubleSidedAttr(True)
        for j,v in enumerate(data['points'][::10]):
            m.GetPointsAttr().Set([y_up(p) for p in v],float(j))
            m.GetExtentAttr().Set(G.PointBased.ComputeExtent(m.GetPointsAttr().Get(float(j))),float(j))
    s.GetRootLayer().Save()
assets=list(src['closure'])+['motion.usda','snap.json','quadrants.usda','cloth.usda','softstiffdrag.usda',
    'q-exec-cuda-2.bin','cloth.json','softstiffdrag.json','A.json','A.review.json']
write(root/'handoff.json',dict(run=session['run_id'],revision=session['revision'],resolution=[960,540],
      camera='/World/Cameras/Front',lens=45,aperture=[27,15.1875],project=root.name,
      files={k:sha(root/k) for k in assets},published=False))
print('24 bridge results; 49 poses; 25 frames per deformation')
