"""Exercise the bounded observation/action and render consumers with actual receipts."""

from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import pytest
from client import read
from hitchcock.world_state import Signal, legacy, ExecutionReceipt
from hitchcock.protocol import Failure
from hitchcock.world import ROOT

sys.path.insert(0, str(ROOT / "experiments/render06r1"))
from lease import lease, gpu


@pytest.fixture(scope="session")
def evidence():
    archive = Path(os.environ["EVIDENCE_ROOT"]).resolve()
    index = read(ROOT / "reports/phase-0-6r-1/local-files.json")
    state, render, out = legacy(archive, index)
    state.check(state)
    record = dict(state=asdict(state), render=asdict(render))
    print(json.dumps(record))
    return state, render, out


@pytest.mark.parametrize(
    "feature",
    [
        "nativeMaterialX",
        "sRGB",
        "metricDepth",
        "motionBlur",
        "instanceId",
        "gpuSharing",
        "concurrency",
        "customScene",
        "unknown",
    ],
)
def test_features(evidence, feature):
    _, job, out = evidence
    with pytest.raises(Failure, match="unsupported"):
        replace(job, feature=feature).check(job, out)


def test_identity(evidence):
    state, job, out = evidence
    for diff in [
        dict(actual_device="OPTIX"),
        dict(device="CUDA"),
        dict(requested="unknown"),
        dict(published=True),
        dict(status="CANCELLED"),
        dict(status="TIMEOUT"),
        dict(status="ORPHAN"),
        dict(build="wrong"),
        dict(profile="self-certified"),
        dict(time=0),
        dict(snapshot=replace(job.snapshot, closure="")),
    ]:
        with pytest.raises(Failure):
            replace(job, **diff).check(job, out)
    for diff in [dict(step=99), dict(sha256="old"), dict(run="other"), dict(seconds=0)]:
        with pytest.raises(Failure):
            replace(state, **diff).check(state)
    assert not state.bake(state.request.snapshot.entities[0], [0, 0, 0], [1, 1, 1])["publish"]


def test_corrupt(evidence, tmp_path):
    _, job, out = evidence
    job.check(job, out)
    artifact = job.artifact
    for diff in [
        dict(path="../color.bin"),
        dict(size=2**40),
        dict(dtype="uint8"),
        dict(shape=(1, 2)),
        dict(sha256="bad"),
    ]:
        with pytest.raises(Failure):
            replace(artifact, **diff).validate(out)
    target = tmp_path / artifact.path
    with pytest.raises(Failure):
        artifact.validate(tmp_path)
    target.write_bytes(b"partial")
    with pytest.raises(Failure):
        artifact.validate(tmp_path)
    shutil.copyfile(out / artifact.path, target)
    with target.open("r+b") as f:
        f.write(b"bad!")
    with pytest.raises(Failure):
        artifact.validate(tmp_path)


def test_actions(evidence):
    s, _, _ = evidence
    action = Signal(
        "action",
        s.request.snapshot.entities[0],
        "force",
        s.request.snapshot.revision,
        s.step,
        s.seconds,
        s.seconds + 0.5,
        s.request.frame,
        "N",
        "float32",
        (3,),
        (1.0, 0.0, 0.0),
    )
    assert not action.validate(s, s.seconds)["executed"]
    assert (
        replace(action, kind="observation", channel="pose.xyz", units="m").validate(s, s.seconds)[
            "step"
        ]
        == 80
    )
    for diff in [
        dict(entity="other"),
        dict(step=3),
        dict(revision="stale"),
        dict(time=0),
        dict(values=(11.0, 0.0, 0.0)),
        dict(values=(float("nan"), 0.0, 0.0)),
        dict(expires=0),
        dict(channel="depth"),
        dict(shape=(4,)),
        dict(frame="Y-up"),
        dict(profile="production"),
    ]:
        with pytest.raises(Failure):
            replace(action, **diff).validate(s, s.seconds)


@pytest.mark.parametrize("mode", ["cancel", "timeout", "lost"])
def test_lifecycle(tmp_path, mode):
    # Only the test child is interrupted. It cannot change the persistent stage.
    with lease(tmp_path, mode):
        deadline = time.time() + (0.05 if mode == "timeout" else 60)
        args = ["import time;time.sleep(10)" if mode != "lost" else "raise SystemExit(7)"]
        child = subprocess.Popen([sys.executable, "-B", "-c", *args], cwd=tmp_path)
        if mode == "cancel":
            (tmp_path / "cancel").touch()
            if (tmp_path / "cancel").exists():
                child.terminate()
        if mode == "timeout":
            with pytest.raises(subprocess.TimeoutExpired):
                child.wait(0.08)
            child.kill()
        rc = child.wait(timeout=3)
        assert rc != 0
        assert not (tmp_path / "complete.json").exists()
    trace = [json.loads(r) for r in (tmp_path / "lease.jsonl").read_text().splitlines()]
    assert [i["state"] for i in trace] == ["REQUEST", "ACQUIRED", "RELEASED"]
    assert trace[1]["uuid"] == gpu()["uuid"]

    receipt = ExecutionReceipt(
        mode,
        "fixture-child",
        trace[-1]["uuid"],
        8192,
        deadline,
        mode == "cancel",
        dict(cancel="CANCELLED", timeout="TIMEOUT", lost="FAILED")[mode],
        rc,
        True,
        None,
    )
    assert not receipt.validate(trace)
    with pytest.raises(Failure):
        replace(receipt, released=False).validate(trace)
    with pytest.raises(Failure):
        replace(receipt, status="COMPLETE").validate(trace)
