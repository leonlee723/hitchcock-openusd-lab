"""Run the CLI on a fresh workspace, recording every request and exit code."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

root = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True)
workspace = "p0-" + uuid.uuid4().hex[:12]
work = root / ".lab/dcc" / workspace


def run(args: list, raw: bytes = b"", expect: int = 0) -> bytes:
    print(args, raw.decode(), flush=True)
    p = subprocess.run(args, cwd=root, input=raw, stdout=subprocess.PIPE)
    print(p.stdout.decode(), "exit", p.returncode, flush=True)
    if p.returncode != expect:
        raise RuntimeError(args)
    return p.stdout


def call(key: str, params: dict, revision: str = "", expect: int = 0) -> dict:
    req = dict(request_id=uuid.uuid4().hex, workspace=workspace, version="1",
               capability_id=key, parameters=params)
    if revision:
        req.update(expected_revision=revision)
    return json.loads(run(["./hitchcock", "dcc"], json.dumps(req).encode(), expect))


def capture(label: str) -> None:
    shutil.copytree(work, out / label)
    stage = str(out / label / "work.usda")
    run(["bash", "scripts/unified/tool.sh", "usdchecker", stage])
    run(["bash", "scripts/unified/tool.sh", "usdrecord", "--abortOnError", "--renderer", "Storm",
         "--camera", "/World/Cameras/Top", "--imageWidth", "640", "--colorCorrectionMode",
         "sRGB", stage, str(out / (label + ".png"))])


call("runtime.check", {"runtime": "dcc-worker"})
call("capability.list", {"backend": "portable"})
call("capability.describe", {"id": "io.usd.mesh"})
call("scene.create_fixture", {}, "new")
initial = call("scene.inspect", {})["output"]
capture("before")
params = dict(prim="/World/Props/Tile", translation=[.55, 0, 0])
call("scene.apply_operations", params, initial["revision"])
assert call("scene.apply_operations", params, initial["revision"], 1)["error"] == "REVISION_CONFLICT"
assert call("scene.inspect", {})["output"]["translation"] == params["translation"]
capture("after")
assert (out / "before/fixture.usda").read_bytes() == (out / "after/fixture.usda").read_bytes()
