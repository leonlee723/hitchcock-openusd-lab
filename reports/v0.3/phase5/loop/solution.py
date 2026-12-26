"""Parametric walnut writing desk USD generator.

layout() is a pure-Python function that computes the geometry of every part.
build() uses layout() to author a self-contained USDA file via pxr.
"""


def layout(width, depth, height):
    """Compute the parts of a writing desk.

    Returns a dict with keys:
        top:      dict(size, center)
        legs:     dict of FL/FR/BL/BR -> dict(size, center)
        frame:    dict of Back/Left/Right -> dict(size, center)
        drawer:   dict of Front/Bottom/Left/Right/Back/Pull -> dict(size, center)
        materials: dict of Wood/Brass -> dict of shader params

    All sizes/centers are full dimensions in metres, local Y-up, ground Y=0,
    front +Z.  Each part is an axis-aligned cube of size 1 that is translated
    to its center and scaled by its full dimensions.
    """
    w, d, h = width, depth, height

    parts = {
        "top": {
            "size": (w, 0.04, d),
            "center": (0.0, h - 0.02, 0.0),
        },
        "legs": {
            "FL": {
                "size": (0.055, h - 0.04, 0.055),
                "center": (-(w / 2 - 0.065), (h - 0.04) / 2, d / 2 - 0.065),
            },
            "FR": {
                "size": (0.055, h - 0.04, 0.055),
                "center": (w / 2 - 0.065, (h - 0.04) / 2, d / 2 - 0.065),
            },
            "BL": {
                "size": (0.055, h - 0.04, 0.055),
                "center": (-(w / 2 - 0.065), (h - 0.04) / 2, -(d / 2 - 0.065)),
            },
            "BR": {
                "size": (0.055, h - 0.04, 0.055),
                "center": (w / 2 - 0.065, (h - 0.04) / 2, -(d / 2 - 0.065)),
            },
        },
        "frame": {
            "Back": {
                "size": (w - 0.185, 0.12, 0.03),
                "center": (0.0, h - 0.10, -d / 2 + 0.065),
            },
            "Left": {
                "size": (0.03, 0.12, d - 0.185),
                "center": (-(w / 2 - 0.065), h - 0.10, 0.0),
            },
            "Right": {
                "size": (0.03, 0.12, d - 0.185),
                "center": (w / 2 - 0.065, h - 0.10, 0.0),
            },
        },
        "drawer": {
            "Front": {
                "size": (w - 0.21, 0.11, 0.02),
                "center": (0.0, h - 0.105, d / 2 - 0.045),
            },
            "Bottom": {
                "size": (w - 0.24, 0.012, d - 0.20),
                "center": (0.0, h - 0.144, 0.045),
            },
            "Left": {
                "size": (0.014, 0.08, d - 0.20),
                "center": (-(w / 2 - 0.127), h - 0.098, 0.045),
            },
            "Right": {
                "size": (0.014, 0.08, d - 0.20),
                "center": (w / 2 - 0.127, h - 0.098, 0.045),
            },
            "Back": {
                "size": (w - 0.268, 0.08, 0.014),
                "center": (0.0, h - 0.098, -d / 2 + 0.152),
            },
            "Pull": {
                "size": (0.15, 0.018, 0.025),
                "center": (0.0, h - 0.105, d / 2 - 0.0225),
            },
        },
        "materials": {
            "Wood": {
                "diffuseColor": (0.31, 0.115, 0.045),
                "roughness": 0.38,
                "metallic": 0.0,
            },
            "Brass": {
                "diffuseColor": (0.65, 0.36, 0.10),
                "roughness": 0.26,
                "metallic": 0.85,
            },
        },
    }
    return parts


def build(width=1.4, depth=0.7, height=0.76, output="desk.usda"):
    """Author a self-contained USDA file describing the desk."""
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade

    parts = layout(width, depth, height)

    stage = Usd.Stage.CreateNew(output)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    stage.SetFramesPerSecond(24)
    stage.SetTimeCodesPerSecond(24)

    desk = UsdGeom.Xform.Define(stage, "/Desk")
    stage.SetDefaultPrim(desk.GetPrim())

    # Materials
    materials = {}
    for name, params in parts["materials"].items():
        mat_path = "/Desk/Looks/" + name
        material = UsdShade.Material.Define(stage, mat_path)
        shader = UsdShade.Shader.Define(stage, mat_path + "/Shader")
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
        shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
            Gf.Vec3f(*params["diffuseColor"])
        )
        shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(
            params["roughness"]
        )
        shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(
            params["metallic"]
        )
        material.CreateSurfaceOutput().ConnectToSource(
            shader.ConnectableAPI(), "surface"
        )
        material.GetPrim().CreateAttribute(
            "outputs:surface", Sdf.ValueTypeNames.Token, False
        )
        materials[name] = material

    def add_cube(path, size, center, material):
        cube = UsdGeom.Cube.Define(stage, path)
        cube.CreateSizeAttr(1.0)
        cube.AddTranslateOp().Set(Gf.Vec3d(*center))
        cube.AddScaleOp().Set(Gf.Vec3f(*size))
        UsdShade.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(material)

    # Top
    add_cube("/Desk/Top", parts["top"]["size"], parts["top"]["center"], materials["Wood"])

    # Legs
    for name, leg in parts["legs"].items():
        add_cube("/Desk/Legs/" + name, leg["size"], leg["center"], materials["Wood"])

    # Frame
    for name, frame in parts["frame"].items():
        add_cube("/Desk/Frame/" + name, frame["size"], frame["center"], materials["Wood"])

    # Drawer
    for name, drawer in parts["drawer"].items():
        mat = materials["Brass"] if name == "Pull" else materials["Wood"]
        add_cube("/Desk/Drawer/" + name, drawer["size"], drawer["center"], mat)

    stage.GetRootLayer().Save()
    return output
