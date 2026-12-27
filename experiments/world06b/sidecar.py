"""BX2: reuse only the previously confirmed visual profiles, outside the World host."""

import json
from pathlib import Path
import sys

repo = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo / "experiments/render06r1_closeout"))
from smoke import render
from capability_guard import JOB, load, REPORT
from lease import gpu

out = Path(sys.argv[1]).resolve()
assert out.parent.name.startswith("phase06b.") and out.parent.parent == JOB.parent.parent
out.mkdir()
assert gpu()["uuid"] == load(REPORT + "gpu-resource-inventory.json")["device"]["uuid"]
rows = [render(out, device, "adapt") for device in ("CPU", "CUDA", "OPTIX")]
rows.append(render(out, "CPU", "physics"))
print(json.dumps(rows, indent=2))
