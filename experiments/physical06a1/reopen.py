"""Independent composed-stage check in a second SDK process."""
from snapshot import *
root=Path(sys.argv[1])
snap=read(root/'snap.json')
verify_snapshot(root,snap)
h=read(root/'handoff.json')
require(h['project']==root.name and h['revision']==snap['session']['revision'] and
    all(sha(root/k)==v for k,v in h['files'].items()),'stale')
stage=Usd.Stage.Open(str(root/'motion.usda'))
require(stage and not stage.GetCompositionErrors() and stage.GetRootLayer().subLayerPaths==['A.usda']
    and G.GetStageUpAxis(stage)=='Y' and G.GetStageMetersPerUnit(stage)==1 and
    stage.GetFramesPerSecond()==stage.GetTimeCodesPerSecond()==24 and
    stage.GetStartTimeCode()==0 and stage.GetEndTimeCode()==48,'stage')
for j,name in enumerate(('LightBox','HeavyBox')):
    prim=stage.GetPrimAtPath('/World/Props/'+name)
    pos,rot=G.Xformable(prim).GetOrderedXformOps()
    body=P.RigidBodyAPI(prim)
    require(P.MassAPI(prim).GetMassAttr().Get()==[2,6][j],'mass')
    for attr in (pos.GetAttr(),rot.GetAttr(),body.GetVelocityAttr(),body.GetAngularVelocityAttr()):
        require(attr.GetTimeSamples()==list(range(49)),'samples')
    for row in snap['frames']:
        t=row['frame']
        a=row['state'][j]
        q=rot.Get(t)
        norm=math.hypot(*a[3:7])
        require(math.dist(pos.Get(t),(a[0],a[2],-a[1]))<1e-6 and
            math.dist((q.GetReal(),*q.GetImaginary()),[v/norm for v in (a[6],a[3],a[5],-a[4])])<1e-6 and
            math.dist(body.GetVelocityAttr().Get(t),(a[7],a[9],-a[8]))<1e-5 and
            math.dist(body.GetAngularVelocityAttr().Get(t),list(map(math.degrees,(a[10],a[12],-a[11]))))<1e-4,'pose')
print('PASS SI 24fps 49 x 2 composed poses and velocity pairs',h['files']['motion.usda'])
