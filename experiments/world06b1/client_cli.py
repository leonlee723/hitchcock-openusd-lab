from pathlib import Path
import sys, json, time, os
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.managed_client import Session
from hitchcock.protocol import Failure


def apply(client, rev, op):
    rid = uuid4().hex
    plan = client.review(rev, op, rid)
    return client.confirm(plan["intent"], rid)


if __name__ == "__main__":
    c = Session(sys.argv[1])
    if sys.argv[2] == "trial":
        path = c.spec["allowed"] + "/Trial"
        for i, op in enumerate(
            [
                dict(kind="create_box@1", target=path, size=[0.7, 0.7, 0.7], center=[0, 0, 0]),
                dict(kind="translate@1", target=path, center=[0.42, 0, 0]),
                dict(kind="visibility@1", target=path, value="invisible"),
                dict(restore=2, reason="undo"),
            ]
        ):
            print(i, apply(c, i, op)["revision"], flush=True)
    else:
        msg = json.loads(sys.stdin.buffer.read(65537))
        action = msg["action"]
        try:
            if msg.get("delay"):
                time.sleep(1.2)
            if action == "inspect":
                out = c.inspect()
            elif action == "plan":
                out = c.review(msg["revision"], msg["op"], msg["gesture"])
            elif action == "confirm":
                out = c.confirm(msg["intent"], msg["gesture"])
                if msg.get("drop"):
                    os._exit(92)
            elif action == "direct":
                out = apply(c, msg["revision"], msg["op"])
            else:
                raise Failure("BAD_SCOPE", "invalid action")
            print(json.dumps(dict(ok=True, out=out, id=msg["id"], session=c.task)))
        except Failure as e:
            print(json.dumps(dict(ok=False, error=e.code, id=msg["id"], session=c.task)))
