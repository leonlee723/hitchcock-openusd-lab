"""One trusted stage operation per isolated process, pinned to a single SDK."""
from pathlib import Path
import fcntl
import json
import os
import sys
import sysconfig
import time

sys.path.insert(0,str(Path(__file__).parent))
from common import (BASE, SDK, OLD, ROOT, X, W, LOCK, SOURCE, PROJECT, check, check_ref,
                    digest, job_dir, local, write, frozen, ref)
from mesh import decode

sdk=Path(sys.argv[1])
action=sys.argv[2]
check(sdk in (BASE,SDK) and sysconfig.get_config_var("SOABI")==LOCK["soabi"],"ABI")
sys.path.insert(0,str(sdk/LOCK["python_path"]))
from pxr import Usd, UsdGeom, UsdShade, Gf, Sdf, Vt
check(list(Usd.GetVersion())==LOCK["api"] and Path(Usd.__file__).is_relative_to(sdk),"pxr")
sys.path.append(str(X.parent/"compute04"))
from scene import create, MESH, CAM, MAT, RGB


def fixture(job):
    from usd import history, probe
    check(sdk==BASE and probe()["build_id"]==OLD,"authority")
    original=frozen()
    for rev in (0,1):
        info,points=history(PROJECT,rev)
        fd=os.open(SOURCE,os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        finally:
            os.close(fd)
        tx=info["transform"][3][0]
        w,h=(max(p[j] for p in points)-min(p[j] for p in points) for j in (0,1))
        check((w,h,tx)==(2.,1.,rev*.25) and info["indices"]==list(range(4)),"source")
        text="""#usda 1.0
(
    defaultPrim = "World"
    metersPerUnit = 1
    upAxis = "Y"
    timeCodesPerSecond = 24
    framesPerSecond = 24
)
def Xform "World"
{
"""
        for name,width,height,x,level in [("A",w,h,tx,6),("B",1.,.5,0.,1)]:
            text+=f'''    def Mesh "{name}" (prepend apiSchemas = ["LabPatchAPI"])
    {{
        double lab:width = {width}
        double lab:height = {height}
        int lab:levels = {level}
        int[] faceVertexCounts = [4]
        int[] faceVertexIndices = [0, 1, 2, 3]
        uniform token subdivisionScheme = "none"
        matrix4d xformOp:transform = ((1,0,0,0),(0,1,0,0),(0,0,1,0),({x},0,0,1))
        uniform token[] xformOpOrder = ["xformOp:transform"]
    }}
'''
        text+='''    def Scope "Marker" (prepend apiSchemas = ["LabMarkerAPI"])
    {
        double lab:weight = 0.25
        custom double lab:unused = 10
    }
}
'''
        path=job/f"r{rev}.usda"
        with path.open("x") as out:
            out.write(text)
        path.chmod(0o444)
        write(job/f"r{rev}.json",dict(source=info,fixture=digest(path),lock_available=True,
                                    project_hashes=original))
    check(frozen()==original,"source changed")


def oracle(job, bench=False):
    s=Usd.Stage.Open(str(local(job,"r1.usda")))
    a,b,m=[s.GetPrimAtPath("/World/"+k) for k in ("A","B","Marker")]
    s.GetRootLayer().SetPermissionToEdit(False)
    s.SetEditTarget(s.GetSessionLayer())
    width,height,xform=[a.GetAttribute(k) for k in ("lab:width","lab:height","xformOp:transform")]
    weight=m.GetAttribute("lab:weight")
    def xf(x):
        return Gf.Matrix4d(1).SetTranslate(Gf.Vec3d(x,0,0))
    def read(p,tc):
        return [p.GetAttribute(k).Get(tc) for k in ("lab:width","lab:height","xformOp:transform","lab:levels")]
    def compute(w,h,mat,level):
        tx=mat[3][0]
        points=[[i*w/2,j*h/2,0.] for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        box=[list(map(fn,zip(*points))) for fn in (min,max)]
        world=[[x+tx,y,z] for x,y,z in box]
        check(world==[[-w/2+tx,-h/2,0],[w/2+tx,h/2,0]],"analytic")
        return dict(points=points,local=box,world=world,n=(2**level+1)**2,faces=4**level)
    if bench:
        from bridge import caller
        from hashlib import sha256
        run=caller()
    for i in range(-1 if bench else 0,120 if bench else 13):
        t=time.perf_counter_ns()
        cpu=time.process_time_ns()
        tc=Usd.TimeCode.Default()
        if bench:
            phase="cold" if i<0 else ["repeat","width","transform","marker"][i//30]
            if phase=="width": width.Set(2. if i%2 else 3.)
            if phase=="transform": xform.Set(xf(.25 if i%2 else .75))
            if phase=="marker": weight.Set(.25 if i%2 else .75)
        else:
            phase=f"S{i}" if i<=8 else ["Default","T1","T2","T2"][i-9]
            if i==2: width.Set(3.)
            if i==3: xform.Set(xf(.75))
            if i==4: weight.Set(.75)
            if i==5: m.GetAttribute("lab:unused").Set(42.)
            if i==6: height.Set(2.)
            if i==7:
                width.Set(2.)
                height.Set(1.)
                xform.Set(xf(.25))
                weight.Set(.25)
            if i==9:
                width.Set(2.5,1.)
                width.Set(3.5,2.)
            if i>=10: tc=Usd.TimeCode(1 if i==10 else 2)
        start=time.perf_counter_ns()
        aa,bb,v=read(a,tc),read(b,tc),weight.Get(tc)
        middle=time.perf_counter_ns()
        row=dict(step=phase,A=compute(*aa),B=compute(*bb),marker=v*2,
                 inputs=[aa[0],aa[1],aa[2][3][0],v],timeCode=str(tc))
        analytic=time.perf_counter_ns()
        if bench:
            data,stats=run(aa,bb)
            row.update(stats)
        finish=time.perf_counter_ns()
        row.update(wall_us=(finish-t)/1000,cpu_us=(time.process_time_ns()-cpu)/1000,
                   marshal_us=(middle-start)/1000,compute_us=(finish-middle)/1000,analytic_us=(analytic-middle)/1000)
        if bench:
            row["sha256"]=[sha256(buf).hexdigest() for buf in data]
        print(json.dumps(row,allow_nan=False))
    check(not UsdGeom.Mesh(a).GetPointsAttr().HasAuthoredValueOpinion(),"authored points")


def bake(job, mode):
    from transfer import validate
    meta=validate(job)
    for step in ("S0","S2","S3"):
        record=meta["frames"][step]
        pts,ids,summary=decode(job/"graph-steps"/record["file"]["path"],*record["inputs"][:2],6)
        check(summary==record["geometry"],"summary")
        tx=record["inputs"][2]
        path=job/(step+".usdc")
        if mode=="write":
            check(sdk==BASE,"writer runtime")
            create(path,"blue",pts,ids,[(0,0,1)]*summary["quads"])
            stage=Usd.Stage.Open(str(path))
            mesh=UsdGeom.Mesh.Get(stage,MESH)
            mesh.AddTranslateOp().Set((tx,0,0))
            stage.GetPrimAtPath(CAM).GetAttribute("xformOp:translate").Set((.25,0,12))
            check(stage.GetRootLayer().Save(),"save")
            path.chmod(0o444)
            continue
        check_ref(job,json.loads(local(job,"assets.json").read_bytes())[step],path.name,"UsdGeomMesh/v1")
        s=Usd.Stage.Open(str(path))
        check(not s.GetCompositionErrors() and [l.realPath for l in s.GetUsedLayers() if not l.anonymous]==[str(path)],"closure")
        layer=s.GetRootLayer()
        layer.SetPermissionToEdit(False)
        layer.SetPermissionToSave(False)
        check(s.GetDefaultPrim().GetPath()=="/World" and UsdGeom.GetStageMetersPerUnit(s)==1 and
              UsdGeom.GetStageUpAxis(s)=="Y" and s.GetFramesPerSecond()==s.GetTimeCodesPerSecond()==24,"units")
        mesh=UsdGeom.Mesh.Get(s,MESH)
        v=mesh.GetPointsAttr().Get()
        q=mesh.GetFaceVertexIndicesAttr().Get()
        counts=mesh.GetFaceVertexCountsAttr().Get()
        check(mesh.GetPointsAttr().GetTypeName()==Sdf.ValueTypeNames.Point3fArray and
              mesh.GetSubdivisionSchemeAttr().Get()=="none" and list(map(tuple,v))==pts and list(q)==ids and
              list(counts)==[4]*4096 and UsdGeom.Mesh.ValidateTopology(q,counts,len(v))[0],"topology")
        check(mesh.GetExtentAttr().Get()==UsdGeom.PointBased.ComputeExtent(v) and
              mesh.GetNormalsInterpolation()=="uniform" and
              list(mesh.GetNormalsAttr().Get())==[Gf.Vec3f(0,0,1)]*4096,"normals")
        check(mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default())==
              Gf.Matrix4d(1).SetTranslate(Gf.Vec3d(tx,0,0)),"transform")
        mat=UsdShade.MaterialBindingAPI(mesh).ComputeBoundMaterial()[0]
        shader=UsdShade.Shader(mat.GetSurfaceOutput().GetConnectedSource()[0].GetPrim())
        check(mat.GetPath()==MAT and shader.GetIdAttr().Get()=="UsdPreviewSurface" and
              shader.GetInput("diffuseColor").Get()==Gf.Vec3f(*RGB["blue"]) and
              mesh.GetDisplayColorAttr().Get()[0]==Gf.Vec3f(.01,.99,.01),"shade")
        uv=UsdGeom.PrimvarsAPI(mesh).GetPrimvar("st")
        check(uv.GetInterpolation()=="vertex" and len(uv.Get())==4225,"uv")
        out=job/(mode+"-"+path.name)
        check(not out.exists() and layer.Export(str(out)) and
              Sdf.Layer.FindOrOpen(str(out)).ExportToString()==layer.ExportToString(),"re-export")
        print(json.dumps(dict(step=step,xml_free=True,sdk=str(sdk),tx=tx,extent=list(map(list,mesh.GetExtentAttr().Get())),
                              points=len(v),original=digest(path),export=digest(out),text_equal=True)))


if __name__=="__main__":
    folder=Path.cwd()
    if action=="bench":
        oracle(job_dir(folder.parent),True)
    else:
        job=job_dir(folder)
        if action=="source": fixture(job)
        elif action=="oracle": oracle(job)
        elif action in ("write","base","candidate"): bake(job,action)
        else: raise ValueError(action)
    (folder/(action+".maps")).write_text(Path("/proc/self/maps").read_text())
