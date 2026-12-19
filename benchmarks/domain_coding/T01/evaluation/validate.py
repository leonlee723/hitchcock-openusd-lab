"""Offline scoring of one snapshot. Invoke as a module from repository root."""
import argparse
from hashlib import sha256
from itertools import product
import json
from math import isfinite, isclose, hypot
from pathlib import Path
import shutil
import subprocess
import sys

from pxr import Usd, UsdGeom, Gf
from .geometry import Solid, inspect_faces, layout, require

ROOT = Path(__file__).resolve().parent
DESK = "/World/Props/Desk"
PARTS = ("Top", "Leg1", "Leg2", "Leg3", "Leg4")
CASES = (("default", {}), ("repeat", {}), ("wide", {"width": 1.40}),
         ("deep", {"depth": 0.72}), ("high", {"height": 0.82}),
         ("combined", {"width": 1.00, "depth": 0.50, "height": 0.70}))


def solid(prim: Usd.Prim) -> Solid:
    shape = UsdGeom.Gprim(prim)
    require(bool(shape) and shape.ComputeVisibility() != "invisible"
            and shape.ComputePurpose() in ("default", "proxy"), "E03 visibility")
    matrix = shape.ComputeLocalToWorldTransform(Usd.TimeCode.Default())
    orientation = -1 if shape.GetOrientationAttr().Get() == "leftHanded" else 1
    if matrix.GetDeterminant3() < 0:
        orientation *= -1
    if prim.IsA(UsdGeom.Cube):
        size = UsdGeom.Cube(prim).GetSizeAttr().Get()
        require(isfinite(size) and size > 0, "E04 cube size")
        points = list(product((-size/2, size/2), repeat=3))
        faces = [[0,1,3,2], [4,6,7,5], [0,4,5,1], [2,3,7,6], [0,2,6,4], [1,5,7,3]]
    else:
        require(prim.IsA(UsdGeom.Mesh), "E03 unsupported primitive")
        mesh = UsdGeom.Mesh(prim)
        require(mesh.GetSubdivisionSchemeAttr().Get() == "none"
                and not mesh.GetHoleIndicesAttr().Get(), "E04 subdivision/holes")
        points = mesh.GetPointsAttr().Get()
        indices = mesh.GetFaceVertexIndicesAttr().Get()
        counts = mesh.GetFaceVertexCountsAttr().Get()
        ok, why = mesh.ValidateTopology(indices, counts, len(points))
        require(ok, f"E04 {why}")
        normals = mesh.GetNormalsAttr().Get()
        if normals:
            length = {"constant": 1, "uniform": len(counts), "vertex": len(points),
                      "varying": len(points), "faceVarying": len(indices)}
            require(len(normals) == length.get(mesh.GetNormalsInterpolation()) and
                    all(isfinite(hypot(*n)) and hypot(*n) > 0 for n in normals), "E04 normals")
        faces = []
        cursor = 0
        for n in counts:
            faces.append(list(indices[cursor:cursor+n]))
            cursor += n
    world = [tuple(matrix.Transform(Gf.Vec3d(*p))) for p in points]
    return inspect_faces(world, faces, orientation)


def value(x: object) -> object:
    if isinstance(x, (float, int, str, bool)) or x is None:
        return x
    try:
        return [value(item) for item in x]
    except TypeError:
        return str(x)


def same(a: object, b: object) -> bool:
    if type(a) != type(b):
        return False
    if isinstance(a, float):
        return isclose(a, b, rel_tol=0, abs_tol=1e-6)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    return a == b


def validate(path: Path, params: dict[str,float]) -> dict:
    stage = Usd.Stage.Open(str(path))
    require(not stage.GetCompositionErrors() and not stage.GetRootLayer().GetExternalReferences(),
            "E03 composition")
    require(all(stage.HasAuthoredMetadata(k) for k in (
        "upAxis", "metersPerUnit", "framesPerSecond", "timeCodesPerSecond")), "E03 metadata")
    require(str(stage.GetDefaultPrim().GetPath()) == "/World" and
            UsdGeom.GetStageUpAxis(stage) == "Y" and UsdGeom.GetStageMetersPerUnit(stage) == 1
            and stage.GetFramesPerSecond() == stage.GetTimeCodesPerSecond() == 24, "E03 stage")
    required = {f"{DESK}/{n}" for n in PARTS}
    snapshot = {}
    for prim in stage.Traverse():
        key = str(prim.GetPath())
        if key not in required:
            require(key in {"/World", "/World/Props", DESK} and
                    prim.GetTypeName() in ("Xform", "Scope", ""), f"E12 unexpected {key}")
        attrs = {}
        for attr in prim.GetAuthoredAttributes():
            require(not attr.GetTimeSamples(), "E07 unexpected animation")
            attrs[attr.GetName()] = [str(attr.GetTypeName()), value(attr.Get())]
        snapshot[key] = [prim.GetTypeName(), attrs,
                         {r.GetName(): value(r.GetTargets()) for r in prim.GetAuthoredRelationships()}]
    require(required <= snapshot.keys(), "E03 missing components")
    parts = {n: solid(stage.GetPrimAtPath(f"{DESK}/{n}")) for n in PARTS}
    layout(parts, **params)
    return snapshot


def digest(file: Path) -> str:
    return sha256(file.read_bytes()).hexdigest()


def command(argv: list[str], cwd: Path, name: str) -> None:
    with (cwd / (name + ".log")).open("w") as log:
        print(json.dumps(argv), file=log, flush=True)
        result = subprocess.run(argv, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, timeout=90)
    text = (cwd / (name + ".log")).read_text(errors="replace")
    require(result.returncode == 0 and "Runtime Error:" not in text and "Traceback " not in text,
            f"{name} failed, see {cwd}")


def evaluate(source: Path, out: Path) -> None:
    """Run only reviewed, sealed local generator copies, never untrusted downloads."""
    out.mkdir(parents=True, exist_ok=False)
    defaults = json.loads((ROOT.parent / "input/parameters.json").read_text())
    report = {}
    original = None
    for name, overrides in CASES:
        case = out / name
        case.mkdir()
        script = case / "generator.py"
        shutil.copyfile(source, script)
        params = defaults | overrides
        inputs = case / "parameters.json"
        inputs.write_text(json.dumps(params))
        asset = case / "asset.usda"
        protected = {f: digest(f) for f in (script, inputs)}
        work = case / "cwd"
        work.mkdir()
        report[name] = {"structural": "NOT_RUN", "render": "NOT_RUN", "visual": "NOT_RUN"}
        try:
            command([sys.executable, str(script), "--params", str(inputs),
                     "--output", str(asset), "--seed", "0"], work, "generate")
            require(all(digest(f) == h for f,h in protected.items()), "E12 file modified")
            require(asset.is_file() and not asset.is_symlink(), "E03 missing output")
            require(set(case.iterdir()) == {script, inputs, asset, work}
                    and set(work.iterdir()) == {work/"generate.log"}, "E12 non-target file")
            command(["usdchecker", str(asset)], case, "check")
            snapshot = validate(asset, params)
            if name == "default":
                original = snapshot
            elif name == "repeat":
                require(original is not None and same(original, snapshot), "E12 non-repeatable")
            report[name].update(structural="PASS", sha256=digest(asset))
            if name in ("default", "combined"):
                for view in ("front", "side", "perspective"):
                    image = case / f"{view}.png"
                    command(["usdrecord", "--renderer", "Storm", "--abortOnError",
                             "--sessionLayer", str(ROOT/"cameras.usda"), "--camera", "/Review/"+view,
                             "--imageWidth", "640", "--colorCorrectionMode", "sRGB",
                             str(asset), str(image)], case, view)
                    require(image.stat().st_size > 0, "E09 no output")
                    dimensions = subprocess.check_output([
                        "ffprobe", "-v", "error", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(image)], text=True).strip()
                    require(dimensions == "640,480", "E09 image dimensions")
                report[name]["render"] = "PASS"
        except (FileNotFoundError, PermissionError) as exc:
            key = "render" if report[name]["structural"] == "PASS" else "structural"
            report[name].update({key:"BLOCKED", "diagnostic":str(exc)})
        except Exception as exc:
            key = "render" if report[name]["structural"] == "PASS" else "structural"
            report[name].update({key:"FAIL", "diagnostic":str(exc)})
        (out/"validation.json").write_text(json.dumps(report, indent=2))
    require(all(row["structural"] == "PASS" and row["render"] in ("PASS", "NOT_RUN")
                for row in report.values()), "see validation.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("generator", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    evaluate(args.generator.resolve(), args.output.resolve())
