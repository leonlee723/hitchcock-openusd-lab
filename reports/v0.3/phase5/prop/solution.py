"""Parameterized OpenUSD desk generator.

layout() is pure Python math (no pxr) so it can be unit-tested without USD.
build() uses pxr to write a self-contained USDA file.
"""


def layout(width, depth, height):
    """Compute all desk components.

    Returns a dict with keys:
      'top', 'legs' (dict FL/FR/BL/BR), 'frame' (dict Back/Left/Right),
      'drawer' (dict Front/Bottom/Left/Right/Back/Pull), 'looks' (dict Wood/Brass).
    Each component is a dict with 'center' (x,y,z) and 'size' (x,y,z).
    """
    w, d, h = width, depth, height

    parts = {}

    # Top
    parts["top"] = {
        "center": (0.0, h - 0.02, 0.0),
        "size": (w, 0.04, d),
    }

    # Legs
    leg_x = w / 2.0 - 0.065
    leg_z = d / 2.0 - 0.065
    leg_y = (h - 0.04) / 2.0
    leg_size = (0.055, h - 0.04, 0.055)
    legs = {}
    for name, sx, sz in (
        ("FL", -1.0, 1.0),
        ("FR", 1.0, 1.0),
        ("BL", -1.0, -1.0),
        ("BR", 1.0, -1.0),
    ):
        legs[name] = {
            "center": (sx * leg_x, leg_y, sz * leg_z),
            "size": leg_size,
        }
    parts["legs"] = legs

    # Frame
    frame = {}
    frame["Back"] = {
        "center": (0.0, h - 0.10, -d / 2.0 + 0.065),
        "size": (w - 0.185, 0.12, 0.03),
    }
    frame["Left"] = {
        "center": (-(w / 2.0 - 0.065), h - 0.10, 0.0),
        "size": (0.03, 0.12, d - 0.185),
    }
    frame["Right"] = {
        "center": (w / 2.0 - 0.065, h - 0.10, 0.0),
        "size": (0.03, 0.12, d - 0.185),
    }
    parts["frame"] = frame

    # Drawer
    drawer = {}
    drawer["Front"] = {
        "center": (0.0, h - 0.105, d / 2.0 - 0.045),
        "size": (w - 0.21, 0.11, 0.02),
    }
    drawer["Bottom"] = {
        "center": (0.0, h - 0.144, 0.045),
        "size": (w - 0.24, 0.012, d - 0.20),
    }
    drawer["Left"] = {
        "center": (-(w / 2.0 - 0.127), h - 0.098, 0.045),
        "size": (0.014, 0.08, d - 0.20),
    }
    drawer["Right"] = {
        "center": (w / 2.0 - 0.127, h - 0.098, 0.045),
        "size": (0.014, 0.08, d - 0.20),
    }
    drawer["Back"] = {
        "center": (0.0, h - 0.098, -d / 2.0 + 0.152),
        "size": (w - 0.268, 0.08, 0.014),
    }
    drawer["Pull"] = {
        "center": (0.0, h - 0.105, d / 2.0 - 0.0225),
        "size": (0.15, 0.018, 0.025),
    }
    parts["drawer"] = drawer

    # Looks (material parameters)
    parts["looks"] = {
        "Wood": {"diffuseColor": (0.31, 0.115, 0.045), "roughness": 0.38},
        "Brass": {"diffuseColor": (0.65, 0.36, 0.10), "roughness": 0.26, "metallic": 0.85},
    }

    return parts


def build(width, depth, height, output):
    """Write a self-contained USDA file describing the desk."""
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade

    parts = layout(width, depth, height)

    stage = Usd.Stage.CreateNew(output)
    stage.SetMetadata("metersPerUnit", 1.0)
    stage.SetMetadata("timeCodesPerSecond", 24.0)
    stage.SetMetadata("upAxis", "Y")

    desk = UsdGeom.Xform.Define(stage, "/Desk")
    stage.SetDefaultPrim(desk.GetPrim())

    def make_cube(path, center, size):
        cube = UsdGeom.Cube.Define(stage, path)
        cube.GetPrim().GetAttribute("size").Set(1.0)
        xform = UsdGeom.Xformable(cube.GetPrim())
        xform.AddTranslateOp().Set(Gf.Vec3d(*center))
        xform.AddScaleOp().Set(Gf.Vec3f(*size))
        return cube

    def make_material(path, diffuse, roughness, metallic=None):
        material = UsdShade.Material.Define(stage, path)
        shader = UsdShade.Shader.Define(stage, path + "/Shader")
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
            Gf.Vec3f(*diffuse)
        )
        shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(roughness)
        if metallic is not None:
            shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(metallic)
        surface = shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
        material.CreateSurfaceOutput().ConnectToSource(surface)
        material.GetPrim().GetReferences()
        return material

    wood = make_material(
        "/Desk/Looks/Wood",
        parts["looks"]["Wood"]["diffuseColor"],
        parts["looks"]["Wood"]["roughness"],
    )
    brass = make_material(
        "/Desk/Looks/Brass",
        parts["looks"]["Brass"]["diffuseColor"],
        parts["looks"]["Brass"]["roughness"],
        metallic=parts["looks"]["Brass"]["metallic"],
    )

    def bind(cube, material):
        UsdShade.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(material)

    # Top
    top = make_cube("/Desk/Top", parts["top"]["center"], parts["top"]["size"])
    bind(top, wood)

    # Legs
    for name, leg in parts["legs"].items():
        cube = make_cube("/Desk/Legs/" + name, leg["center"], leg["size"])
        bind(cube, wood)

    # Frame
    for name, f in parts["frame"].items():
        cube = make_cube("/Desk/Frame/" + name, f["center"], f["size"])
        bind(cube, wood)

    # Drawer
    for name, dr in parts["drawer"].items():
        cube = make_cube("/Desk/Drawer/" + name, dr["center"], dr["size"])
        if name == "Pull":
            bind(cube, brass)
        else:
            bind(cube, wood)

    stage.GetRootLayer().Save()
