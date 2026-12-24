"""Drive the same application API in a development tree or relocated test package."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
A, B = "/World/Props/Tile", "/World/Props/Marker"
X, Y = [-.5, 0, 0], [1.5, .65, 0]
H = dict(actor="human", session="H")
P = dict(actor="program", session="P")


def call(task: str, action: str, **params) -> dict:
    request = dict(request_id=uuid4().hex, version="2", workspace=task,
                   capability_id="author." + action, parameters=params)
    proc = subprocess.run([ROOT / "hitchcock", "dcc"], input=json.dumps(request),
                          text=True, capture_output=True, timeout=25)
    if proc.stderr:
        print(proc.stderr, file=sys.stderr)
    reply = json.loads(proc.stdout)
    print(json.dumps(dict(request=request, exit=proc.returncode, reply=reply)), flush=True)
    assert reply["request_id"] == request["request_id"] and proc.returncode == int(not reply["ok"])
    return reply


def ok(task: str, action: str, **params) -> dict:
    response = call(task, action, **params)
    assert response["ok"], response
    return response["output"]


def values(info: dict) -> list:
    return [info["properties"][path + ".xformOp:translate"]["value"] for path in (A, B)]


def independent(task: str) -> None:
    first = ok(task, "create")
    assert first["axis"] == "Y" and first["weight"] == .25 and first["fps"] == 24
    with ThreadPoolExecutor(2) as pool:
        h, p = pool.map(lambda owner: ok(task, "begin", **owner), (H, P))
        assert h["pid"] != p["pid"] and h["build_id"] == p["build_id"] == first["build_id"]
        assert h["revision"] == p["revision"] == 0 and h["target"] != p["target"]
        pair = list(pool.map(lambda _: call(task, "edit", **H, prim=A, translation=X, work=0), range(2)))
        assert {r["error"] for r in pair} == {None, "WORK_CONFLICT"}
    assert call(task, "edit", actor="program", session="H", prim=A, translation=X, work=1)["error"] == "NOT_OWNER"
    b = ok(task, "edit", **P, prim=B, translation=Y, work=0)
    a = ok(task, "inspect", **H)
    assert values(a) == [X, [1.5, 0, 0]] and values(b) == [[0, 0, 0], Y]
    assert values(ok(task, "preview", **H, other="P", work=1)) == [X, Y]
    assert ok(task, "read")["record"] == first["record"]


def publish(task: str) -> None:
    rival = dict(session="Rival", actor="second")
    ok(task, "begin", **rival)
    ok(task, "edit", **rival, work=0, prim=A, translation=[.75, 0, 0])
    assert call(task, "preview", **H, work=1, other="Rival")["error"] == "OVERLAP"
    one = ok(task, "publish", **H, work=1, expected=0)
    assert values(one) == [X, [1.5, 0, 0]]
    for owner in (rival, P):
        err = call(task, "publish", **owner, work=1, expected=0)
        assert err["error"] == "REVISION_CONFLICT" and err["details"]["current"] == 1
    assert call(task, "rebase", **rival, work=1, expected=1)["details"]["properties"] == [A + ".xformOp:translate"]
    assert values(ok(task, "inspect", **rival))[0] == [.75, 0, 0]
    ok(task, "rebase", **P, work=1, expected=1)
    two = ok(task, "publish", **P, work=2, expected=1)
    assert values(two) == values(ok(task, "read")) == [X, Y]
    restored = ok(task, "rollback", actor="director", revision=1, expected=2)
    assert restored["current"] == 3 and values(restored) == values(one)
    assert ok(task, "list")["revisions"] == [0, 1, 2, 3]
    for i, expected in enumerate(([[0, 0, 0], [1.5, 0, 0]], values(one), values(two), values(one))):
        assert values(ok(task, "history", revision=i)) == expected
    assert call(task, "publish", **rival, work=1, expected=3)["error"] == "REVISION_CONFLICT"
    ok(task, "discard", **rival, work=1)
    assert call(task, "inspect", **rival)["error"] == "CLOSED"


def stress(task: str) -> None:
    start = time.monotonic()
    ok(task, "create")
    for i in range(5):
        owner = dict(actor="loop", session=f"S{i}")
        ok(task, "begin", **owner)
        xyz = [i / 8, 0, 0]
        ok(task, "edit", **owner, work=0, prim=A, translation=xyz)
        if not i:
            ok(task, "begin", **P)
            ok(task, "edit", **P, work=0, prim=B, translation=Y)
            with ThreadPoolExecutor(2) as pool:
                results = list(pool.map(lambda who: call(task, "publish", **who, work=1, expected=0), (owner, P)))
            assert {r["error"] for r in results} == {None, "REVISION_CONFLICT"}
            winner = next(r["output"] for r in results if r["ok"])
        else:
            winner = ok(task, "publish", **owner, work=1, expected=i)
        opened = ok(task, "read")
        assert opened["record"] == winner["record"] and opened["current"] == i + 1
        assert values(opened)[0] == xyz
    print(json.dumps(dict(rounds=5, seconds=time.monotonic()-start,
                          max_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)))


if __name__ == "__main__":
    task = sys.argv[1]
    independent(task)
    publish(task)
    stress(task + "-stress")
