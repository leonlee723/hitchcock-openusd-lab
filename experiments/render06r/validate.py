"""Geometric and temporal checks on the actual composed layers."""
from imports import *
import numpy as np
from world import fresh
w=Path(sys.argv[1])
d=w/'scenes0/Newton'
for case in ('cloth','softstiffdrag'):
    s=Usd.Stage.Open(str(d/('lit'+case+'.usda')))
    m=G.Mesh.Get(s,'/World/Props/Result/Visual')
    a=read(d/(case+'.json'))
    require(m.GetPointsAttr().GetTimeSamples()==list(range(25)) and m.GetDoubleSidedAttr().Get(),'times')
    ind=m.GetFaceVertexIndicesAttr()
    require(not ind.GetTimeSamples() and np.array_equal(ind.Get(),a['tri']) and
            all(i==3 for i in m.GetFaceVertexCountsAttr().Get()),'topology')
    for t in range(25):
        p=np.asarray(m.GetPointsAttr().Get(t))
        b=np.asarray(a['points'][t*10])[:,[0,2,1]]*[1,1,-1]
        require(np.max(abs(p-b))<1e-6 and np.allclose(m.GetExtentAttr().Get(t),[p.min(0),p.max(0)]),'extent')
    print(case,len(p),len(a['tri'])//3,m.GetNormalsAttr().HasAuthoredValue(),flush=True)
# Independent capture bake from this run. Require equivalence before using the locked render as a control.
src=w/'scenes0/SOURCE_PRISTINE'
job=w/'jobs/dynamic1'
out=job/'dynamic1'
r=read(out/'session.json')
v=read(out/'verified.json')
a=read(job/'A.json')
require(r['run_id']=='dynamic1' and r['revision']==rev and r['model']==read(src/'gs4/session.json')['model']
        and r['complete'] and v['build']==read(src/'transfer.json')['build'] and v['probe']==[480],'source')
states=np.load(check_ref(out,r['output'],'states.npy','poses-v1'),allow_pickle=False)
require(states.shape==(481,2,13) and states.dtype=='<f4' and sha(out/'states.npy')==sha(src/'gs4/states.npy'),'state')
for k in (0,80,240,480):
    require(np.array_equal(np.load(out/f'{k}.npz')['state'],states[k]) and read(out/f'{k}.json')['step']==k,'stale')
def y_up(v):return (v[0],v[2],-v[1])
s=fresh(job/'motion.usda',False,job/'A.usda')
s.SetStartTimeCode(0)
s.SetEndTimeCode(48)
frames=[]
for t,vs in enumerate(states[::10].astype(float).tolist()):
    frames.append(dict(frame=t,state=vs))
    tc=Usd.TimeCode(t)
    for obj,v in zip(r['projection']['objects'][1:],vs):
        p=s.GetPrimAtPath(obj['path'])
        p.GetAttribute('xformOp:translate').Set(Gf.Vec3d(*y_up(v)),tc)
        if t==0:
            xf=G.Xformable(p)
            shift=xf.GetOrderedXformOps()[0]
            rot=xf.AddOrientOp(G.XformOp.PrecisionDouble,'snapshot')
            xf.SetXformOpOrder([shift,rot])
        p.GetAttribute('xformOp:orient:snapshot').Set(Gf.Quatd(v[6],*y_up(v[3:6])).GetNormalized(),tc)
        body=P.RigidBodyAPI(p)
        body.GetVelocityAttr().Set(Gf.Vec3f(*y_up(v[7:])),tc)
        body.GetAngularVelocityAttr().Set(Gf.Vec3f(*map(math.degrees,y_up(v[10:]))),tc)
s.GetRootLayer().Save()
check_stage(job,dict(frames=frames,session=r))
print('motion',sha(job/'motion.usda'),sha(src/'motion.usda'))
require(sha(job/'motion.usda')==sha(src/'motion.usda') and all(sha(job/k)==h for k,h in a['closure'].items()),'equivalence')
shutil.copyfile(src/'lit.usda',job/'lit.usda')
write(out/'equivalent.json',dict(run=r['run_id'],state=sha(out/'states.npy'),motion=sha(job/'motion.usda'),
    light=sha(job/'lit.usda'),receipt=sha(out/'verified.json'),reference='SOURCE_PRISTINE/gs4',revision=rev))
