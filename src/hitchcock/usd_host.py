"""Trusted pxr host. The validator never imports the candidate Python module."""
import json
import math
from pathlib import Path
import runpy
import sys

from pxr import Usd, UsdGeom, UsdShade, UsdUtils


def bounds(w, d, h):
    """Independent expected world-space limits, not the generator's transforms."""
    x, z = w / 2, d / 2
    parts = {
        "Top": (-x, h-.04, -z, x, h, z),
        "Frame/Back": (-x+.0925, h-.16, -z+.05, x-.0925, h-.04, -z+.08),
        "Drawer/Front": (-x+.105, h-.16, z-.055, x-.105, h-.05, z-.035),
        "Drawer/Bottom": (-x+.12, h-.15, -z+.145, x-.12, h-.138, z-.055),
        "Drawer/Back": (-x+.134, h-.138, -z+.145, x-.134, h-.058, -z+.159),
        "Drawer/Pull": (-.075, h-.114, z-.035, .075, h-.096, z-.01),
    }
    for side, sign in (("Left", -1), ("Right", 1)):
        a = sign * (x-.065)
        parts["Frame/"+side] = (a-.015, h-.16, -z+.0925, a+.015, h-.04, z-.0925)
        b = sign * (x-.127)
        parts["Drawer/"+side] = (b-.007, h-.138, -z+.145, b+.007, h-.058, z-.055)
        for end, c in (("F", z-.065), ("B", -z+.065)):
            parts["Legs/"+end+side[0]] = (a-.0275, 0, c-.0275, a+.0275, h-.04, c+.0275)
    return parts


def validate(path, width, depth, height):
    stage = Usd.Stage.Open(str(path))
    errors = []
    measured = {}
    tolerance = 1e-5

    def compare(label, actual, expected):
        if isinstance(expected, tuple):
            ok = len(actual) == len(expected) and all(isinstance(a, (float, int)) and math.isfinite(a) and abs(a-b) <= tolerance
                                                       for a, b in zip(actual, expected))
        else:
            ok = actual == expected
        if not ok:
            errors.append(dict(path=label, expected=expected, actual=str(actual)))

    root = stage.GetDefaultPrim()
    compare("defaultPrim", str(root.GetPath()) if root else None, "/Desk")
    compare("/Desk.type", stage.GetPrimAtPath("/Desk").GetTypeName(), "Xform")
    compare("upAxis", UsdGeom.GetStageUpAxis(stage), "Y")
    compare("metersPerUnit", stage.GetMetadata("metersPerUnit"), 1)
    compare("fps", stage.GetFramesPerSecond(), 24)
    compare("timeCodesPerSecond", stage.GetTimeCodesPerSecond(), 24)
    compare("composition", [str(e) for e in stage.GetCompositionErrors()], [])
    layers, assets, missing = UsdUtils.ComputeAllDependencies(str(path))
    compare("dependencies", (len(layers), len(assets), len(missing)), (1, 0, 0))
    expected = bounds(width, depth, height)
    geometry = [p for p in stage.Traverse() if p.IsA(UsdGeom.Gprim)]
    compare("animated", [str(a.GetPath()) for p in stage.Traverse()
                         for a in p.GetAuthoredAttributes() if a.GetNumTimeSamples()], [])
    compare("geometry", sorted(str(p.GetPath()) for p in geometry), sorted("/Desk/"+k for k in expected))
    cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
    for name, box in expected.items():
        key = "/Desk/" + name
        prim = stage.GetPrimAtPath(key)
        compare(key+".type", prim.GetTypeName() if prim else None, "Cube")
        if not prim or not prim.IsA(UsdGeom.Cube):
            continue
        compare(key+".size", UsdGeom.Cube(prim).GetSizeAttr().Get(), 1)
        compare(key+".visibility", UsdGeom.Imageable(prim).ComputeVisibility(), "inherited")
        transform = UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
        compare(key+".axisAligned", tuple(transform[i][j] for i in range(3) for j in range(3) if i != j),
                (0,) * 6)
        compare(key+".scale", tuple(transform[i][i] for i in range(3)),
                tuple(box[i+3] - box[i] for i in range(3)))
        world = cache.ComputeWorldBound(prim).ComputeAlignedRange()
        actual = tuple(world.GetMin()) + tuple(world.GetMax())
        compare(key+".bounds", actual, box)
        brass = name == "Drawer/Pull"
        compare(key+".api", prim.HasAPI(UsdShade.MaterialBindingAPI), True)
        material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
        binding = str(material.GetPath()) if material else None
        compare(key+".binding", binding, "/Desk/Looks/" + ("Brass" if brass else "Wood"))
        measured[key] = dict(bounds=actual, expected=box, material=binding)
        if not material:
            continue
        shader, output, _ = material.ComputeSurfaceSource()
        compare(key+".surface", str(output), "surface")
        compare(key+".shader", shader.GetIdAttr().Get() if shader else None, "UsdPreviewSurface")
        if shader:
            compare(key+".surfaceOutput", bool(shader.GetOutput("surface")), True)
            color = shader.GetInput("diffuseColor").Get()
            compare(key+".color", tuple(color or ()), (.65,.36,.10) if brass else (.31,.115,.045))
            compare(key+".roughness", (shader.GetInput("roughness").Get(),), (.26 if brass else .38,))
            if brass:
                compare(key+".metallic", (shader.GetInput("metallic").Get(),), (.85,))
    return dict(status="FAIL" if errors else "PASS", errors=errors, tolerance=tolerance,
                geometry_count=len(geometry), measurements=measured)


if __name__ == "__main__":
    action, source, config = sys.argv[1:]
    from hitchcock.sdk_identity import BUILD_ID
    Path("host.json").write_text(json.dumps(dict(build_id=BUILD_ID, python=sys.executable, prefix=sys.prefix,
        usd_version=Usd.GetVersion(), module=Usd.__file__)))
    params = json.loads(Path(config).read_text())
    if action == "build":
        runpy.run_path(source)["build"](params["width"], params["depth"], params["height"],
                                        str(Path.cwd() / "desk.usda"))
    elif action == "validate":
        try:
            report = validate(source, **params)
            data = json.dumps(report, indent=2, allow_nan=False)
        except Exception as exc:
            report = dict(status="FAIL", errors=[dict(path=Path(source).name, actual=str(exc))])
            data = json.dumps(report)
        Path("validation.json").write_text(data + "\n")
        sys.exit(0 if report["status"] == "PASS" else 1)
    else:
        raise ValueError("Unknown host action")
