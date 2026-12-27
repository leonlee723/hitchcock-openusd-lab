import json, subprocess, fcntl
from pathlib import Path
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
import pytest
from client_cli import Session, apply
from hitchcock.world import ROOT, canonical, key
from hitchcock.protocol import Failure
from hitchcock.managed_client import read


def new(axis="Y"):
    task = subprocess.check_output(
        [
            "bash",
            "experiments/render06r/sdk.sh",
            ROOT.parent,
            Path(__file__).with_name("provision.py"),
            axis,
        ],
        text=True,
        cwd=ROOT,
    ).strip()
    return Session(task)


def create(c):
    return dict(
        kind="create_box@1",
        size=[1, 0.6, 0.5],
        center=[0, 0, 0],
        target=c.spec["allowed"] + "/Panel",
    )


def move(c, x):
    return dict(kind="translate@1", center=[x, 0, 0], target=create(c)["target"])


def pin(c):
    return (c.dir / "current.json").read_bytes()


def reject(fn, *a, **kw):
    with pytest.raises(Failure) as exc:
        fn(*a, **kw)
    return exc.value.code


def test_capacity():
    c = new("Z")
    for i in range(24):
        old = pin(c)
        try:
            r = apply(c, i, move(c, i / 20) if i else create(c))
        except Failure as e:
            assert i >= 10 and e.code in ("RESOURCE_LIMIT", "PROJECT_FULL") and old == pin(c)
            print("limit", e.code, i)
            break
        print("capacity", i + 1, len(r["receipt"]["files"]), len(pin(c)), flush=True)
    else:
        pytest.fail("unbounded")
    assert apply(c, i, dict(restore=i - 1, reason="undo"))["revision"] == i + 1
    assert apply(c, i + 1, dict(restore=i, reason="redo"))["revision"] == i + 2
    assert Session(c.task).inspect()["record"]["files"] == r["receipt"]["files"]


def test_session():
    c = new()
    old = pin(c)
    assert reject(Session, "../foreign") == "BAD_SCOPE"
    assert reject(Session, "session" + "a" * 32) == "BAD_PATH"
    c.actor = "admin"
    assert reject(c.inspect) == "REVIEW_REQUIRED"
    c.actor = c.spec["reviewer"]
    for op in [
        create(c) | {"target": "/Bad/Escape"},
        create(c) | {"target": c.spec["targets"][0]},
        create(c) | {"size": [0, 1, 1]},
        dict(kind="visibility@1", target=create(c)["target"], value="mass"),
        create(c) | dict(raw="evil"),
    ]:
        reject(c.review, 0, op, uuid4().hex)
    assert pin(c) == old


def test_cas():
    c = new()
    a, b = uuid4().hex, uuid4().hex
    x = c.review(0, create(c), a)
    y = c.review(0, create(c), b)
    assert reject(c.confirm, x["intent"], b) == "STALE_APPROVAL"

    def commit(plan, g):
        try:
            return c.confirm(plan["intent"], g)["revision"]
        except Failure as e:
            return e.code

    with ThreadPoolExecutor(2) as pool:
        assert set(pool.map(commit, [x, y], [a, b])) == {1, "CONFLICT"}
    old = pin(c)
    assert reject(c.confirm, x["intent"], a) == "CONFLICT"
    assert pin(c) == old


@pytest.mark.parametrize("change", ["symlink", "hardlink", "closure", "lock", "stale", "receipt"])
def test_denials(change):
    c = new()
    apply(c, 0, create(c))
    gesture = uuid4().hex
    plan = c.review(1, dict(restore=0, reason="undo"), gesture)
    p = c.dir / "component.usda"
    before = pin(c)

    def commit():
        return c.confirm(plan["intent"], gesture)

    if change == "lock":
        import os

        fd = os.open(c.dir, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            assert reject(commit) == "CONFLICT"
        finally:
            os.close(fd)
    elif change == "receipt":
        rec = json.loads(before)
        rec["history"][1]["request"] = "fake"
        p = c.dir / "current.json"
        p.chmod(0o600)
        p.write_bytes(canonical(rec))
        p.chmod(0o444)
        assert reject(commit) == "INTEGRITY"
        p.chmod(0o600)
        p.write_bytes(before)
        p.chmod(0o444)
    elif change == "stale":
        path = c.root / ("intent-" + plan["intent"] + ".json")
        obj = read(path)
        obj["expires"] = 1
        path = c.root / ("intent-" + key(obj) + ".json")
        path.write_bytes(canonical(obj))
        path.chmod(0o444)
        assert reject(c.confirm, key(obj), gesture) == "STALE_APPROVAL"
    else:
        backup = p.with_suffix(".safe")
        p.rename(backup)
        if change == "symlink":
            p.symlink_to(backup)
        if change == "hardlink":
            p.hardlink_to(backup)
        if change == "closure":
            p.write_bytes(backup.read_bytes() + b"\n")
            p.chmod(0o444)
        assert reject(commit) in ("BAD_PATH", "INTEGRITY")
        p.rename(p.with_suffix(".rejected"))
        backup.rename(p)
    assert before == pin(c)
