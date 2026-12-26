"""Validate original jobs before relocating, never rewrite historical receipts."""
from pathlib import Path
import sys, math, shutil, struct
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physical06a1'))
import snapshot as g
import contract as n
from pxr import Usd, UsdGeom as G, Gf, UsdPhysics as P
from contract import read, sha, require, write, check_ref
from source_identity import LOCK, key
R=Path.cwd()
old=R/'.lab/physical061'
rev='65e5f037afc66247f731b7c1ae4d667798d52e853a873903bc5754d1165a8923'

def check_stage(dst:Path, snap:dict):
    s=Usd.Stage.Open(str(dst/'motion.usda'))
    require(s and not s.GetCompositionErrors() and s.GetRootLayer().subLayerPaths==['A.usda']
        and G.GetStageUpAxis(s)=='Y' and G.GetStageMetersPerUnit(s)==1 and
        s.GetFramesPerSecond()==s.GetTimeCodesPerSecond()==24 and
        s.GetStartTimeCode()==0 and s.GetEndTimeCode()==48,'stage')
    cam=G.Camera.Get(s,'/World/Cameras/Front').GetCamera(0)
    require((cam.focalLength,cam.horizontalAperture,cam.verticalAperture)==(45,27,15.1875)
            and cam.transform==Gf.Matrix4d().SetTranslate(Gf.Vec3d(0,1.2,12)),'camera')
    projected={}
    for j,name in enumerate(('LightBox','HeavyBox')):
        path='/World/Props/'+name
        require(snap['session']['projection']['objects'][j+1]['path']==path,'identity')
        prim=s.GetPrimAtPath(path)
        pos,rot=G.Xformable(prim).GetOrderedXformOps()
        body=P.RigidBodyAPI(prim)
        require(P.MassAPI(prim).GetMassAttr().Get()==[2,6][j],'mass')
        for attr in (pos.GetAttr(),rot.GetAttr(),body.GetVelocityAttr(),body.GetAngularVelocityAttr()):
            require(attr.GetTimeSamples()==list(range(49)),'samples')
        projected[path]=[]
        for row in snap['frames']:
            t=row['frame']
            a=row['state'][j]
            q=rot.Get(t)
            norm=math.hypot(*a[3:7])
            require(abs(norm-1)<1e-4 and math.dist(pos.Get(t),(a[0],a[2],-a[1]))<1e-6 and
                math.dist((q.GetReal(),*q.GetImaginary()),[v/norm for v in (a[6],a[3],a[5],-a[4])])<1e-6 and
                math.dist(body.GetVelocityAttr().Get(t),(a[7],a[9],-a[8]))<1e-5 and
                math.dist(body.GetAngularVelocityAttr().Get(t),list(map(math.degrees,(a[10],a[12],-a[11]))))<1e-4,'pose')
            bbox=G.BBoxCache(t,['default','render']).ComputeWorldBound(prim).ComputeAlignedRange()
            require(not bbox.IsEmpty(),'bounds')
            x,y,z=pos.Get(t)
            projected[path].append([t,480+1600*x/(12-z),270-1600*(y-1.2)/(12-z),list(bbox.GetMin()),list(bbox.GetMax())])
    return projected

def transfer(w:Path,v:str):
    genesis=v!='Newton'
    root=old/'jobs'/v if genesis else R/'.lab/physical06a/world.BTGVLpa2'
    h=read(root/'handoff.json')
    snap=read(root/'snap.json')
    run='gs4' if genesis else 'nt4'
    require(h['run']==run and h['revision']==rev and h['project']==root.name and h['published'] is False and
        len(h['files'])==(10 if genesis else 14) and read(root/run/'session.json')==snap['session'],'handoff')
    (g if genesis else n).verify_snapshot(root,snap)
    a=read(root/'A.json')
    check_ref(root,a['evidence'],'A.review.json','fields-v1')
    require(a['revision']==rev and all(sha(root/k)==d for k,d in a['closure'].items()),'closure')
    info=dict(original=str(root),handoff=h,variant=v,source=sha(root/'handoff.json'),state=snap['session']['output'])
    if genesis:
        f=old/'manifests'/(v+'.json')
        m=read(f)
        receipt=read(root/run/'verified.json')
        require(sha(f)==(LOCK/(v+'.sha256')).read_text().strip()==receipt['manifest'] and
            key(m['inputs'])==m['build_id']==receipt['build'] and m['inputs']['variant']==v and
            sha(Path(receipt['native']))==receipt['sha256'] and
            (receipt['marker']=='hitchcock-qd-diagnostic-v1')==(v=='SOURCE_CUSTOM'),'identity')
        info.update(build=m['build_id'],manifest=sha(f),receipt=sha(root/run/'verified.json'))
        require(info['state']['sha256']=='380e56dd2fd042d53b84c8b075ae789b8919918f9df6709c9b7d93bedbce5de4','state')
    dst=w/v
    dst.mkdir()
    for name,digest in {**h['files'],'A.review.json':a['evidence']['sha256']}.items():
        p=root/name
        require(p.resolve()==p and p.is_relative_to(root) and sha(p)==digest,'source')
        (dst/name).parent.mkdir(exist_ok=True)
        shutil.copyfile(p,dst/name)
        require(sha(dst/name)==digest,'copy')
    info['projection']=check_stage(dst,snap)
    write(dst/'transfer.json',info)
    print(v,len(h['files']),info.get('build'),h['files']['motion.usda'],flush=True)

if __name__=='__main__':
    w=Path(sys.argv[1])
    w.mkdir()
    for v in ('Newton','SOURCE_PRISTINE','SOURCE_CUSTOM','WHEEL_REF'):
        transfer(w,v)
