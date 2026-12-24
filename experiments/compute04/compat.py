"""Compare read-only copies using two disjoint pxr processes, without project indexes."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import sysconfig
import tempfile

sys.path.insert(0,str(Path(__file__).parent))
from identity import ROOT, W, SDK, configuration, identity, digest
from native import BASE, H, inspect as check_maps


def describe(folder: Path, rev: str, mode: str) -> dict:
    sdk = BASE if mode=="old" else SDK
    spec = configuration()
    assert sysconfig.get_config_var("SOABI")==spec["soabi"]
    sys.path.insert(0,str(sdk/spec["python_path"]))
    from pxr import Usd, UsdGeom, Sdf
    assert Path(Usd.__file__).is_relative_to(sdk) and list(Usd.GetVersion())==spec["api"]
    result = {}
    for name,prim in [(rev,"/World/Props/Tile"),("baked.usdc","/World/Props/Patch")]:
        path = folder/name
        stage = Usd.Stage.Open(str(path))
        assert not stage.GetCompositionErrors()
        layers = {}
        for layer in stage.GetUsedLayers():
            layer.SetPermissionToEdit(False)
            layer.SetPermissionToSave(False)
            if layer.anonymous:
                continue
            original = Path(layer.realPath)
            assert original.parent==folder and original.name in (name,"base.usda")
            exported = folder/(mode+"-"+original.name)
            assert not exported.exists() and layer.Export(str(exported))
            reopened = Sdf.Layer.FindOrOpen(str(exported))
            assert reopened.ExportToString()==layer.ExportToString()
            layers[original.name]=dict(original=digest(original),export=digest(exported),text_equal=True)
        mesh = UsdGeom.Mesh.Get(stage,prim)
        points = mesh.GetPointsAttr().Get()
        xform = mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default())
        assert len(points)==(4 if name==rev else 4225)
        assert xform[3][0]==(.25 if name==rev else 0)
        assert UsdGeom.Mesh.ValidateTopology(mesh.GetFaceVertexIndicesAttr().Get(),
                                            mesh.GetFaceVertexCountsAttr().Get(),len(points))[0]
        result[name]=dict(layers=layers, prim=prim,points=len(points),
                          extent=list(map(list,mesh.GetExtentAttr().Get())),transform=list(map(list,xform)))
    (folder/(mode+".maps")).write_text(Path("/proc/self/maps").read_text())
    return result


def compare(task: str):
    assert re.fullmatch(r"job\.[a-zA-Z0-9]{8}",task)
    job = W/task
    project = ROOT/".lab/dcc"/task
    assert job.resolve()==job and project.resolve()==project
    meta = json.loads((job/"manifest.json").read_text())
    source = meta["input"]
    base_id = json.loads((BASE/"usd-sdk-manifest.json").read_text())["build_id"]
    assert source["sdk"]==base_id and source["project"]==task and source["revision"]==1
    rev = source["root"]
    assert re.fullmatch("rev-[a-f0-9]{32}[.]usda",rev) and set(source["closure"])=={rev,"base.usda"}
    folder = Path(tempfile.mkdtemp(dir=W,prefix="compat."))
    print(folder,base_id,identity(configuration()),flush=True)
    crate="baked.usdc"
    hashes = source["closure"] | {crate:next(a["sha256"] for a in meta["artifacts"] if a["path"]==crate)}
    for name,sha in hashes.items():
        original = (job if name==crate else project)/name
        assert original.resolve()==original and digest(original)==sha
        dest = folder/name
        dest.write_bytes(original.read_bytes())
        dest.chmod(0o444)
        assert digest(dest)==sha
    reports = []
    for mode,sdk in [("old",BASE),("feature",SDK)]:
        env = dict(HOME=str(folder),PATH="/usr/bin:/bin",LANG="C.UTF-8",PXR_WORK_THREAD_LIMIT="4",
                   LD_LIBRARY_PATH=f"{sdk}/lib:{H}/py/cpython-3.12.16-linux-x86_64-gnu/lib")
        raw = subprocess.check_output([H/"usd-worker/bin/python","-IBS",Path(__file__).resolve(),
                                       "child",folder,rev,mode],env=env,cwd=folder)
        report = json.loads(raw)
        print(mode,json.dumps(report),flush=True)
        reports.append(report)
        libs = check_maps(folder/(mode+".maps"),mode)
        assert all(str(sdk.relative_to(ROOT))+"/" in p for p in libs if "/pxr/" in p or "libusd_" in p)
        assert all(digest(folder/n)==h for n,h in hashes.items())
    assert reports[0]==reports[1], "serialization differences between SDKs"
    for item in reports:
        for data in item.values():
            data.pop("layers")
    assert reports[0]==reports[1]
    print("PASS structure, original copies unchanged")


if __name__=="__main__":
    if len(sys.argv)==2:
        compare(sys.argv[1])
    else:
        assert sys.argv[1]=="child"
        print(json.dumps(describe(Path(sys.argv[2]),sys.argv[3],sys.argv[4])))
