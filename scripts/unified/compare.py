"""Collect JSON from completed comparison logs without hiding individual samples."""
import json
from pathlib import Path
import re
import statistics
import sys

folder = Path(sys.argv[1])
result = {}
for name in ("old", "new"):
    result[name] = {}
    for suffix in ("", "-16", "-40"):
        lines = (folder/(name+suffix+".log")).read_text().splitlines()
        metrics = [json.loads(s) for s in lines if s.startswith('{"')]
        assert len(metrics)==(1 if suffix else 2)
        timing, = [s for s in lines if s.startswith("wall=")]
        assert timing.endswith("exit=0")
        result[name][suffix.lstrip("-") or "stage"] = dict(metrics=metrics,process=timing)
for a,b in zip(result["old"]["stage"]["metrics"],result["new"]["stage"]["metrics"]):
    for key in ("prims","instances","meshes","points","triangles"):
        assert a[key]==b[key]
for size in ("16","40"):
    a,b = (result[k][size]["metrics"][0] for k in ("old","new"))
    for key in ("scene","resolution","prims","renderer","gl"):
        assert a[key]==b[key]
log = (folder/"geometry.log").read_text()
samples = list(map(float,re.findall(r"elapsed=([.0-9]+) cycles=240 ", log)))
assert len(samples)==6 and log.count("exit=0")==6
result["geometry"] = dict(seconds=samples, median=statistics.median(samples[1:]),
                          process=re.findall(r"sample=.*", log))
print(json.dumps(result,indent=2))
