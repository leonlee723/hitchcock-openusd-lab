"""Time independent SDK Worker processes. No model credentials or saved sessions."""
import json
from pathlib import Path
import resource
import statistics
import subprocess
import time

root = Path(__file__).resolve().parents[2]
times = []
for i in range(30):
    start = time.perf_counter_ns()
    data = subprocess.check_output(["bash", root/"scripts/unified/worker.sh", "probe"],
                                   cwd=root, timeout=30)
    times.append((time.perf_counter_ns()-start)/1e6)
    proc = json.loads(data)
    if i == 0:
        first = proc
    assert proc == first
print(json.dumps(dict(build=first["build_id"], samples_ms=times, median_ms=statistics.median(times),
                      peak_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)))
