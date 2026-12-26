"""Build visual-only assets, a partial source and an isolated physics overlay."""
from pathlib import Path
import sys,math
from pxr import Gf,Sdf,Usd,UsdPhysics as P,UsdGeom as G,UsdShade as S,UsdLux,UsdSemantics
from contract import *

NAMES=['Ground','LightBox','HeavyBox']
BASE='/World/Props/'
TAGS={'LightBox':2.,'HeavyBox':6.}
IND=[0,3,2,1,4,5,6,7,0,1,5,4,3,7,6,2,0,4,7,3,1,2,6,5]

def fresh(path,z=False,parent=None):
    require(not path.exists(),"exists")
    s=Usd.Stage.CreateNew(str(path))
    if parent:
        s.GetRootLayer().subLayerPaths=[parent.name]
    s.SetDefaultPrim(G.Xform.Define(s,'/World').GetPrim())
    G.SetStageMetersPerUnit(s,.01 if z else 1.)
    G.SetStageUpAxis(s,'Z' if z else 'Y')
    P.SetStageKilogramsPerUnit(s,1.)
    s.SetTimeCodesPerSecond(24)
    s.SetFramesPerSecond(24)
    return s

def mesh(s,path,pts,ids,color):
    m=G.Mesh.Define(s,path)
    a=m.CreatePointsAttr(pts)
    m.CreateFaceVertexCountsAttr([4]*(len(ids)//4))
    m.CreateFaceVertexIndicesAttr(ids)
    m.CreateExtentAttr(G.PointBased.ComputeExtent(a.Get()))
    m.CreateSubdivisionSchemeAttr('none')
    m.CreateDisplayColorAttr([color])
    mat=S.Material.Define(s,'/World/Looks/'+path.split('/')[-2]+'Paint')
    sh=S.Shader.Define(s,str(mat.GetPath())+'/Surface')
    sh.CreateIdAttr('UsdPreviewSurface')
    sh.CreateInput('diffuseColor',Sdf.ValueTypeNames.Color3f).Set(color)
    sh.CreateOutput('surface',Sdf.ValueTypeNames.Token)
    mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(),'surface')
    S.MaterialBindingAPI.Apply(m.GetPrim()).Bind(mat)
    return m

def visual(path,z):
    s=fresh(path,z)
    def axes(x,y,h):
        return (100*x,100*y,100*h) if z else (x,h,-y)
    for i,name in enumerate(NAMES):
        obj=G.Xform.Define(s,BASE+name)
        obj.AddTranslateOp().Set(axes(*[(0,0,-.1),(-1.7,0,1.8),(1.7,0,1.8)][i]))
        obj.AddOrientOp(G.XformOp.PrecisionFloat).Set(Gf.Quatf(1))
        UsdSemantics.LabelsAPI.Apply(obj.GetPrim(),'role').CreateLabelsAttr(['package' if i else 'support'])
        a,b,c=(1,.5,.5) if i else (5,2,.1)
        pts=[axes(x,y,h) for h in (-c,c) for x,y in ((-a,-b),(a,-b),(a,b),(-a,b))]
        mesh(s,BASE+name+'/Visual',pts,IND,Gf.Vec3f(*((.06,.33,.88) if i else (.14,.16,.19))))
    cam=G.Camera.Define(s,'/World/Cameras/Front')
    cam.AddTranslateOp().Set(axes(0,-12,1.2))
    if z: cam.AddRotateXOp().Set(90.)
    cam.CreateFocalLengthAttr(45)
    cam.CreateHorizontalApertureAttr(27)
    cam.CreateVerticalApertureAttr(15.1875)
    light=UsdLux.DistantLight.Define(s,'/World/Lights/Key')
    light.CreateIntensityAttr(3.)
    light.AddRotateXOp().Set(60. if z else -30.)
    s.GetRootLayer().Save()

def inspect(s,name):
    p=s.GetPrimAtPath(BASE+name)
    m=G.Mesh.Get(s,BASE+name+'/Visual')
    pts=m.GetPointsAttr().Get()
    ext=G.PointBased.ComputeExtent(pts)
    require(ext==m.GetExtentAttr().Get() and len(pts)==8 and ext[0]==-ext[1] and
            list(m.GetFaceVertexIndicesAttr().Get())==IND and len(set(map(tuple,pts)))==8 and
            all(all(abs(q[i])==ext[1][i] for i in range(3)) for q in pts),'centered box only')
    mass=p.GetAttribute('physics:mass')
    authored=bool(mass and mass.HasAuthoredValueOpinion())
    return dict(id=name,path=str(p.GetPath()),extent=list(map(list,ext)),size=list(2*ext[1]),
                labels=list(UsdSemantics.LabelsAPI(p,'role').GetLabelsAttr().Get()),
                mass=mass.Get() if authored else None,
                source=Path(mass.GetPropertyStack()[0].layer.realPath).name if authored else None,
                state='authored' if authored else 'missing',collider=bool(p.GetChild("Proxy")))

def prepare(root,z):
    prefix='B' if z else 'A'
    def f(n):return root/(prefix+n+'.usda')
    visual(f('Visual'),z)
    s=fresh(f('Partial'),z,f('Visual'))
    P.MassAPI.Apply(s.GetPrimAtPath(BASE+'LightBox')).CreateMassAttr(2.)
    s.GetRootLayer().Save()
    original={p.name:sha(p) for p in (f('Visual'),f('Partial'))}
    source=key(original)
    scan=[inspect(s,n) for n in NAMES]
    require(scan[1]['mass']==2 and scan[2]['mass'] is None and not any(o['collider'] for o in scan),'inspection')
    changes=[]
    scale=G.GetStageMetersPerUnit(s)
    for o in scan:
        name=o['id']
        dims=[a*scale for a in o['size']]
        if name in TAGS:
            m=TAGS[name]
            if o['mass'] is not None:require(m==o['mass'],'protected')
            changes.extend([(name,'mass','kg',m,'authored' if o['source'] else 'synthetic-label'),
                        (name,'inertia','kg m^2',moment(dims,m),'solid box m*(a^2+b^2)/12'),
                        (name,'COM','m',[0,0,0],'uniform centered solid'),
                        (name,'principalAxes','wxyz',[1,0,0,0],'local box axes'),
                        (name,'rigid','bool',True,'test profile')])
        changes.extend([(name,'proxy','m',dims,'local AABB'),(name,'friction','1',.5,'test assumption'),
                        (name,'restitution','1',0.,'test assumption')])
    evidence=[dict(prim=BASE+n,revision=source,field=k,unit=u,value=v,method=m,synthetic=True,measured=False,
            current=2 if n=='LightBox' and k=='mass' else None,
            origin='authored' if m=='authored' else 'estimated' if m=='test assumption' else
                'authored' if m in ('test profile','synthetic-label') else 'derived',
            proof=original,approval='test only',validation='V1/box-v1 + solver V2') for n,k,u,v,m in changes]
    unknown=dict(prim=BASE+'HeavyBox',field='mass',value=None,status='REVIEW_REQUIRED',origin='unknown',
                 if_uniform_density_kg_m3=3,estimate_kg=3*math.prod(a*scale for a in scan[2]['size']),
                 applied=False,reason='no physical measurement; only synthetic label allowed')
    # Inject a 50% undersized proposed proxy and repair only that field.
    want=scan[2]['size']
    bad=[v/2 for v in want]
    require(any(a<b for a,b in zip(bad,want)),'negative control')
    repair=dict(field='HeavyBox.proxy',before=bad,after=want,diagnostic='V1_UNDERCOVER',authorized=['HeavyBox.proxy'])
    s=fresh(f('Patch'),z,f('Partial'))
    scene=P.Scene.Define(s,'/World/Physics')
    scene.CreateGravityDirectionAttr((0,0,-1) if z else (0,-1,0))
    scene.CreateGravityMagnitudeAttr(9.81/scale)
    material=S.Material.Define(s,'/World/Looks/Contact')
    mat=P.MaterialAPI.Apply(material.GetPrim())
    mat.CreateStaticFrictionAttr(.5); mat.CreateDynamicFrictionAttr(.5); mat.CreateRestitutionAttr(0)
    for o in scan:
        p=s.GetPrimAtPath(o['path'])
        cube=G.Cube.Define(s,o['path']+'/Proxy')
        cube.CreateSizeAttr(1.)
        cube.AddScaleOp().Set(Gf.Vec3f(*o['size']))
        cube.CreatePurposeAttr('guide')
        P.CollisionAPI.Apply(cube.GetPrim()).CreateCollisionEnabledAttr(True)
        S.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(material,materialPurpose='physics')
        if o['id'] in TAGS:
            rigid=P.RigidBodyAPI.Apply(p)
            rigid.CreateRigidBodyEnabledAttr(True)
            rigid.CreateVelocityAttr((0,0,0)); rigid.CreateAngularVelocityAttr((0,0,0))
            ma=P.MassAPI.Apply(p)
            m=TAGS[o['id']]
            if o['mass'] is None:ma.CreateMassAttr(m)
            ma.CreateCenterOfMassAttr((0,0,0))
            ma.CreatePrincipalAxesAttr(Gf.Quatf(1))
            ma.CreateDiagonalInertiaAttr(Gf.Vec3f(*moment(o['size'],m)))
    s.GetRootLayer().Save()
    digest=sha(f('Patch'))
    decision=dict(scope="synthetic-test-only",source=source,patch=digest,accept=True)
    for replacement,known in [({'accept':False},True),({'patch':'changed'},True),({'source':'old'},True),({},False)]:
        try:review(decision|replacement,source,digest,known)
        except ValueError:continue
        raise AssertionError('invalid review')
    review(decision,source,digest,True)
    final=fresh(f(''),z,f('Patch'))
    final.GetRootLayer().Save()
    require(all(sha(root/k)==v for k,v in original.items()),'changed source')
    write(root/(prefix+'.review.json'),dict(original=original,inspection=scan,fields=evidence,unknown=unknown,
          repair=repair,decision=decision,rejected=['deny','changed','stale','unknown'],published=False))


if __name__=='__main__' and sys.argv[1]=='make':
    for z in [False,True]:prepare(Path(sys.argv[2]),z)

def project(root,prefix):
    path=root/(prefix+'.usda')
    s=Usd.Stage.Open(str(path))
    require(s and not s.GetCompositionErrors() and G.StageHasAuthoredMetersPerUnit(s) and
            s.HasAuthoredMetadata('upAxis') and P.StageHasAuthoredKilogramsPerUnit(s) and
            P.GetStageKilogramsPerUnit(s)==1 and s.GetTimeCodesPerSecond()==s.GetFramesPerSecond()==24,'stage')
    closure={Path(l.realPath).name:sha(Path(l.realPath)) for l in s.GetUsedLayers() if not l.anonymous}
    report=read(root/(prefix+'.review.json'))
    review(report['decision'],key({n:closure[n] for n in report['original']}),closure[prefix+'Patch.usda'],True)
    z=G.GetStageUpAxis(s)=='Z'
    unit=G.GetStageMetersPerUnit(s)
    def si(a,dim=1,sign=True):
        x,y,h=a if z else (a[0],-a[2] if sign else a[2],a[1])
        return [round(b*unit**dim,6) for b in (x,y,h)]
    scene=P.Scene.Get(s,'/World/Physics')
    gravity=si(scene.GetGravityDirectionAttr().Get()*scene.GetGravityMagnitudeAttr().Get())
    objects=[]
    for name in NAMES:
        o=inspect(s,name)
        p=s.GetPrimAtPath(o['path'])
        cube=G.Cube(p.GetChild('Proxy'))
        require(cube.GetSizeAttr().Get()==1 and list(cube.GetPrim().GetAttribute('xformOp:scale').Get())==o['size'] and
                P.CollisionAPI(cube).GetCollisionEnabledAttr().Get() and
                p.GetAttribute("xformOp:orient").Get()==Gf.Quatf(1),'coverage')
        mat=S.MaterialBindingAPI(cube).ComputeBoundMaterial('physics')[0]
        api=P.MaterialAPI(mat)
        mu=api.GetDynamicFrictionAttr().Get()
        require(mu==api.GetStaticFrictionAttr().Get() and mat.GetPath()=='/World/Looks/Contact','binding')
        rigid=P.RigidBodyAPI(p)
        item=dict(id=name,path=o['path'],size=si(o['size'],sign=False),role=o['labels'],
                  pos=si(G.Xformable(p).ComputeLocalToWorldTransform(Usd.TimeCode.Default()).ExtractTranslation()),
                  collider='box',dynamic=bool(rigid),mu=mu,bounce=api.GetRestitutionAttr().Get(),mass=o['mass'])
        if rigid:
            ma=P.MassAPI(p)
            require(rigid.GetRigidBodyEnabledAttr().Get() and ma.GetPrincipalAxesAttr().Get()==Gf.Quatf(1) and
                    rigid.GetVelocityAttr().Get()==rigid.GetAngularVelocityAttr().Get()==Gf.Vec3f(0),'initial')
            if name=='LightBox':require(o['source']==prefix+'Partial.usda','protected mass')
            item.update(com=si(ma.GetCenterOfMassAttr().Get()),inertia=si(ma.GetDiagonalInertiaAttr().Get(),2,False))
        objects.append(item)
    model=valid(dict(objects=objects,gravity=[round(v,4) for v in gravity],dt=1/240,duration=2,frame='Z-up SI'))
    require([(o['pos'],o['size'],o['mass']) for o in objects]==[
        ([0,0,-.1],[10,4,.2],None),([-1.7,0,1.8],[2,1,1],2),([1.7,0,1.8],[2,1,1],6)],'SI oracle')
    result=dict(schema='box-v1',revision=key(closure),closure=closure,root=path.name,unit=unit,
                axis='Z' if z else 'Y',evidence=ref(root/(prefix+'.review.json'),'fields-v1'),model=model)
    write(root/(prefix+'.json'),result)
    print(prefix,result['revision'],model)
    return model

if __name__=='__main__' and sys.argv[1]=='project':
    require(project(Path(sys.argv[2]),'A')==project(Path(sys.argv[2]),'B'),'equivalence')

