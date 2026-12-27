"""Rebuild two isolated projects and inspect each active pointer from a fresh viewer."""

import json
import sys
import time
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from client import ops, read, approve
from hitchcock.world import (
    ROOT,
    identity,
    canonical,
    InvocationContext,
    asdict,
    uuid4,
    key,
    refresh_policy,
)
from hitchcock.gateway import dispatch
from hitchcock.protocol import Failure
from hitchcock.sdk_identity import digest

sys.path.insert(0, str(ROOT / "experiments/render06r1"))
from lease import lease, gpu

HERE = Path(__file__).resolve().parent
base = Path(sys.argv[1]).resolve()
scale = float(sys.argv[2])
work = Path(tempfile.mkdtemp(dir=base, prefix="run."))
print(work, flush=True)
for part in ("home", "tmp"):
    (work / part).mkdir()
root = work / "projects"
subprocess.run(
    ["bash", ROOT / "experiments/render06r/sdk.sh", work, HERE / "fixtures.py", root],
    cwd=ROOT,
    check=True,
)


def call(task, name, expected=-1, **params):
    ctx = InvocationContext(task, expected, "fixture-reviewer", time.time() + 30, False, identity())
    req = dict(
        version="3",
        request_id=uuid4().hex,
        workspace=task,
        capability_id="world." + name,
        context=asdict(ctx),
        parameters=params,
    )
    result = dispatch(canonical(req), root)
    with (work / "trace.jsonl").open("ab") as f:
        f.write(canonical(dict(request=req, result=result)) + b"\n")
    if not result["ok"]:
        raise Failure(result["error"], name)
    return result["output"]


def show(task, view, phase, width):
    assert refresh_policy(False) == "NEW_PROCESS_ONLY"
    out = work / (task + "-" + phase)
    stage = view["stage"]
    scene = root / task / stage["root"]
    start = time.monotonic()
    samples = []
    with lease(work, out.name), out.with_suffix(".log").open("wb") as log:
        proc = subprocess.Popen(["bash", HERE / "viewport.sh", scene, out], stdout=log, stderr=log)
        while proc.poll() is None:
            samples.append(gpu())
            time.sleep(0.4)
        assert proc.returncode == 0, out
    result = read(out / "viewport.json")
    assert result["revision"] == view["revision"] and result["layers"] == stage["dependencies"]
    assert result["rate"] == stage["metadata"]["timeCodesPerSecond"]["value"]
    assert result["axis"] == stage["metadata"]["upAxis"]["value"]
    if result["axis"] == "Z":
        assert (
            result["variant"] == {"finish": "dark"}
            and not stage["metadata"]["defaultPrim"]["authored"]
        )
    img = np.asarray(Image.open(out / "frame.png").convert("RGB"), dtype=float)
    widths = []
    for i, (path, item) in enumerate(stage["items"].items()):
        v = result["items"][path]
        assert v["extent"] == item["extent"] and v["mass"] == item["mass"]
        assert "keep" in item["labels"]["semantics:labels:legacy"]
        x0 = i * 480
        half = img[:, x0 : x0 + 480]
        # Isolate the lit front face. Dark side faces can have blue-red > 40.
        ys, xs = np.where((half[:, :, 2] > half[:, :, 0] + 80) & (half[:, :, 2] > 140))
        # Separately measure the whole silhouette at the equator against the background.
        edge = np.flatnonzero(np.abs(half[270] - img[270, 0]).max(axis=1) > 8) + x0
        projected = [
            480 + 960 * 45 / 27 * (-0.95 + 1.9 * i + dx) / depth
            for dx in (-width / 2, width / 2)
            for depth in (7.7, 8.3)
        ]
        assert abs(edge.min() - min(projected)) < 5 and abs(edge.max() - max(projected)) < 5
        # Front face is 0.3 m closer than the origin. Allow 5 px raster/edge error.
        pixels = 960 * 45 / 27 / 7.7
        expected = 480 + (-0.95 + 1.9 * i) * pixels
        assert abs((xs.min() + xs.max()) / 2 + x0 - expected) < 5
        actual = float(xs.max() - xs.min() + 1)
        assert abs(actual - width * pixels) < 5 and abs(ys.max() - ys.min() + 1 - 0.9 * pixels) < 5
        assert abs((v["extent"][1][0] - v["extent"][0][0]) * result["unit"] - width) < 1e-5
        widths.append(actual)
    rec = dict(
        task=task,
        phase=phase,
        revision=view["revision"],
        width=width,
        pixels=widths,
        frame=result["frame"],
        wall=time.monotonic() - start,
        pid=result["pid"],
        uuid=samples[0]["uuid"],
        peakBoardMiB=max(s["total"] - s["free"] for s in samples),
        minFree=min(s["free"] for s in samples),
    )
    assert rec["peakBoardMiB"] <= 8192 and rec["minFree"] >= 2048
    print(rec, flush=True)
    return rec


results = []
for task in ("rack", "container"):
    v = call(task, "inspect")
    original = v["stage"]["dependencies"]
    assert v["revision"] == 0 and v["writable"]
    previous = None
    for i, width in enumerate((1.1 * scale, 1.55 * scale)):
        planned = call(task, "plan_patch", i, ops=ops(v, width, "both" if i else True))
        args = dict(manifest=planned["manifest"])
        report = call(task, "review_patch", i, **args)
        assert report["review"] == planned["review"] and report["changes"]
        assert report["V1"] == "PASS" and report["V2"] == report["V3"] == "NOT_RUN"
        if not i:
            assert report["evidence"][1]["kind"] == "UNKNOWN"
        ticket = approve(root, task, v, args, report["review"], report["scope"])
        published = call(task, "publish_patch", i, **ticket)
        v = call(task, "inspect")
        assert v["stage"] == published["stage"] and v["pid"] != published["pid"]
        assert [o["mass"] for o in v["stage"]["items"].values()] == [2.0, 3.0 if i else None]
        results.append(show(task, v, "after" if i else "before", width))
        if not i:
            previous = v
    pointer = root / task / "current.json"
    pin = digest(pointer)
    try:
        call(task, "publish_patch", 1, **ticket)
    except Failure as exc:
        assert exc.code == "CONFLICT"
    else:
        raise AssertionError("accepted stale ticket")
    assert digest(pointer) == pin
    args = approve(
        root,
        task,
        v,
        dict(restore=1, reason="review"),
        key(previous["record"]),
        read(root / ("project-" + task + ".json"))["targets"],
    )
    call(task, "rollback_revision", 2, **args)
    restored = call(task, "inspect")
    assert restored["revision"] == 3 and restored["stage"] == dict(previous["stage"], revision=3)
    results.append(show(task, restored, "rollback", 1.1 * scale))
    assert results[-1]["pixels"] == results[-3]["pixels"] != results[-2]["pixels"]
    assert all(digest(root / task / f) == h for f, h in original.items())
(work / "summary.json").write_text(json.dumps(results, indent=2))
