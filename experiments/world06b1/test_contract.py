"""Managed-specific input, identity and fault cases through the real gateway."""

from uuid import uuid4
from pathlib import Path
import subprocess, json, time
from dataclasses import asdict
from test_managed import new, create, pin, reject
from hitchcock.world import InvocationContext, identity, canonical, ROOT
from hitchcock.gateway import dispatch


def test_boundary():
    c = new()
    original = pin(c)
    op = create(c)
    for invalid in [
        dict(size=[True, 1, 1]),
        dict(center=[None, 0, 0]),
        dict(units="cm"),
        dict(size=[float("inf"), 0, 0]),
        dict(kind="run_plugin"),
        dict(target="../../a"),
        dict(kind="render"),
    ]:
        q = dict(
            version="3",
            capability_id="world.plan_patch",
            workspace=c.task,
            request_id=uuid4().hex,
            context=asdict(
                InvocationContext(c.task, 0, c.actor, time.time() + 30, False, identity())
            ),
            parameters=dict(ops=[op | invalid]),
        )
        assert not dispatch(json.dumps(q).encode(), c.root)["ok"]
    q["parameters"] = dict(ops=[op])
    for field in identity():
        q["context"]["identity"] = identity() | {field: "forged"}
        assert not dispatch(canonical(q), c.root)["ok"]
    q["context"]["identity"] = identity()
    q["context"]["deadline"] = 1
    assert dispatch(canonical(q), c.root)["error"] == "TIMEOUT"
    assert original == pin(c)


def test_foreign_root():
    c = new()
    original = pin(c)
    assert reject(c.call, "inspect", 0, rid="../bad") == "BAD_PATH"
    c.actor = "another"
    assert reject(c.inspect) == "REVIEW_REQUIRED"
    assert pin(c) == original


def test_legacy_bypass():
    c = new()
    original = pin(c)
    tool = Path(__file__).with_name("preflight.py")
    for scene, mode in [(c.dir / "entry.usda", "legacy"), (ROOT / "README.md", "manual")]:
        result = subprocess.run(
            [ROOT / ".venv/bin/python", "-B", tool, scene, ROOT.parent / "reject", mode],
            cwd=ROOT,
            check=False,
            capture_output=True,
        )
        assert result.returncode != 0 and b"Failure" in result.stderr
    assert pin(c) == original
