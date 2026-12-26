from imports import *
from pxr import UsdLux, UsdShade as S, Sdf
from world import fresh, mesh, IND
import numpy as np

def setup(s,light=3):
    c=G.Camera.Define(s,'/World/Cameras/Front')
    c.CreateFocalLengthAttr(45)
    c.CreateHorizontalApertureAttr(27)
    c.CreateVerticalApertureAttr(15.1875)
    c.CreateClippingRangeAttr((.1,100))
    c.AddTranslateOp().Set((0,0,12))
    l=UsdLux.DistantLight.Define(s,'/World/Lights/Key')
    l.CreateIntensityAttr(light)
    l.CreateNormalizeAttr(True)
    l.AddRotateXYZOp().Set((-30,20,0))
    return c

def fixtures(folder):
    for case in ('base','dim','subdiv','rough','metal','dof','blur','curves','instances','planes','area'):
        s=fresh(folder/(case+'.usda'))
        c=setup(s,1 if case=='dim' else 3)
        if case=='planes':
            for i,z in enumerate((2,-2)):
                x=-1.5+3*i
                m=mesh(s,f'/World/Props/P{i}/Visual',[(x-1,-1,z),(x+1,-1,z),(x+1,1,z),(x-1,1,z)],[0,1,2,3],(.7,.3,.1))
                m.CreateNormalsAttr([(0,0,1)]*4)
                m.SetNormalsInterpolation('faceVarying')
            s.GetRootLayer().Save()
            continue
        if case=='dof':
            c.CreateFocusDistanceAttr(10.)
            c.CreateFStopAttr(2.)
        if case=='blur':
            c.CreateShutterOpenAttr(-.5)
            c.CreateShutterCloseAttr(.5)
        if case=='area':
            l=UsdLux.SphereLight.Define(s,'/World/Lights/Fill')
            l.AddTranslateOp().Set((-2,2,3))
            l.CreateRadiusAttr(.5)
            l.CreateIntensityAttr(100)
        pts=[(x,y,z) for y in (-.65,.65) for x,z in ((-.65,.65),(.65,.65),(.65,-.65),(-.65,-.65))]
        m=mesh(s,'/World/Props/Box/Visual',pts,IND,(.85,.24,.06))
        m.CreateDoubleSidedAttr(True)
        op=m.AddTranslateOp()
        for t,x in ((0,-1.25),(1,-.25)):op.Set((x,0,2),t)
        if case=='subdiv':m.CreateSubdivisionSchemeAttr('catmullClark')
        sh=S.Shader.Get(s,'/World/Looks/BoxPaint/Surface')
        sh.CreateInput('roughness',Sdf.ValueTypeNames.Float).Set(.96 if case=='rough' else .16)
        sh.CreateInput('metallic',Sdf.ValueTypeNames.Float).Set(float(case=='metal'))
        b=G.Sphere.Define(s,'/World/Props/Ball')
        b.CreateRadiusAttr(.78)
        b.AddTranslateOp().Set((1.15,.03,-.5))
        b.CreateDisplayColorAttr([(.1,.45,.85)])
        S.MaterialBindingAPI.Apply(b.GetPrim()).Bind(S.Material.Get(s,"/World/Looks/BoxPaint"))
        m=mesh(s,'/World/Props/Floor/Visual',[(-5,-.78,4),(5,-.78,4),(5,-.78,-5),(-5,-.78,-5)],[0,1,2,3],(.38,.4,.44))
        m.GetFaceVertexIndicesAttr().Set([0,1,2,0,2,3])
        m.GetFaceVertexCountsAttr().Set([3,3])
        m.CreateNormalsAttr([(0,1,0)]*4)
        m.SetNormalsInterpolation('vertex')
        G.PrimvarsAPI(m).CreatePrimvar('st',Sdf.ValueTypeNames.TexCoord2fArray,'vertex').Set([(0,0),(1,0),(1,1),(0,1)])
        if case=='curves':
            a=G.BasisCurves.Define(s,'/World/Props/Strands')
            a.CreateTypeAttr('linear')
            a.CreateCurveVertexCountsAttr([3,3])
            a.CreatePointsAttr([(-.3,-.75,1),(0,.2,1),(-.4,1,1),(.1,-.75,1),(.25,0,1),(.4,1,1)])
            a.CreateWidthsAttr([.08,.16])
            a.SetWidthsInterpolation('uniform')
        if case=='instances':
            a=G.PointInstancer.Define(s,'/World/Props/Group')
            proto=G.Cube.Define(s,'/World/Props/Group/Proto')
            proto.CreateSizeAttr(.4)
            a.CreatePrototypesRel().AddTarget(proto.GetPath())
            a.CreateProtoIndicesAttr([0,0])
            a.CreateIdsAttr([42,54])
            a.CreatePositionsAttr([(-.2,1,0),(.5,1,0)])
        s.GetRootLayer().Save()

def typed(w,folder):
    src=old/'jobs/SOURCE_PRISTINE'
    j=w/'jobs/q1'
    log=read(src/'bridge-cuda-warm.json')
    for d in (src/'cuda-warm',j/'q1'):
        receipt=read(d/'verified.json')
        require(receipt['manifest']==(LOCK/'SOURCE_PRISTINE.sha256').read_text().strip() and
            receipt['device']=='cuda' and receipt['task']=='bridge','receipt')
    items=[]
    for item in log:
        i=item['version']
        if i not in (0,2):continue
        kind=item['path']
        r=item['source']
        require(r==read(src/'exec.json')[str(i)] and r['revision']==rev and sha(src/'params.usda')==r['source'],'revision')
        data=check_ref(src,r[kind],f'{kind}{i}.bin','xy-4x3-f32le-m/v1')
        out=check_ref(src,item['output'],f'q-{kind}-cuda-{i}.bin','xyzr-4x4-f32le-m/v1')
        require(sha(out)==sha(j/out.name)==sha(old/'jobs/SOURCE_CUSTOM'/out.name),'output')
        p=np.fromfile(data,'<f4').reshape(4,3).astype(float)
        q=np.fromfile(out,'<f4').reshape(4,4)
        ref=np.column_stack((.25-p[:,1],p[:,0]-.125,p[:,2]+.5,np.linalg.norm(p,axis=1)))
        require(np.max(abs(ref-q))<3e-6 and np.ptp(p,axis=0)[:2].tolist()==r['dims'],'oracle')
        s=fresh(folder/f'q-{kind}{i}.usda')
        setup(s)
        m=mesh(s,'/World/Props/Result/Visual',q[:,:3].tolist(),[0,1,2,3],(.08,.48,.85))
        m.CreateNormalsAttr([(0,0,1)]*4)
        m.SetNormalsInterpolation('vertex')
        s.GetRootLayer().Save()
        items.append(dict(name=out.name,sha=sha(out),source=r['semantic'],dims=r['dims'],maxError=float(np.max(abs(ref-q)))))
    require(len(items)==4,'coverage')
    write(folder/'typed.json',items)

def exec_bake(folder):
    src=R/'.lab/compute05/run.vhcwc2lu'
    manifest=read(src/'manifest.json')
    for i in (0,2):
        f=src/f'S{i}.usdc'
        require(sha(f)==manifest['assets'][f.stem]['sha256']==read(R/'reports/phase-0-6a/local-files.json')[str(f.relative_to(R))]['sha256'],'exec')
        shutil.copyfile(f,folder/f.name)
        s=Usd.Stage.Open(str(folder/f.name))
        p=G.Mesh.Get(s,'/World/Props/Patch')
        pts=np.asarray(p.GetPointsAttr().Get())
        level=int(math.log2(math.sqrt(len(pts))-1))
        extent=1-sum(4.**-j for j in range(2,level+1))
        require(abs(float(np.ptp(pts[:,0]))-extent*(2 if i==0 else 3))<1e-6,'width')
        print(f.name,pts.shape,np.ptp(pts,axis=0),[str(a.GetPath()) for a in s.Traverse() if a.IsA(G.Camera) or a.HasAPI(UsdLux.LightAPI)])
if __name__=='__main__':
    w=Path(sys.argv[1])
    folder=w/sys.argv[2]
    folder.mkdir()
    fixtures(folder)
    typed(w,folder)
    exec_bake(folder)
