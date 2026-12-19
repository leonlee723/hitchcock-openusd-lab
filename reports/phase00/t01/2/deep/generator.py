"""Build a deterministic white desk in metres."""
import argparse
import json
from pathlib import Path

from pxr import Gf, Usd, UsdGeom


def box(stage, name, center, dimensions):
    cube = UsdGeom.Cube.Define(stage, "/World/Props/Desk/" + name)
    cube.CreateSizeAttr(1.0)
    cube.AddTranslateOp().Set(Gf.Vec3d(*center))
    cube.AddScaleOp().Set(Gf.Vec3f(*dimensions))
    cube.CreateDisplayColorAttr([Gf.Vec3f(1.0, 1.0, 1.0)])


def build(params, output):
    width = float(params.get("width", 1.20))
    depth = float(params.get("depth", 0.60))
    height = float(params.get("height", 0.75))
    if not (1.00 <= width <= 1.50 and 0.50 <= depth <= 0.80
            and 0.70 <= height <= 0.85):
        raise ValueError("Desk dimensions outside supported range")

    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    stage.SetFramesPerSecond(24.0)
    stage.SetTimeCodesPerSecond(24.0)
    world = UsdGeom.Xform.Define(stage, "/World")
    stage.SetDefaultPrim(world.GetPrim())
    UsdGeom.Scope.Define(stage, "/World/Props")
    UsdGeom.Xform.Define(stage, "/World/Props/Desk")

    thickness = 0.04
    side = 0.06
    leg_height = height - thickness
    box(stage, "Top", (0, height - thickness / 2, 0), (width, thickness, depth))
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for index, (sx, sz) in enumerate(corners, 1):
        center = (sx * width * 0.4, leg_height / 2, sz * depth * 0.4)
        box(stage, f"Leg{index}", center, (side, leg_height, side))

    output.parent.mkdir(parents=True, exist_ok=True)
    if not stage.GetRootLayer().Export(str(output)):
        raise RuntimeError("Could not export desk")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0, help="Reserved for reproducibility. No random variation.")
    args = parser.parse_args()
    source = args.params.resolve()
    target = args.output.resolve()
    if source == target:
        parser.error("Input and output paths must differ")
    build(json.loads(source.read_text(encoding="utf-8")), target)


if __name__ == "__main__":
    main()
