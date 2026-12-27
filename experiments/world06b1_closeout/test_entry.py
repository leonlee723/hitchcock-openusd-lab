"""Run only in a newly allocated lab with the official SDK and a fresh space."""

from pathlib import Path
import sys, os, json, subprocess, time
import pytest
from uuid import uuid4

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts/opendcc"))
from managed_world import Session, location, release, managed_store, Failure, key
from hitchcock.world import canonical


def apply(c, i, op):
    gesture = uuid4().hex
    plan = c.review(i, op, gesture)
    return c.confirm(plan["intent"], gesture)


lab = Path(os.environ["CLOSEOUT_LAB"])
name = lab.name
store = location(name)


def fresh():
    task = subprocess.check_output(
        [
            "bash",
            "experiments/render06r/sdk.sh",
            lab,
            "scripts/opendcc/managed_world.py",
            "provision",
            name,
            "Y",
        ],
        text=True,
    ).strip()
    return Session(task, store=store)


def test_paths():
    assert (release() / "host/bin/dcc_base.bin").is_file()
    for invalid in ("..", "../world-lab", "/tmp", ""):
        with pytest.raises(Failure):
            location(invalid)
    with pytest.raises(Failure):
        managed_store(location("absent" + uuid4().hex))
    with pytest.raises((Failure, FileNotFoundError)):
        Session("session" + uuid4().hex, store=store)


@pytest.mark.parametrize("change", ["expiry", "sdk"])
def test_grants(change):
    c = fresh()
    spec = c.spec
    if change == "expiry":
        spec["expires"] = time.time() - 1
    else:
        spec["identity"]["sdk"] = "other"
    grant = store / "grants" / c.task
    ticket = json.loads(grant.read_bytes())
    ticket["spec"] = key(spec)
    for path, data in [(grant, ticket), (c.root / f"project-{c.task}.json", spec)]:
        path.chmod(0o600)
        path.write_bytes(canonical(data))
        path.chmod(0o444)
    with pytest.raises(Failure) as err:
        c.inspect()
    assert err.value.code == ("REVIEW_REQUIRED" if change == "expiry" else "INTEGRITY")


def test_capacity_and_restore():
    c = fresh()
    path = c.spec["allowed"] + "/Boundary"
    op = dict(kind="create_box@1", target=path, size=[0.3, 0.4, 0.5], center=[0, 0, 0])
    for n in range(18):
        r = apply(
            c, n, op if not n else dict(kind="translate@1", target=path, center=[n / 20, 0, 0])
        )
        files = r["receipt"]["files"]
        assert len(files) == 5 + 2 * n
        print(
            n + 1,
            len(files),
            sum((c.dir / p).stat().st_size for p in files),
            (c.dir / "current.json").stat().st_size,
            flush=True,
        )
    before = (c.dir / "current.json").read_bytes()
    with pytest.raises(Failure) as e:
        apply(c, 18, dict(kind="translate@1", target=path, center=[2, 0, 0]))
    assert e.value.code == "RESOURCE_LIMIT" and before == (c.dir / "current.json").read_bytes()
    for i, reason, revision in [(18, "undo", 17), (19, "redo", 18)]:
        gesture = uuid4().hex
        plan = c.review(i, dict(restore=revision, reason=reason), gesture)
        assert plan["detail"]["scope"] == [
            c.spec["allowed"],
            json.loads(before)["history"][revision]["root"],
        ]
        c.confirm(plan["intent"], gesture)
    assert Session(c.task, store=store).inspect()["record"]["files"] == files
    (lab / (os.environ["RUN_LABEL"] + ".capacity")).write_text(c.task)
