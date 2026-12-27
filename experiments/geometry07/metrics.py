"""Compare actual frame pixels with perspective envelopes, including the foreground rounded edge."""

import json, sys
from pathlib import Path
from PIL import Image
import numpy as np


def stats(x):
    return np.percentile(np.array(x) * 1000, [50, 95, 100]).tolist()


def bounds(mask):
    y, x = np.nonzero(mask)
    assert len(x) > 50
    return np.array([x.min(), y.min(), x.max(), y.max()], int)


def window(d):
    done = json.loads((d / "done.json").read_text())
    other = json.loads((d.parent / (d.name + "-reopen") / "done.json").read_text())
    assert done["revision"] == other["revision"] == 8 and done["pid"] != other["pid"]
    events = [json.loads(x) for x in (d / "events.jsonl").read_text().splitlines()]
    assert {e["pid"] for e in events} == {done["pid"]}
    requests = {r["msg"]["id"]: r for r in events if r["event"] == "request"}
    times = {}
    for r in events:
        if r["event"] == "reply":
            q = requests[r["id"]]
            times.setdefault(q["msg"]["action"], []).append(r["t"] - q["t"])
    assert len(times["confirm"]) == 8 and len(times["plan"]) == 9
    frames = [e for e in events if e["event"] == "frame"]
    assert len({e["win"] for e in frames}) == 1
    data = {}
    for label in ["r2", "cancel", "r3", "r4", "r5", "r6", "r8"]:
        img = np.array(Image.open(d / (label + ".png")).convert("RGB"))
        h, w, _ = img.shape
        ys, xs = np.indices((h, w))
        mask = (
            (img[:, :, 1] > 100)
            & (img[:, :, 2] > 100)
            & (img[:, :, 0] > 30)
            & (xs < 0.4 * w)
            & (ys < 0.66 * h)
        )
        box = bounds(mask)
        top = 0.47 if label in ("r3", "r5", "r6", "r8") else 0.27
        scale = w * 45 / (27 * (8 - 0.24))
        expected = [
            w / 2 - 1.60 * scale,
            h / 2 - top * scale,
            w / 2 - 0.90 * scale,
            h / 2 + 0.27 * scale,
        ]
        delta = max(abs(box - expected))
        assert delta < 5, (label, box, expected)
        data[label] = dict(bounds=box.tolist(), expected=expected, error=float(delta))
    assert (
        data["r2"]["bounds"] == data["r4"]["bounds"]
        and data["r2"]["bounds"][1] - data["r3"]["bounds"][1] > 25
    )
    heartbeat = stats(np.diff(done["heart"]))
    assert heartbeat[2] < 1000, heartbeat
    cut = [r["elapsed"] for r in events if "elapsed" in r and "stages" in r]
    return dict(
        pid=done["pid"],
        reopen=other["pid"],
        heartbeat=heartbeat,
        cutover=stats(cut),
        init=(frames[0]["t"] - events[0]["t"]) * 1000,
        calls={k: stats(v) for k, v in times.items()},
        frames=data,
    )


def render(d):
    output = {}
    for kind in ("pair", "coupon"):
        masks = []
        for path in [d / f"storm-{kind}.png", d / ("cpu-" + kind) / "preview.png"]:
            pixels = np.array(Image.open(path).convert("RGB"))
            assert pixels.shape == (180, 320, 3)
            masks.append(pixels.max(axis=2) > 35)
        for side, sl in [("left", slice(0, 145)), ("right", slice(145, None))]:
            a, b = [m[:, sl] for m in masks]
            p, q = bounds(a), bounds(b)
            iou = float(np.sum(a & b) / np.sum(a | b))
            assert max(abs(p - q)) < 5 and iou > 0.8, (kind, side, p, q, iou)
            output[kind + side] = dict(storm=p.tolist(), cycles=q.tolist(), IoU=iou)
    return output


if __name__ == "__main__":
    print(json.dumps((render if sys.argv[1] == "render" else window)(Path(sys.argv[2])), indent=2))
