"""Repeat the identical baked input with different libigl thread requests."""
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from identity import W, ROOT, digest

task, = sys.argv[1:]
assert re.fullmatch(r"job\.[A-Za-z0-9]{8}",task)
job = W/task
assert job.resolve()==job
manifest = json.loads((job/"manifest.json").read_text())
expected, = [a["sha256"] for a in manifest["artifacts"] if a["path"]=="mesh.txt"]
exe = W/"install/bin/geometry"
assert digest(exe)==manifest["components"]["geometry"]
assert (job/"quad.txt").read_text().split()==(
    "-0.75 -0.5 0.0 1.25 -0.5 0.0 1.25 0.5 0.0 -0.75 0.5 0.0 0 1 2 3".split())
with tempfile.TemporaryDirectory(dir=W) as temp:
    dest = Path(temp)/"out"
    for count in ("1","4","default"):
        env = dict(PATH="/usr/bin:/bin",LD_LIBRARY_PATH=str(ROOT/".lab/h/sdk/lib"))
        if count!="default":
            env["IGL_NUM_THREADS"]=count
        for _ in range(3):
            high = 0
            start = time.perf_counter()
            with (job/"quad.txt").open() as src, dest.open("wb") as output:
                with subprocess.Popen([exe,"bake"],cwd=temp,env=env,stdin=src,stdout=output) as proc:
                    while proc.poll() is None:
                        high = max(high,len(list(Path(f"/proc/{proc.pid}/task").iterdir())))
                        time.sleep(.0005)
                    assert proc.returncode==0
            elapsed = time.perf_counter()-start
            assert digest(dest)==expected
            print(count,"sampled peak threads",high,"process seconds",round(elapsed,6),expected)
