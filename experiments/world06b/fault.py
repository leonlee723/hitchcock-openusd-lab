"""Run in a disposable native process only. Inject a process exit at the pointer boundary."""

import os
import sys
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "src"))
from hitchcock.sdk_identity import SDK, LOCK, probe

sys.path.insert(0, str(SDK / LOCK["python_path"]))
probe()
from hitchcock.dcc.authoring import execute, Project
from hitchcock.dcc.world_usd import verify_patch, open_stage
from hitchcock.protocol import Failure

mode = sys.argv[1]
request = json.load(sys.stdin)
d = Path.cwd() / request["workspace"]
assert "phase06b." in str(d) and (d / "current.json").is_file()
if mode == "coverage":
    manifest = json.loads((d / (request["parameters"]["manifest"] + ".json")).read_bytes())
    old = open_stage(d, "entry.usda")[0]
    new = open_stage(d, manifest["root"])[0]
    new.SetEditTarget(new.GetSessionLayer())
    new.GetAttributeAtPath(manifest["ops"][0]["target"] + "/Collider.xformOp:scale").Set((9, 9, 9))
    try:
        verify_patch(old, new, manifest)
    except Failure as e:
        print(e.code)
        sys.exit(0 if e.code == "INVALID_COVERAGE" else 3)
    sys.exit(4)


def stop(event, args):
    if event == "os.rename" and str(args[1]).endswith("/current.json"):
        os._exit(91)


def trace(frame, event, arg):
    if event == "return" and frame.f_code == Project.commit.__code__:
        os._exit(92)
    return trace


if mode == "before":
    sys.addaudithook(stop)
if mode == "after":
    sys.settrace(trace)
execute(request)
raise AssertionError("expected interruption")
