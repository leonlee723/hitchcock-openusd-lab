"""Trusted local experiment only. No changes to Gateway or Worker dispatch."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from hitchcock.sdk_identity import SDK, LOCK, BUILD_ID, digest, probe
from hitchcock.protocol import identifier
sys.path.insert(0, str(SDK / LOCK["python_path"]))
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, Vt

TILE = "/World/Props/Tile"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def history(task: str, revision: int):
    check(identifier(task), "workspace")
    request = dict(workspace=task, version="2", capability_id="author.history",
                   request_id="compute04", parameters=dict(revision=revision))
    reply = json.loads(subprocess.check_output([ROOT/"hitchcock", "dcc"],
                       input=json.dumps(request).encode(), env={"PATH":"/usr/bin:/bin","HOME":os.environ["HOME"]}))
    info = reply["output"]
    check(reply["ok"] and info["build_id"] == BUILD_ID and info["revision"] == revision, "identity")
    project = ROOT / ".lab/dcc" / task
    closure = {a["path"]: a["sha256"] for a in reply["artifacts"]}
    check(set(closure) == {info["root"], "base.usda"}, "closure")
    for name, sha in closure.items():
        path = project / name
        check(identifier(name) and not path.is_symlink() and path.is_file() and digest(path) == sha, "artifact")
    stage = Usd.Stage.Open(str(project / info["root"]))
    check(not stage.GetCompositionErrors() and {Path(l.realPath) for l in stage.GetUsedLayers()
          if not l.anonymous} == {project/n for n in closure}, "dependencies")
    for layer in stage.GetLayerStack():
        layer.SetPermissionToEdit(False)
        layer.SetPermissionToSave(False)
    mesh = UsdGeom.Mesh.Get(stage, TILE)
    pts = mesh.GetPointsAttr().Get()
    counts, indices = mesh.GetFaceVertexCountsAttr().Get(), mesh.GetFaceVertexIndicesAttr().Get()
    check(UsdGeom.Mesh.ValidateTopology(indices, counts, len(pts))[0] and list(counts) == [4]
          and list(indices) == list(range(4)) and mesh.GetSubdivisionSchemeAttr().Get() == "none", "quad")
    transform = mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default())
    weight = UsdGeom.PrimvarsAPI(mesh).GetPrimvar("weight")
    extent = mesh.GetExtentAttr().Get()
    check(UsdGeom.PointBased.ComputeExtent(pts) == extent and weight.Get() == .25, "metadata")
    check(UsdGeom.GetStageUpAxis(stage) == "Y" and UsdGeom.GetStageMetersPerUnit(stage) == 1, "units")
    data = dict(project=task, revision=revision, sdk=BUILD_ID, root=info["root"], closure=closure,
                prim=TILE, vertices=len(pts), counts=list(counts), indices=list(indices),
                normals_authored=mesh.GetNormalsAttr().HasAuthoredValueOpinion(),
                weight=weight.Get(), interpolation=weight.GetInterpolation(), extent=list(map(list, extent)),
                scheme="none", transform=list(map(list, transform)), units="m", up="Y")
    return data, [transform.Transform(Gf.Vec3d(p)) for p in pts]


if __name__ == "__main__":
    probe()
    if sys.argv[1] in ("compute", "verify", "negative"):
        sys.path.insert(0,str(Path(__file__).parent))
        from pilot import compute, verify
        if sys.argv[1]=="negative":
            from negative import negative
            negative(Path(sys.argv[2]))
        elif sys.argv[1]=="compute":
            compute(Path(sys.argv[2]),sys.argv[3])
        else:
            verify(Path(sys.argv[2]))
    else:
        print(json.dumps(history(sys.argv[1], int(sys.argv[2]))[0]))
