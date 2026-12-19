import argparse
import json
from pathlib import Path
from pxr import Gf, Usd, UsdGeom


def dimension(params, name, default, low, high):
    value = float(params.get(name, default))
    if not low <= value <= high:
        raise ValueError(f"{name} must be in [{low}, {high}]")
    return value


def box(stage, name, position, dimensions):
    cube = UsdGeom.Cube.Define(stage, "/World/Props/Desk/" + name)
    cube.CreateSizeAttr(1.0)
    cube.AddTranslateOp().Set(Gf.Vec3d(*position))
    cube.AddScaleOp().Set(Gf.Vec3f(*dimensions))
    cube.CreateDisplayColorAttr([Gf.Vec3f(0.85, 0.85, 0.85)])


def build(params, output):
    width = dimension(params, "width", 1.20, 1.00, 1.50)
    depth = dimension(params, "depth", 0.60, 0.50, 0.80)
    height = dimension(params, "height", 0.75, 0.70, 0.85)
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    stage.SetFramesPerSecond(24)
    stage.SetTimeCodesPerSecond(24)
    world = UsdGeom.Xform.Define(stage, "/World")
    stage.SetDefaultPrim(world.GetPrim())
    UsdGeom.Scope.Define(stage, "/World/Props")
    UsdGeom.Xform.Define(stage, "/World/Props/Desk")
    thickness = 0.04
    length = height - thickness
    box(stage, "Top", (0, length + thickness / 2, 0), (width, thickness, depth))
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for index, (sx, sz) in enumerate(corners, 1):
        center = (sx * (width / 2 - 0.07), length / 2, sz * (depth / 2 - 0.07))
        box(stage, f"Leg{index}", center, (0.06, length, 0.06))
    if not stage.GetRootLayer().Export(str(output.resolve())):
        raise RuntimeError("Export failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0, help="Reserved for compatibility. Geometry is deterministic.")
    args = parser.parse_args()
    build(json.loads(args.params.read_text(encoding="utf-8")), args.output)
