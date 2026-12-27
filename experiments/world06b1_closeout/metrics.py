"""Independent readback of projected selected/unselected front faces and UI intervals."""

import sys, json, hashlib
from pathlib import Path
from PIL import Image
import numpy as np


def stats(values):
    return dict(
        zip(("p50", "p95", "max"), np.percentile(np.array(values) * 1000, [50, 95, 100]).tolist())
    )


d = Path(sys.argv[1])
done = json.loads((d / "done.json").read_bytes())
reopen = json.loads((d.parent / (d.name + "-reopen") / "done.json").read_bytes())
assert done["revision"] == reopen["revision"] == 9 and done["pid"] != reopen["pid"]
records = [json.loads(x) for x in (d / "events.jsonl").read_text().splitlines()]


def events(kind):
    return [x for x in records if x["event"] == kind]


assert {e["pid"] for e in records} == {done["pid"]}
h = stats(np.diff(done["heart"]))
assert h["max"] < 1000, h
req = events("request")
calls = {x["msg"]["id"]: x for x in req}
assert len(calls) == len(events("worker")) == len(events("reply"))
times = {}
for r in events("reply"):
    q = calls[r["id"]]
    times.setdefault(q["msg"]["action"], []).append(r["t"] - q["t"])
assert len(times["confirm"]) == 8
assert len(events("drag")) == 3
for e in events("drag"):
    drag = e["drag"]
    assert len(drag["updates"]) >= 100 and e["edited"]
    assert not any(drag["t"] <= x["t"] < e["t"] for x in req)
assert [e["drag"]["cancel"] for e in events("drag")] == [True, False, False]
assert events("injection")[0]["other"] == events("retained")[0]["other"]
assert "foreign" in events("retained")[0]["session"]
ops = [q["msg"]["op"] for q in req if q["msg"]["action"] == "plan"]
bounds = {}
for f in events("frame"):
    path = d / (f["name"] + ".png")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == f["sha"]
    pixels = np.asarray(Image.open(path).convert("RGB"))
    height, w = pixels.shape[:2]
    row = pixels[height // 2 + 28]
    green = (row[:, 0] > 170) & (row[:, 1] > 190) & (row[:, 2] > 120)
    blue = (row[:, 0] > 95) & (row[:, 1] > 155) & (row[:, 2] > 220)
    union = green | blue
    mask = np.zeros_like(union)
    for op in ops[:2]:
        target = op["target"]
        item = f["state"].get(target)
        if not item or item["value"] == "invisible":
            continue
        size = op["size"]
        x = item["xyz"][0]
        depth = size[2 if target.startswith("/Assembly") else 1]
        scale = w * 45 / (27 * (8 - depth / 2))
        a, b = [w / 2 + scale * (x + sign * size[0] / 2) for sign in (-1, 1)]
        xs = np.where(
            (green if target in f["selection"] else blue)
            & (np.arange(w) > a - 12)
            & (np.arange(w) < b + 12)
        )[0]
        assert len(xs) > 0, (f["name"], target, a, b)
        delta = max(abs(xs.min() - a), abs(xs.max() - b))
        assert delta < 5, (f["name"], target, delta, xs.min(), xs.max(), a, b)
        mask[max(0, int(a) - 5) : int(b) + 6] = True
        bounds[f["name"] + target] = float(delta)
    assert (union & ~mask).sum() < 5, f["name"]
assert (d / "preview-4-False.png").read_bytes() != (d / "r5.png").read_bytes()
print(
    json.dumps(
        dict(
            pid=done["pid"],
            reopen=reopen["pid"],
            heartbeat=h,
            workers=len(calls),
            boundsErrorPx=bounds,
            attach=stats([r["elapsed"] for r in events("attach")]),
            requests={k: stats(v) for k, v in times.items()},
        )
    )
)
