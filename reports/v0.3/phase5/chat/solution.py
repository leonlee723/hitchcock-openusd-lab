"""Parameterized OpenUSD desk generator.

layout() is a pure-Python function that computes the geometry of a desk.
build() uses layout() to write a USDA file via pxr (imported only inside build).
"""


def layout(width, depth, height):
    """Compute the desk parts.

    Returns a dict with keys:
      - 'top': (center, size)
      - 'legs': dict of leg name -> (center, size)
      - 'frame': dict of frame name -> (center, size)
      - 'drawer': dict of drawer name -> (center, size)
      - 'pull': (center, size)

    Each center/size is a 3-tuple in XYZ order. All components are axis-aligned
    cubes of size 1 that are translated then scaled by their full dimensions.
    """
    w, d, h = width, depth, height

    parts = {}

    # Top
    parts["top"] = ((0.0, h - 0.02, 0.0), (w, 0.04, d))

    # Legs: FL, FR, BL, BR
    # x = +-(w/2 - 0.065), z = +-(d/2 - 0.065), y = (h - 0.04) / 2
    # L negative X, F positive Z
    leg_x = w / 2.0 - 0.065
    leg_z = d / 2.0 - 0.065
    leg_y = (h - 0.04) / 2.0
    leg_size = (0.055, h - 0.04, 0.055)
    parts["legs"] = {
        "FL": ((-leg_x, leg_y, leg_z), leg_size),
        "FR": ((leg_x, leg_y, leg_z), leg_size),
        "BL": ((-leg_x, leg_y, -leg_z), leg_size),
        "BR": ((leg_x, leg_y, -leg_z), leg_size),
    }

    # Frame
    frame_y = h - 0.10
    frame_size = (0.12,)
    parts["frame"] = {
        "Back": ((0.0, frame_y, -d / 2.0 + 0.065), (w - 0.185, 0.12, 0.03)),
        "Left": ((-(w / 2.0 - 0.065), frame_y, 0.0), (0.03, 0.12, d - 0.185)),
        "Right": ((w / 2.0 - 0.065, frame_y, 0.0), (0.03, 0.12, d - 0.185)),
    }

    # Drawer
    parts["drawer"] = {
        "Front": ((0.0, h - 0.105, d / 2.0 - 0.045), (w - 0.21, 0.11, 0.02)),
        "Bottom": ((0.0, h - 0.144, 0.045), (w - 0.24, 0.012, d - 0.20)),
        "Left": ((-(w / 2.0 - 0.127), h - 0.098, 0.045), (0.014, 0.08, d - 0.20)),
        "Right": ((w / 2.0 - 0.127, h - 0.098, 0.045), (0.014, 0.08, d - 0.20)),
        "Back": ((0.0, h - 0.098, -d / 2.0 + 0.152), (w - 0.268, 0.08, 0.014)),
    }

    # Pull
    parts["pull"] = ((0.0, h - 0.105, d / 2.0 - 0.0225), (0.15, 0.018, 0.025))

    return parts


def build(width, depth, height, output):
    """Write a USDA file describing the desk to ``output``."""
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade

    stage = Usd.Stage.CreateNew(output)

    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    stage.SetFramesPerSecond(24)
    stage.SetTimeCodesPerSecond(24)

    desk = UsdGeom.Xform.Define(stage, "/Desk")
    stage.SetDefaultPrim(desk.GetPrim())

    parts = layout(width, depth, height)

    # Materials
    wood = UsdShade.Material.Define(stage, "/Desk/Looks/Wood")
    wood_shader = UsdShade.Shader.Define(stage, "/Desk/Looks/Wood/Shader")
    wood_shader.CreateIdAttr("UsdPreviewSurface")
    wood_shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
        Gf.Vec3f(0.31, 0.115, 0.045)
    )
    wood_shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.38)
    wood_shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
    wood.CreateSurfaceOutput().ConnectToSource(wood_shader.ConnectableAPI(), "surface")

    brass = UsdShade.Material.Define(stage, "/Desk/Looks/Brass")
    brass_shader = UsdShade.Shader.Define(stage, "/Desk/Looks/Brass/Shader")
    brass_shader.CreateIdAttr("UsdPreviewSurface")
    brass_shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
        Gf.Vec3f(0.65, 0.36, 0.10)
    )
    brass_shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.26)
    brass_shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(0.85)
    brass_shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
    brass.CreateSurfaceOutput().ConnectToSource(brass_shader.ConnectableAPI(), "surface")

    def add_cube(path, center, size, material):
        cube = UsdGeom.Cube.Define(stage, path)
        cube.CreateSizeAttr(1.0)
        cube.AddTranslateOp().Set(Gf.Vec3d(*center))
        cube.AddScaleOp().Set(Gf.Vec3f(*size))
        UsdShade.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(material)

    # Top
    add_cube("/Desk/Top", parts["top"][0], parts["top"][1], wood)

    # Legs
    for name, (center, size) in parts["legs"].items():
        add_cube("/Desk/Legs/" + name, center, size, wood)

    # Frame
    for name, (center, size) in parts["frame"].items():
        add_cube("/Desk/Frame/" + name, center, size, wood)

    # Drawer
    for name, (center, size) in parts["drawer"].items():
        add_cube("/Desk/Drawer/" + name, center, size, wood)

    # Pull (brass)
    add_cube("/Desk/Drawer/Pull", parts["pull"][0], parts["pull"][1], brass)

    stage.GetRootLayer().Save()
