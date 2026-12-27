"""Read real Qt and USD traces, verify receipt transitions and projected silhouettes."""

from pathlib import Path
import json, sys, hashlib
from PIL import Image
import numpy as np


def stats(v):
    return dict(
        zip(("p50", "p95", "max"), np.percentile(np.asarray(v) * 1000, [50, 95, 100]).tolist())
    )


def check(d: Path):
    def read(n):
        return json.loads((d / n).read_bytes())

    def path(n):
        return d / (n + ".png")

    done = read("done.json")
    records = [json.loads(line) for line in (d / "events.jsonl").read_text().splitlines()]

    def events(tag):
        return [r for r in records if r["event"] == tag]

    assert {r["pid"] for r in records} == {done["pid"]}
    assert done["revision"] == 13
    h = stats(np.diff(done["heart"]))
    assert h["max"] < 1000, h
    states = [r["state"] for r in events("state")]
    for label in ("unknown", "committed-sync-failed", "dirty", "CONFLICT", "cancelled"):
        assert label in states, label
    assert events("late-ignored") and events("denied")
    attach = events("attach")
    assert [x["revision"] for x in attach] == list(range(14))
    assert all(x["stages"] == 1 for x in attach)
    frames = events("frame")
    assert len({x["win"] for x in frames}) == 1
    assert [x["rev"] for x in frames] == list(range(14))
    assert [x["cursor"] for x in frames] == [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2, 3, 0, 0]
    assert [x["stack"] for x in frames] == [0, 1, 2] + [3] * 9 + [0, 0]
    requests = events("request")
    calls = {x["msg"]["id"]: x for x in requests}
    times = {}
    for r in events("reply"):
        q = calls[r["id"]]
        times.setdefault(q["msg"]["action"], []).append(r["t"] - q["t"])
    assert sum(q["msg"]["action"] == "confirm" for q in requests) == 11
    assert len(events("external")) == 2
    assert len([e for e in events("reply") if e["rc"] == 92]) == 1
    updates = []
    for r in events("drag"):
        drag = r["drag"]
        assert len(drag["updates"]) >= 100 and r["edited"]
        assert not any(drag["t"] <= x["t"] < r["t"] for x in requests)
        updates.append(stats(np.diff(drag["updates"])))
    assert [r["drag"]["cancel"] for r in events("drag")] == [True, False]
    ops = [q["msg"]["op"] for q in requests if q["msg"]["action"] == "plan"]
    assert len([op for op in ops if op.get("kind") == "translate@1"]) == 1
    width = ops[0]["size"][0]
    oracle = {}
    for f in frames:
        n = f["name"]
        assert hashlib.sha256(path(n).read_bytes()).hexdigest() == f["sha"]
        img = np.asarray(Image.open(path(n)).convert("RGB"))
        height, w = img.shape[:2]
        patch = img[height // 2 + 28]
        # Selected front face is pale green. The axes do not fill a horizontal row.
        xs = np.where((patch[:, 0] > 170) & (patch[:, 1] > 190) & (patch[:, 2] > 120))[0]
        visible = f["status"] and f["status"]["value"] == "inherited"
        if visible:
            scale = w * 45 / (27 * (8 - width / 2))
            x = f["status"]["xyz"][0]
            predicted = [w / 2 + scale * (x - width / 2), w / 2 + scale * (x + width / 2)]
            delta = np.max(np.abs(np.array([xs.min(), xs.max()]) - predicted))
            assert delta < 5, (n, delta, x, predicted, [xs.min(), xs.max()])
            oracle[n] = dict(bounds=[int(xs.min()), int(xs.max())], delta=float(delta))
        else:
            assert len(xs) < 5, (n, len(xs))
            oracle[n] = None
    assert path("preview").read_bytes() != path("created").read_bytes()
    reopen = json.loads((d.parent / (d.name + "-reopen") / "done.json").read_bytes())
    assert reopen["revision"] == 13 and reopen["pid"] != done["pid"]
    return dict(
        pid=done["pid"],
        win=frames[0]["win"],
        reopen=reopen["pid"],
        target=frames[1]["status"],
        width=width,
        offset=frames[2]["status"]["xyz"],
        heartbeatMs=h,
        dragIntervalsMs=updates,
        updates=[len(r["drag"]["updates"]) for r in events("drag")],
        requests=len(requests),
        firstInspectMs=times["inspect"][0] * 1000,
        elapsedMs={k: stats(t) for k, t in times.items()},
        refreshMs=stats([r["elapsed"] for r in attach]),
        pixels=oracle,
        layers=[len(r["files"]) for r in attach],
    )


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
