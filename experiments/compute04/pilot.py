"""CPU experiment. The only inputs to the baker are a verified quad and its indices."""
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import subprocess
import time

from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade
from hitchcock.protocol import artifact
from hitchcock.sdk_identity import SDK, digest
from scene import create, MAT, MESH
from usd import history, check, ROOT

WORK = ROOT / ".lab/compute04"
BIN = WORK / "install/bin/geometry"
FILE = "baked.usdc"
ENV = {"PATH":"/usr/bin:/bin","LD_LIBRARY_PATH":str(SDK/"lib")}


def project_hashes(task: str) -> dict:
    from hitchcock.protocol import identifier
    check(identifier(task), "workspace")
    project = ROOT/".lab/dcc"/task
    check(project.resolve()==project and project.is_dir(), "project path")
    files = list(project.iterdir())
    check(all(f.is_file() and not f.is_symlink() and f.stat().st_nlink == 1 for f in files), "member")
    return {f.name: digest(f) for f in files}


def local(job: Path, name: str) -> Path:
    check(job.parent == WORK and job.name.startswith("job.") and job.resolve()==job and job.is_dir(), "job")
    path = job / name
    check(name in (FILE, "control.usda","quad.txt","mesh.txt","manifest.json","input.json")
          and not path.is_symlink() and (not path.exists() or (path.is_file() and path.stat().st_nlink==1)), "file")
    return path


def data(job: Path):
    with local(job, "mesh.txt").open() as src:
        points = [Gf.Vec3f(*map(float,next(src).split())) for _ in range(4225)]
        indices = list(map(int,next(src).split()))
        normals = [Gf.Vec3f(*map(float,row.split())) for row in src]
    check(len(indices)==16384 and len(normals)==8192 and normals[::2]==normals[1::2], "layout")
    return points, indices, normals[::2]


def ref_for(job: Path,name: str):
    ref = artifact(job,job.name,name)
    if name == FILE:
        ref["media_type"]="application/octet-stream"
    return ref


def compute(job: Path, task: str):
    check(task==job.name and not any(local(job,n).exists() for n in
          ("quad.txt","mesh.txt","control.usda",FILE,"manifest.json","input.json")), "fresh job")
    original = project_hashes(task)
    info, quad = history(task,1)
    check(info["transform"][3][:3] == [.25,0,0], "experiment translation")
    check(all(math.isfinite(v) for p in quad for v in p), "finite")
    with local(job, "quad.txt").open("x") as dst:
        for point in quad:
            print(*point,file=dst)
        print(*info["indices"],file=dst)
    start = time.perf_counter()
    with local(job, "quad.txt").open() as src, local(job, "mesh.txt").open("x") as dst:
        subprocess.run([BIN,"bake"],stdin=src,stdout=dst,env=ENV,check=True,timeout=15,cwd=job)
    wall = time.perf_counter()-start
    points, indices, normals = data(job)
    create(local(job,"control.usda"), "blue", [Gf.Vec3f(p) for p in quad],info["indices"],[(0,0,1)],.25)
    create(local(job,FILE),"blue",points,indices,normals,.25)
    check(project_hashes(task)==original,"input changed")
    binary = digest(BIN)
    library = digest(SDK/"lib/libosdCPU.so")
    deps = {"geometry":binary, "libosdCPU":library, "source":digest(Path(__file__).with_name("geometry.cpp")),
            "compile":digest(WORK/"build/compile_commands.json")}
    identity = hashlib.sha256(json.dumps(deps,sort_keys=True).encode()).hexdigest()
    record = dict(input=info, project_hashes=original, task=job.name, compute_id=identity,
                  components=deps, algorithm="OpenSubdiv 3.6.1 Catmark + libigl 2.5.0 per_face_normals",
                  parameters=dict(level=6,boundary="EDGE_ONLY",split="012,023",seed=None),
                  format="UsdGeomMesh USDC, world space, linear quads, uniform normals, vertex st",
                  process_wall_s=wall, peak_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                  pid=os.getpid(), artifacts=[ref_for(job,n) for n in (FILE,"control.usda","mesh.txt")],
                  published=False)
    with local(job,"input.json").open("x") as f:
        json.dump(record,f,indent=2)
    print(json.dumps(record))


def verify(job: Path):
    record = json.loads(local(job,"input.json").read_text())
    check(record["pid"]!=os.getpid() and record["task"]==job.name, "process")
    task = record["input"]["project"]
    check(history(task,1)[0]==record["input"],"changed input")
    check(project_hashes(task)==record["project_hashes"],"input hashes")
    check([a["path"] for a in record["artifacts"]]==[FILE,"control.usda","mesh.txt"],"inventory")
    for ref in record["artifacts"]:
        path = local(job,ref["path"])
        check(ref==ref_for(job,path.name), "digest")
    path = local(job,FILE)
    check(path.stat().st_size>65536 and path.read_bytes()[:8]==b"PXR-USDC","crate")
    s = Usd.Stage.Open(str(path))
    check(not s.GetCompositionErrors() and [l.realPath for l in s.GetUsedLayers() if not l.anonymous]==[str(path)],
          "unexpected dependency")
    check(s.GetDefaultPrim().GetPath()=="/World" and UsdGeom.GetStageMetersPerUnit(s)==1 and
          UsdGeom.GetStageUpAxis(s)=="Y" and s.GetFramesPerSecond()==s.GetTimeCodesPerSecond()==24,"metadata")
    mesh = UsdGeom.Mesh.Get(s,MESH)
    p = mesh.GetPointsAttr().Get()
    counts, ids = mesh.GetFaceVertexCountsAttr().Get(),mesh.GetFaceVertexIndicesAttr().Get()
    check(mesh.GetPointsAttr().GetTypeName()==Sdf.ValueTypeNames.Point3fArray and
          mesh.GetSubdivisionSchemeAttr().Get()=="none","mesh type")
    check(len(p)==4225 and len(counts)==4096 and set(counts)=={4} and
          UsdGeom.Mesh.ValidateTopology(ids,counts,len(p))[0],"topology")
    raw,faces,normals=data(job)
    check(list(p)==raw and list(ids)==faces and list(mesh.GetNormalsAttr().Get())==normals,"round trip")
    check(mesh.GetNormalsInterpolation()=="uniform" and all(n==Gf.Vec3f(0,0,1) for n in normals),"normals")
    uv = UsdGeom.PrimvarsAPI(mesh).GetPrimvar("st")
    check(uv.GetInterpolation()=="vertex" and len(uv.Get())==len(p) and
          uv.GetTypeName()==Sdf.ValueTypeNames.TexCoord2fArray,"st")
    for point,st in zip(p,uv.Get()):
        check(all(math.isfinite(v) for v in point) and point[2]==0 and
              abs(st[0]-(point[0]+.75)/2)<1e-6 and abs(st[1]-point[1]-.5)<1e-6,"values")
    ext = mesh.GetExtentAttr().Get()
    # Midpoints start moving one pass after corners, by 1/16, 1/64, ...
    radius=1-sum(.25**i for i in range(2,7))
    check(UsdGeom.PointBased.ComputeExtent(p)==ext and
          list(map(list,ext))==[[.25-radius,-radius/2,0],[.25+radius,radius/2,0]],"extent")
    # Boundary subdivision: corner coefficient decreases by 1/4 on each pass.
    delta=sum(.25**i for i in range(1,7))
    error=(p[0]-Gf.Vec3f(-.75+delta,-.5+.5*delta,0)).GetLength()
    check(error<1e-6,"corner")
    area = 0.
    for i in range(0,len(ids),4):
        a,b,c,d=[p[ids[i+j]] for j in range(4)]
        for u,v in [(b-a,c-a),(c-a,d-a)]:
            twice = u[0]*v[1]-u[1]*v[0]
            check(twice>0,"winding")
            area += .5*twice
    check(1<area<2 and UsdShade.MaterialBindingAPI(mesh).ComputeBoundMaterial()[0].GetPath()==MAT,"shape")
    record["verification"]=dict(pid=os.getpid(),points=len(p),faces=len(counts),corner=list(p[0]),
                                corner_error=error,area=area,extent=list(map(list,ext)),status="PASS")
    print(json.dumps(record["verification"]))
    with local(job,"manifest.json").open("x") as dst:
        json.dump(record,dst,indent=2)
