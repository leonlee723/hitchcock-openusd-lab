"""Separate explicit synthetic model. Never promote the World mass proposal."""

from pathlib import Path
import sys
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "experiments/physical06a"))
from contract import read, valid, moment, write, key
from genesis_adapter import Genesis

assets = read(Path(sys.argv[1]) / "assets.json")
source = assets["samples"]["coupon"]["parts"]["Support"]
m = read(root / "reports/phase-0-6a/world/A.json")["model"]
size = (np.array(source["extent"][1]) - source["extent"][0]).tolist()
assert size == [0.5, 0.25, 0.125]
m["dt"] = 1 / 240
m["objects"][1].update(size=size, mass=2.0, inertia=moment(size, 2.0), pos=[-1.0, 0.0, 2.0])
m["objects"][2]["pos"] = [1.0, 0.0, 2.0]
valid(m)
write(
    "model.json",
    dict(
        model=m,
        revision=key(m),
        geometry=source["hash"],
        scope="synthetic free fall only, explicit fixture mass and friction",
    ),
)
solver = Genesis(m, "cpu")
a = solver.observe()
solver.advance([0.0, 0.0])
b = solver.observe()
write(
    "step.json",
    dict(before=a.tolist(), after=b.tolist(), info=solver.info, geometry=source["hash"]),
)
assert (
    np.isfinite(b).all()
    and abs(b[0, 9] + 9.81 * m["dt"]) < 1e-5
    and abs(solver.info["body_mass"][0] - 2) < 1e-5
)
print("velocity", b[0, 9])
