"""BX1: use only the measured local width as an ordinary authoring input."""

import json
from pathlib import Path
import struct
import subprocess
import sys

from client import invoke, ops, plan
from hitchcock.sdk_identity import digest
from hitchcock.world import ROOT

base = Path(sys.argv[1]).resolve()
archive = Path(sys.argv[2]).resolve()
assert base.name.startswith("phase06b.") and base.parent.name == ".lab"
lab = archive / ".lab/compute05"
job = base / "comparison"
job.mkdir()
scene = lab / "run.vhcwc2lu/r1.usda"
libs = [
    lab / "sdk/lib",
    lab / "install/lib",
    archive / ".lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib",
]
evidence = {"scene": digest(scene)}
for kind in ("plain", "graph"):
    d = job / kind
    d.mkdir()
    exe = lab / "install/bin" / kind
    cmd = [exe, "steps", scene, lab / "install/lib/schema"]
    with (d / "call.log").open("wb") as log:
        subprocess.run(
            cmd,
            cwd=d,
            env=dict(
                PATH="/usr/bin:/bin",
                HOME=str(d),
                TMPDIR=str(d),
                LD_LIBRARY_PATH=":".join(map(str, libs)),
                PXR_WORK_THREAD_LIMIT="4",
            ),
            stdout=log,
            check=True,
            timeout=20,
        )
    maps = (d / "loaded.maps").read_text()
    assert "libkernel05.so" in maps and "/.lab/h/sdk/" not in maps
    assert ("libusd_execUsd.so" in maps) == (kind == "graph")
    evidence[kind] = dict(
        sha256=digest(exe), cmd=list(map(str, cmd)), rc=0, maps=digest(d / "loaded.maps")
    )
files = sorted((job / "graph").glob("S?-?.bin"))
assert len(files) == 18 and all(digest(p) == digest(job / "plain" / p.name) for p in files)
sample = job / "graph/S0-B.bin"
data = sample.read_bytes()
count, _ = struct.unpack_from("<ii", data)
xs = [v[0] for v in struct.iter_unpack("<fff", data[8 : 8 + 12 * count])]
width = max(xs) - min(xs)
assert width == 1.0
projects = job / "world"
subprocess.run(
    [
        "bash",
        ROOT / "experiments/render06r/sdk.sh",
        base,
        Path(__file__).with_name("fixtures.py"),
        projects,
    ],
    cwd=ROOT,
    check=True,
)
initial = invoke(projects, "rack", "world.inspect")
approval = plan(projects, "rack", initial, ops(initial, width)[:1])
published = invoke(projects, "rack", "world.publish_patch", 0, **approval)
assert invoke(projects, "rack", "world.inspect")["stage"] == published["stage"]
evidence.update(widthM=width, files=len(files), source=digest(sample), receipt=published["receipt"])
print(json.dumps(evidence, indent=2))
