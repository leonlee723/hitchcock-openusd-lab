"""Independent evidence consumer, run using the official SDK. No World implementation imports."""

import json, hashlib, sys
from pathlib import Path
from pxr import Usd, UsdGeom as G, Gf


def load(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inspect(store, task, target):
    d = store / task / task
    spec = load(d.parent / ("project-" + task + ".json"))
    parent = spec["allowed"]
    target = parent + "/" + target
    history = load(d / "current.json")["history"]
    results = []
    for i, row in enumerate(history):
        assert row["revision"] == i and row["parent"] == (i - 1 if i else None)
        assert history[0]["files"].items() <= row["files"].items()
        assert all(sha(d / path) == h for path, h in row["files"].items())
        s = Usd.Stage.Open(str(d / row["root"]))
        assert not s.GetCompositionErrors()
        assert {Path(l.realPath).name for l in s.GetUsedLayers() if not l.anonymous} == set(
            row["files"]
        )
        assert len(row["files"]) <= 40
        if i:
            ticket = load(d.parent / ("approval-" + row["approval"] + ".json"))
            assert ticket["request"] == row["request"] and ticket["expected"] == i - 1
            if "restore" in row["reason"]:
                assert ticket["scope"] == [parent, row["root"]]
            else:
                assert ticket["scope"] == [
                    load(d / (row["reason"]["manifest"] + ".json"))["ops"][0]["target"]
                ]
        assert s.GetPrimAtPath(parent + "/Foot").IsA(G.Cube)
        u = G.GetStageMetersPerUnit(s)
        rate = s.GetTimeCodesPerSecond()
        assert (G.GetStageUpAxis(s), u, rate) in [("Y", 1, 24), ("Z", 0.01, 30)]
        assert bool(s.GetDefaultPrim()) == (u == 1)
        holder = s.GetPrimAtPath(parent)
        assert holder.GetCustomDataByKey("foreign:override") == "director"
        assert holder.GetCustomDataByKey("foreign:note") == "retain"
        assert holder.GetAttribute("foreign:pulse").Get(rate) == 8
        if u < 1:
            assert holder.GetVariantSet("finish").GetVariantSelection() == "dark"
        for j, name in enumerate(spec["targets"]):
            item = s.GetPrimAtPath(name)
            assert list(item.GetAttribute("semantics:labels:legacy").Get()) == ["keep"]
            m = item.GetAttribute("physics:mass")
            if j:
                assert not m.HasAuthoredValueOpinion()
            else:
                assert (
                    m.Get() == 2
                    and Path(m.GetPropertyStack()[0].layer.realPath).name == "original.usda"
                )
        p = s.GetPrimAtPath(target)
        if not p:
            results.append(None)
            continue
        assert p.IsA(G.Xform)
        mesh = G.Mesh(p.GetChild("Visual"))
        attr = p.GetAttribute("xformOp:translate")
        points = mesh.GetPointsAttr()
        dims = mesh.GetExtentAttr().Get()
        assert len(points.Get()) == 8 and len(mesh.GetFaceVertexIndicesAttr().Get()) == 24
        assert Gf.IsClose(dims[0], -dims[1], 1e-5)
        results.append(
            dict(
                path=target,
                size=list((dims[1] - dims[0]) * u),
                xyz=list(attr.Get() * u),
                visibility=G.Imageable(p).ComputeVisibility(),
                meshSource=sha(Path(points.GetPropertyStack()[0].layer.realPath)),
                positionSource=sha(Path(attr.GetPropertyStack()[0].layer.realPath)),
                displaySource=sha(
                    Path(p.GetAttribute("visibility").GetPropertyStack()[0].layer.realPath)
                ),
            )
        )
    return results


root, task, direct, label = sys.argv[1:]
root = Path(root)
store = root / "world-lab"
events = [json.loads(l) for l in (root / label / "events.jsonl").read_text().splitlines()]
frames = [r for r in events if r["event"] == "frame"]
assert [f["rev"] for f in frames] == list(range(10))
assert len({f["win"] for f in frames}) == 1
assert [f["cursor"] for f in frames] == [0, 1, 2, 1, 2, 3, 4, 5, 6, 0]
ops = [e["msg"]["op"] for e in events if e["event"] == "request" and e["msg"]["action"] == "plan"]
assert len(ops) == 8
assert ops[0]["size"] != ops[1]["size"] and ops[0]["center"] != ops[1]["center"]
assert [op.get("kind", op.get("reason")) for op in ops] == ["create_box@1"] * 2 + [
    "undo",
    "redo",
] + ["translate@1"] * 2 + ["visibility@1"] * 2
values = []
for j, create in enumerate(ops[:2]):
    target = create["target"]
    name = target.split("/")[-1]
    ui = inspect(store, task, name)
    other = inspect(store, direct, name)
    assert ui == other and len(ui) == 10
    unit = G.GetStageMetersPerUnit(Usd.Stage.Open(str(store / task / task / "entry.usda")))

    def roundtrip(values):
        return [v / unit * unit for v in values]

    assert ui[0] is None and ui[1 + j]["xyz"] == roundtrip(create["center"])
    assert all(abs(x - y) < 1e-5 for x, y in zip(ui[1 + j]["size"], create["size"]))
    assert ui[3] == ui[1] and ui[4] == ui[2]
    assert (
        ui[5 + j]["xyz"] == roundtrip(ops[4 + j]["center"])
        and ui[5 + j]["xyz"][0] > ui[4]["xyz"][0] + 0.1
    )
    assert ui[7 + j]["visibility"] == "invisible"
    assert ui[9]["visibility"] == ("inherited" if j else "invisible")
    assert len({r["meshSource"] for r in ui if r}) == 1
    for i, row in enumerate(ui):
        state = frames[i]["state"].get(target)
        if row:
            assert state["xyz"] == row["xyz"] and state["value"] == row["visibility"]
        else:
            assert state is None
        if i and i not in ([1, 5, 7] if j == 0 else [2, 3, 4, 6, 8, 9]):
            assert row == ui[i - 1]
    values.append(ui)
for event in events:
    if event["event"] == "attach":
        assert event["stages"] == 1 and event["provider"] == "ordinary.cpu"
assert (
    len({row["request"] for row in load(store / task / task / "current.json")["history"][1:]}) == 9
)
print(json.dumps(values))
