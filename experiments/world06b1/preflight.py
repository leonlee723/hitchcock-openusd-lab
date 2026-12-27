"""Check the managed root before native host startup. Legacy fixture never takes an input USD."""

from pathlib import Path
import sys
from client_cli import Session
from hitchcock.sdk_identity import ROOT
from hitchcock.protocol import require

scene = Path(sys.argv[1])
out = Path(sys.argv[2])
mode = sys.argv[3]
require(
    ROOT.parent.name.startswith("phase06b1.")
    and out.parent == ROOT.parent
    and not out.exists()
    and out.resolve() == out,
    "BAD_PATH",
)
if mode == "legacy":
    require(scene == out.parent / "legacy-test.usda" and not scene.exists(), "BAD_SCOPE")
    with scene.open("x") as f:
        f.write('#usda 1.0\n( upAxis = "Y" )\n')
else:
    require(
        mode in ("manual", "full", "reopen", "limit", "denials") and scene.resolve() == scene,
        "BAD_SCOPE",
    )
    c = Session(scene.parent.name)
    v = c.inspect()
    require(scene == c.dir / v["record"]["root"] and v["writable"], "BAD_SCOPE")
