"""Single-use pxr worker. Only generated smoke layers are accepted."""
import fcntl
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory, NamedTemporaryFile

from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hitchcock.protocol import Failure, artifact, encode, require
from hitchcock.gateway import check_translation, validate
from hitchcock.sdk_identity import BUILD_ID

MARKER = "/World/Props/Marker"
ANCHOR = [1.5, 0., 0.]

PRIM = "/World/Props/Tile"
POINTS = [(-1, -.5, 0), (1, -.5, 0), (1, .5, 0), (-1, .5, 0)]
ZERO = [0., 0., 0.]


def stage_root() -> Usd.Stage:
    stage = Usd.Stage.CreateInMemory()
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, "/World").GetPrim())
    UsdGeom.SetStageUpAxis(stage, "Z")
    UsdGeom.SetStageMetersPerUnit(stage, 1)
    stage.SetFramesPerSecond(24)
    stage.SetTimeCodesPerSecond(24)
    return stage


def fixture(unified: bool = False) -> str:
    stage = stage_root()
    UsdGeom.Xform.Define(stage, "/World/Props")
    mesh = UsdGeom.Mesh.Define(stage, PRIM)
    mesh.CreatePointsAttr(POINTS)
    mesh.CreateFaceVertexCountsAttr([4])
    mesh.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
    mesh.CreateSubdivisionSchemeAttr("none")
    mesh.CreateExtentAttr([POINTS[0], POINTS[2]])
    mesh.AddTranslateOp().Set(Gf.Vec3d(0))
    UsdGeom.PrimvarsAPI(mesh).CreatePrimvar("weight", Sdf.ValueTypeNames.Float,
                                           "constant").Set(.25)
    color = Gf.Vec3f(.05, .45, .75)
    mesh.CreateDisplayColorAttr([color])
    material = UsdShade.Material.Define(stage, "/World/Looks/Blue")
    shader = UsdShade.Shader.Define(stage, "/World/Looks/Blue/Surface")
    shader.CreateIdAttr("UsdPreviewSurface")
    shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(color)
    material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
    UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(material)
    if unified:
        cube = UsdGeom.Cube.Define(stage, MARKER)
        cube.CreateSizeAttr(.45)
        cube.AddTranslateOp().Set(Gf.Vec3d(*ANCHOR))
        cube.CreateDisplayColorAttr([Gf.Vec3f(.9, .25, .05)])
        # Distinguish material evaluation from displayColor.
        mesh.CreateDisplayColorAttr().Set([Gf.Vec3f(.9, .05, .05)])
        shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
    camera = UsdGeom.Camera.Define(stage, "/World/Cameras/Top")
    camera.AddTranslateOp().Set((0, 0, 9))
    UsdLux.DistantLight.Define(stage, "/World/Lights/Key").CreateIntensityAttr(2)
    return stage.GetRootLayer().ExportToString()


def override(xyz: list, marker: list | None = None) -> str:
    stage = stage_root()
    if marker is None:
        stage.GetRootLayer().customLayerData = {"translation": json.dumps(xyz)}
    else:
        stage.OverridePrim(MARKER).CreateAttribute("xformOp:translate",
            Sdf.ValueTypeNames.Double3, custom=False).Set(Gf.Vec3d(*marker))
    stage.OverridePrim(PRIM).CreateAttribute("xformOp:translate",
        Sdf.ValueTypeNames.Double3, custom=False).Set(Gf.Vec3d(*xyz))
    layer = Sdf.Layer.CreateAnonymous(".usda")
    layer.TransferContent(stage.GetRootLayer())
    layer.subLayerPaths = ["fixture.usda"]
    return layer.ExportToString()


def inspect(path: Path, xyz: list, marker: list | None = None) -> dict:
    stage = Usd.Stage.Open(str(path))
    layer = stage.GetRootLayer()
    mesh = UsdGeom.Mesh.Get(stage, PRIM)
    require(mesh and not stage.GetCompositionErrors() and
            str(stage.GetDefaultPrim().GetPath()) == "/World" and
            UsdGeom.GetStageUpAxis(stage) == "Z" and UsdGeom.GetStageMetersPerUnit(stage) == 1
            and stage.GetFramesPerSecond() == stage.GetTimeCodesPerSecond() == 24
            and list(layer.subLayerPaths) == ["fixture.usda"]
            and {Path(x.realPath) for x in stage.GetUsedLayers() if not x.anonymous}
            == {path, path.parent / "fixture.usda"}, "BAD_STAGE")
    pv = UsdGeom.PrimvarsAPI(mesh).GetPrimvar("weight")
    op = mesh.GetPrim().GetAttribute("xformOp:translate")
    position = list(mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default()).ExtractTranslation())
    require([tuple(p) for p in mesh.GetPointsAttr().Get()] == POINTS
            and list(mesh.GetFaceVertexCountsAttr().Get()) == [4]
            and list(mesh.GetFaceVertexIndicesAttr().Get()) == [0, 1, 2, 3]
            and list(map(tuple, mesh.GetExtentAttr().Get())) == [POINTS[0], POINTS[2]]
            and pv.GetInterpolation() == "constant" and pv.Get() == .25
            and position == xyz and [p.layer for p in op.GetPropertyStack()] ==
            [layer, Sdf.Layer.Find(str(path.parent / "fixture.usda"))]
            and UsdShade.MaterialBindingAPI(mesh).ComputeBoundMaterial()[0].GetPath()
            == Sdf.Path("/World/Looks/Blue"), "BAD_GEOMETRY")
    if marker is not None:
        cube = UsdGeom.Cube.Get(stage, MARKER)
        require(cube and cube.GetSizeAttr().Get() == .45 and list(cube.ComputeLocalToWorldTransform(
            Usd.TimeCode.Default()).ExtractTranslation()) == marker, "BAD_MARKER")
    return dict(prim=PRIM, marker=marker, translation=position, size_m=[2, 1, 0], weight=pv.Get(),
                prim_count=len(list(stage.Traverse())), axis="Z", layer="work.usda")


def execute(request: dict) -> dict:
    validate(request)
    action = request["capability_id"]
    info = dict(build_id=BUILD_ID, pid=os.getpid(), usd=Usd.GetVersion(), python=sys.version.split()[0],
                pxr=Usd.__file__, sdk="0.1.0")
    if action == "runtime.check":
        return dict(output=info, artifacts=[])
    root = Path.cwd()
    task = request["workspace"]
    directory = root / task
    base = directory / "fixture.usda"
    work = directory / "work.usda"
    manifest = directory / "manifest.json"
    lock = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if action == "scene.create_fixture":
            require(not directory.exists() and not directory.is_symlink(), "ALREADY_EXISTS")
            with TemporaryDirectory(dir=root) as name:
                temp = Path(name)
                unified = request["parameters"].get("profile") == "unified"
                marker = ANCHOR if unified else None
                (temp / base.name).write_text(fixture(unified))
                if unified:
                    (temp / base.name).chmod(0o444)
                (temp / work.name).write_text(override(ZERO, marker))
                data = inspect(temp / work.name, ZERO, marker)
                (temp / manifest.name).write_text(json.dumps(dict(
                    sdk=info["sdk"], usd=info["usd"], seed=None, fixture=artifact(temp, task, base.name),
                    initial=data), indent=2) + "\n")
                temp.rename(directory)
        else:
            require(directory.is_dir() and not directory.is_symlink()
                    and all(p.is_file() and not p.is_symlink() and p.stat().st_size < 16384
                            for p in (base, work, manifest)), "BAD_PATH")
            unified = base.read_bytes() == fixture(True).encode()
            require(unified or base.read_bytes() == fixture().encode(), "BASE_CHANGED")
            # Parse metadata without composing untrusted sublayers.
            layer = Sdf.Layer.CreateAnonymous(".usda")
            require(layer.ImportFromString(work.read_text()), "BAD_LAYER")
            marker = None
            if unified:
                # Read local values only. Compare the complete layer before composing.
                def local(prim):
                    attr = layer.GetAttributeAtPath(prim + ".xformOp:translate")
                    require(attr and type(attr.default) is Gf.Vec3d, "FOREIGN_EDIT")
                    value = list(attr.default)
                    check_translation(value)
                    return value
                xyz, marker = local(PRIM), local(MARKER)
            else:
                xyz = json.loads(layer.customLayerData["translation"])
            check_translation(xyz)
            require(work.read_bytes() == override(xyz, marker).encode(), "FOREIGN_EDIT")
            data = inspect(work, xyz, marker)
            if action == "scene.apply_operations":
                require(artifact(directory, task, work.name)["sha256"] ==
                        request["expected_revision"], "REVISION_CONFLICT")
                if request["parameters"]["prim"] == MARKER:
                    require(unified, "BAD_PRIM")
                    marker = request["parameters"]["translation"]
                else:
                    xyz = request["parameters"]["translation"]
                with NamedTemporaryFile(dir=directory, suffix=".usda", mode="w",
                                        delete=False) as candidate:
                    candidate.write(override(xyz, marker))
                    candidate.close()
                    path = Path(candidate.name)
                    try:
                        data = inspect(path, xyz, marker)
                        path.replace(work)
                    finally:
                        path.unlink(missing_ok=True)
        refs = [artifact(directory, task, p.name) for p in (work, base, manifest)]
        return dict(output=dict(**info, **data, revision=refs[0]["sha256"]), artifacts=refs)
    finally:
        os.close(lock)


if __name__ == "__main__":
    msg = json.loads(sys.stdin.buffer.readline(65536))
    try:
        response = dict(result=execute(msg["params"]))
    except Failure as exc:
        response = dict(error=dict(code=-32000, message=str(exc), data=exc.data()))
    sys.stdout.buffer.write(encode(dict(id=msg["id"], **response)))
