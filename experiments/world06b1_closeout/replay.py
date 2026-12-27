"""Test profile only. The application entry never imports this file."""

import sys, json
from pathlib import Path
from uuid import uuid4

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts/opendcc"))
from managed_world import launch, location, Session


def apply(c, i, op):
    gesture = uuid4().hex
    plan = c.review(i, op, gesture)
    return c.confirm(plan["intent"], gesture)


if __name__ == "__main__":
    name, task, action, *args = sys.argv[1:]
    c = Session(task, store=location(name))
    if action == "external":
        m = json.load(sys.stdin)
        print(json.dumps(apply(c, m["revision"], m["op"])))
    elif action == "mirror":
        dest = Session(args[0], store=location(name))
        rows = json.loads((c.dir / "current.json").read_bytes())["history"]
        for i, row in enumerate(rows[1:]):
            op = row["reason"]
            if "manifest" in op:
                op = json.loads((c.dir / (op["manifest"] + ".json")).read_bytes())["ops"][0]
            print(json.dumps(apply(dest, i, op)["receipt"]), flush=True)
    else:
        launch(
            name,
            task,
            action,
            setup=Path(__file__).parent / "gui",
            extras=dict(TEST_CASE=args[0], HITCHCOCK_TRACE_PICK="1"),
        )
