"""Check the installed binding, composition, transforms and Storm registration."""
import os
from pathlib import Path

from pxr import Gf, Usd, UsdGeom, UsdImagingGL


def main() -> None:
    prefix = Path(os.environ["LAB_PREFIX"])
    print(Usd.__file__, Usd.GetVersion())
    assert Path(Usd.__file__).resolve().is_relative_to(prefix)
    assert Usd.GetVersion() == (0, 26, 11)
    stage = Usd.Stage.Open(str(Path(__file__).with_name("smoke.usda")))
    assert not stage.GetCompositionErrors()
    assert stage.GetDefaultPrim().GetName() == "World"
    assert UsdGeom.GetStageUpAxis(stage) == "Y"
    assert UsdGeom.GetStageMetersPerUnit(stage) == 1
    assert stage.GetFramesPerSecond() == stage.GetTimeCodesPerSecond() == 24
    cube = UsdGeom.Cube(stage.GetPrimAtPath("/World/Calibration"))
    assert cube.GetSizeAttr().Get() == 0.7
    assert cube.ComputeVisibility() == "inherited"
    matrix = cube.ComputeLocalToWorldTransform(Usd.TimeCode.Default())
    origin = matrix.Transform(Gf.Vec3d(0))
    print("center", origin)
    assert tuple(origin) == (0.0, 0.35, 0.0)
    plugins = UsdImagingGL.Engine.GetRendererPlugins()
    print("plugins", plugins)
    assert "HdStormRendererPlugin" in plugins


if __name__ == "__main__":
    main()
