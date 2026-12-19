import argparse
import json
from pathlib import Path

from pxr import Gf, Usd, UsdGeom


def box(stage, name, center, dimensions):
    cube = UsdGeom.Cube.Define(stage, "/World/Props/Desk/" + name)
    cube.CreateSizeAttr(1.0)
    cube.AddTranslateOp().Set(Gf.Vec3d(*center))
    cube.AddScaleOp().Set(Gf.Vec3f(*dimensions))
    cube.CreateDisplayColorAttr([Gf.Vec3f(0.9, 0.9, 0.9)])


def build(params, output):
    width = float(params.get("width", 1.20))
    depth = float(params.get("depth", 0.60))
    height = float(params.get("height", 0.75))
    if not (1 <= width <= 1.5 and 0.5 <= depth <= 0.8 and 0.7 <= height <= 0.85):
        raise ValueError("Desk dimensions outside supported range")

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
    leg_height = height - thickness
    side = 0.06
    inset = 0.07
    box(stage, "Top", (0, height - thickness / 2, 0), (width, thickness, depth))
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)), 1):
        center = (sx * (width / 2 - inset), leg_height / 2, sz * (depth / 2 - inset))
        box(stage, f"Leg{i}", center, (side, leg_height, side))

    output.parent.mkdir(parents=True, exist_ok=True)
    if not stage.GetRootLayer().Export(str(output)):
        raise OSError(f"Could not export {output}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0, help="Reserved for deterministic builds")
    args = parser.parse_args()
    if args.params.resolve() == args.output.resolve():
        parser.error("Input and output must be distinct")
    build(json.loads(args.params.read_text(encoding="utf-8")), args.output.resolve())


if __name__ == "__main__":
    main()
