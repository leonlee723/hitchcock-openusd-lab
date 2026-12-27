import json, sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path.cwd() / "scripts/opendcc"))
from managed_world import Session, location
from hitchcock.protocol import Failure

name, task = sys.argv[1:]
c = Session(task, store=location(name))


def state():
    return json.loads((c.dir / "current.json").read_bytes())["history"]


def review(op):
    g = uuid4().hex
    plan = c.review(len(state()) - 1, op, g)
    return plan, g


def execute(op):
    plan, g = review(op)
    print(plan["detail"]["changes"], flush=True)
    c.confirm(plan["intent"], g)
    return plan["detail"]["changes"][0]["new"] if "kind" in op else None


def reject(fn):
    before = state()
    try:
        fn()
    except Failure as e:
        print("rejected", e.code, flush=True)
    else:
        raise AssertionError
    assert before == state()


parent = c.spec["allowed"]
a = dict(
    kind="create_profile_mesh@1",
    target=parent + "/PartA",
    size=[0.7, 0.5, 0.5],
    center=[-1.0, 0.0, 0.0],
    radius=0.1,
)
b = dict(a, target=parent + "/PartB", center=[1.0, 0.0, 0.0], size=[0.6, 0.4, 0.4])
cancel, g = review(a)
assert len(state()) == 1
reject(lambda: c.confirm(cancel["intent"], "wrong"))
source = execute(a)["output"]
reject(lambda: c.confirm(cancel["intent"], g))
execute(b)
edit = dict(kind="deform_mesh@1", target=a["target"], source=source, delta=0.2)
execute(edit)
reject(lambda: review(edit))
for op in [
    a,
    dict(b, target=parent + "/C", radius=-1),
    dict(a, target="/World/Fake"),
    dict(edit, points=[0]),
    dict(edit, delta=0),
    dict(edit, target=b["target"]),
]:
    reject(lambda: review(op))
for i, reason in [(2, "undo"), (3, "redo")]:
    execute(dict(restore=i, reason=reason))
    rows = state()
    assert rows[-1]["files"] == rows[i]["files"] and rows[-1]["root"] == rows[i]["root"]
assert Session(task, store=location(name)).inspect()["revision"] == 5
