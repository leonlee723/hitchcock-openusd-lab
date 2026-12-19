"""Summarize 18 independent Storm process runs by desk and size."""
import json
from pathlib import Path
from statistics import median, mean
from math import ceil

root = Path("reports/phase00/t01/timing")
rows = []
for file in sorted(root.glob("*-*/timing.json")):
    r = json.loads(file.read_text())
    run, size, trial = file.parent.name.split("-")
    r.update(run=run, size=size, trial=trial)
    assert len(r["samples_ms"]) == 480 and r["plugin"] == "HdStormRendererPlugin"
    assert "RTX 3080" in r["renderer"]
    assert (file.parent/"view0.png").read_bytes() != (file.parent/"view30.png").read_bytes()
    rows.append(r)
assert len(rows) == 18
for label in ("all", "default", "combined", "1", "2", "3"):
    selected = [r for r in rows if label in ("all", r["size"], r["run"])]
    samples = sorted(x for r in selected for x in r["samples_ms"])
    print(label, "frames", len(samples), "mean/median/p95/max ms",
          *(round(x,3) for x in (mean(samples), median(samples),
            samples[ceil(.95*len(samples))-1], max(samples))),
          "over24budget",sum(x > 1000/24 for x in samples),
          "median fps", round(median(r["fps"] for r in selected),1),
          "median init-to-first / draw ms",
          *(round(median(r[k] for r in selected),2) for k in ("init_to_first_ms","first_draw_ms")))
exports = [float(p.read_text()) for p in root.glob("*-*/seconds")]
assert len(exports)==9
print("usdrecord seconds min/median/max",min(exports), median(exports),max(exports))
