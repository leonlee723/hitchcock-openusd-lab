"""Mutations are session opinions on a private reopened fixture. No Save."""

import json, sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "src"))
from pxr import Usd, UsdGeom as G, Sdf
from hitchcock.dcc.managed import derive
from hitchcock.dcc.world_usd import closure
from hitchcock.protocol import Failure
from hitchcock.world import key

lab = Path(sys.argv[1])
task = sys.argv[2]
root = lab / "world-lab" / task
spec = json.loads((root / f"project-{task}.json").read_bytes())
d = root / task
pin = (d / "current.json").read_bytes()
row = json.loads(pin)["history"][2]
for kind in ["primvar", "translate", "animation", "mass", "unknown", "hash", "uv"]:
    s = Usd.Stage.Open(str(d / row["root"]))
    s.SetEditTarget(s.GetSessionLayer())
    path = spec["allowed"] + "/PartA"
    parent = s.GetPrimAtPath(path)
    m = G.Mesh(parent.GetChild("Visual"))
    op = dict(
        kind="deform_mesh@1",
        target=path,
        delta=0.1,
        source=m.GetPrim().GetCustomDataByKey("hitchcock:geometry"),
    )
    if kind == "primvar":
        G.PrimvarsAPI(m).CreatePrimvar("unsafe", Sdf.ValueTypeNames.Float, "constant").Set(1.0)
    if kind == "translate":
        G.Xformable(parent).AddScaleOp().Set((2, 1, 1))
    if kind == "animation":
        m.GetPointsAttr().Set(m.GetPointsAttr().Get(), 1)
    if kind == "mass":
        parent.CreateAttribute("physics:mass", Sdf.ValueTypeNames.Float).Set(3.0)
    if kind == "unknown":
        m.GetPrim().CreateAttribute("unrelated", Sdf.ValueTypeNames.Float).Set(1.0)
    if kind == "hash":
        op["source"] = "0" * 64
    if kind == "uv":
        G.PrimvarsAPI(m).GetPrimvar("st").SetIndices([0])
    try:
        derive(s, spec, [op], 2, key(row["files"]))
    except (Failure, ValueError) as e:
        print(kind, str(e))
    else:
        raise AssertionError(kind)
    assert not s.GetRootLayer().dirty and (d / "current.json").read_bytes() == pin
assert closure(d, row["root"]) == row["files"]
oversized = lab / "oversize.usda"
with oversized.open("xb") as f:
    f.write(b"#usda 1.0\n" + b" " * 262144)
oversized.chmod(0o444)
try:
    closure(lab, oversized.name)
except Failure as e:
    print("oversize", e.code)
else:
    raise AssertionError
