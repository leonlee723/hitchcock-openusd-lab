"""Generate original local fixtures in a fresh root using the verified USD SDK."""

import sys
from pathlib import Path
from pxr import Usd, UsdGeom as G, UsdPhysics as P, UsdSemantics as Sem, Gf, Sdf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.world import canonical, key
from hitchcock.dcc.world_usd import closure


def seal(path, data):
    with path.open("xb") as f:
        f.write(canonical(data))
    path.chmod(0o444)


def generate(root, task, z):
    d = root / task
    d.mkdir()
    unit, axis, rate = (0.01, "Z", 30) if z else (1.0, "Y", 24)
    top = "/Item" if z else "/Assembly"
    parent = top + ("/Container" if z else "/Rack")
    names = [parent + "/" + k for k in (["Body", "Lid"] if z else ["Beam", "Rail"])]
    part = Usd.Stage.CreateNew(str(d / "component.usda"))
    bar = G.Cube.Define(part, "/Part")
    bar.CreateSizeAttr(1.0)
    bar.CreateDisplayColorAttr([Gf.Vec3f(0.65, 0.1, 0.08)])
    bar.AddTranslateOp().Set(Gf.Vec3d(*(v / unit for v in ((0, 0, -0.56) if z else (0, -0.56, 0)))))
    bar.AddScaleOp().Set(Gf.Vec3f(*(v / unit for v in ((3.8, 0.6, 0.1) if z else (3.8, 0.1, 0.6)))))
    part.GetRootLayer().Save()
    base = Usd.Stage.CreateNew(str(d / "original.usda"))
    base.SetTimeCodesPerSecond(rate)
    base.SetFramesPerSecond(rate)
    G.Xform.Define(base, top)
    holder = G.Xform.Define(base, parent).GetPrim()
    holder.SetCustomDataByKey("foreign:note", "retain")
    attr = holder.CreateAttribute("foreign:pulse", Sdf.ValueTypeNames.Float)
    attr.Set(3.0, 0)
    attr.Set(8.0, rate)
    for name in names:
        p = G.Xform.Define(base, name).GetPrim()
        Sem.LabelsAPI.Apply(p, "legacy").CreateLabelsAttr(["keep"])
    P.MassAPI.Apply(base.GetPrimAtPath(names[0])).CreateMassAttr(2.0)
    ref = base.DefinePrim(parent + "/Foot")
    ref.GetReferences().AddReference("component.usda", "/Part")
    if z:
        vs = holder.GetVariantSets().AddVariantSet("finish")
        for v in ("dark", "light"):
            vs.AddVariant(v)
            vs.SetVariantSelection(v)
            with vs.GetVariantEditContext():
                holder.CreateAttribute("foreign:finish", Sdf.ValueTypeNames.String).Set(v)
        vs.SetVariantSelection("dark")
    camera = G.Camera.Define(base, top + "/Eye")
    camera.CreateFocalLengthAttr(45.0)
    camera.CreateHorizontalApertureAttr(27.0)
    camera.CreateVerticalApertureAttr(15.1875)
    camera.CreateClippingRangeAttr(Gf.Vec2f(0.01, 5000))
    camera.AddTranslateOp().Set(Gf.Vec3d(0, -8 / unit, 0) if z else Gf.Vec3d(0, 0, 8))
    if z:
        camera.AddRotateXOp().Set(90.0)
    base.GetRootLayer().Save()
    s = Usd.Stage.CreateNew(str(d / "entry.usda"))
    s.GetRootLayer().subLayerPaths = ["original.usda"]
    G.SetStageUpAxis(s, axis)
    G.SetStageMetersPerUnit(s, unit)
    P.SetStageKilogramsPerUnit(s, 1)
    s.SetFramesPerSecond(rate)
    s.SetTimeCodesPerSecond(rate)
    s.SetStartTimeCode(0)
    s.SetEndTimeCode(rate)
    if not z:
        s.SetDefaultPrim(s.GetPrimAtPath(top))
    s.OverridePrim(parent).SetCustomDataByKey("foreign:override", "director")
    s.GetRootLayer().Save()
    for f in d.glob("*.usda"):
        f.chmod(0o444)
    spec = dict(
        id=task,
        type="general@1",
        profile="synthetic-only@1",
        resolver="flat-local@1",
        targets=names,
        reviewer="fixture-reviewer",
        camera=top + "/Eye",
        extensions=[]
        if not z
        else [
            dict(
                id="lab",
                version=1,
                provides=["lab.describe"],
                requires=["world.inspect"],
                permissions=["read"],
            )
        ],
    )
    seal(root / ("project-" + task + ".json"), spec)
    seal(
        d / "current.json",
        dict(
            project=key(spec),
            history=[
                dict(revision=0, root="entry.usda", files=closure(d, "entry.usda"), parent=None)
            ],
        ),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir()
    generate(root, "rack", False)
    generate(root, "container", True)
