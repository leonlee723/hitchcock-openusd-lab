"""No model calls. Replay an archived P5 program against the actual trusted pxr host."""
import asyncio
import json
import subprocess

import pytest

from src.hitchcock import desk
from src.hitchcock.agents import configured
from src.hitchcock.protocol import Failure
from src.hitchcock.runtime import ROOT, RuntimeManager

SAMPLE = ROOT / "reports/v0.3/phase5/prop"
HOST = ROOT / ".lab/h/sdk/lib/python3.12/site-packages/pxr"
usd = pytest.mark.skipif(not HOST.exists(), reason="requires unified OpenUSD SDK")


@pytest.mark.parametrize("text", ["{}", "[]", "desk", '{"width":true,"depth":0.7,"height":0.76}',
                                  '{"width":NaN,"depth":0.7,"height":0.76}'])
def test_reject_bad_plan(text):
    with pytest.raises(Failure) as exc:
        desk.dimensions(text)
    assert exc.value.code == "INVALID_BRIEF"


def test_scope_and_preservation(tmp_path):
    registry = configured(RuntimeManager(tmp_path))
    assert registry.info("prop")["kind"] == "internal" and not registry.info("prop")["loaded"]
    registry.authorize("openhands", "prop")
    registry.authorize("prop", "director")
    with pytest.raises(Failure):
        registry.authorize("openhands", "director")
    directory = tmp_path / "tasks" / "existing"
    directory.mkdir(parents=True)
    (directory / "desk.usda").write_text("keep")
    for agent in ("prop", "director"):
        with pytest.raises(Failure) as exc:
            asyncio.run(registry.invoke(agent, "desk", task_id="existing", caller="cli"))
        assert exc.value.code == "TASK_EXISTS"
    assert (directory / "desk.usda").read_text() == "keep"


@usd
def test_reject_malformed_asset(tmp_path):
    registry = configured(RuntimeManager(tmp_path))
    directory = tmp_path / "tasks" / "bad"
    directory.mkdir(parents=True)
    (directory / "desk.json").write_bytes((SAMPLE / "desk.json").read_bytes())
    scene = (SAMPLE / "desk.usda").read_text().replace("metersPerUnit = 1", "metersPerUnit = 0.01")
    scene = scene.replace("UsdPreviewSurface", "InvalidShader").replace('Cube "FL"', 'Cube "Other"')
    (directory / "desk.usda").write_text(scene)
    with pytest.raises(Failure) as exc:
        asyncio.run(registry.invocation.invoke("usd.validate", {"case": "desk"}, task_id="bad"))
    assert exc.value.code == "USD_VALIDATION_FAILED"
    report = json.loads((directory / "desk.validation.json").read_text())
    assert {"metersPerUnit", "geometry", "/Desk/Top.shader"} <= {error["path"] for error in report["errors"]}


@usd
def test_prop_repair_and_rebuild():
    if not (ROOT / ".lab/p1/envs/core/bin/python").exists():
        pytest.skip("requires Core bootstrap")
    subprocess.run([ROOT / "hitchcock", "runtime", "run", "core", "experiments/desk/loop_replay.py"],
                   cwd=ROOT, timeout=60, check=True)


def test_job_cannot_publish_or_validate_before_build(tmp_path):
    registry = configured(RuntimeManager(tmp_path))
    job = desk.DeskJob(registry, tmp_path, "early", "desk", lambda *_: None)
    with pytest.raises(Failure) as exc:
        job.publish()
    assert exc.value.code == "INCOMPLETE_ASSET"
    with pytest.raises(Failure) as exc:
        asyncio.run(job.usd("usd.validate", "desk"))
    assert exc.value.code == "MISSING_GENERATOR"
    assert not (tmp_path / "manifest.json").exists()
