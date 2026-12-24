"""Offline verification of Linux build inputs and GUI/worker acceptance captures."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def check_inputs(legacy=False) -> None:
    lock = (ROOT / "upstream.lock.yaml").read_text().splitlines()
    tree = next(line.split()[1] for line in lock if line.startswith("tree:"))
    head = subprocess.check_output(["git", "rev-parse", "HEAD:third_party/opendcc"],
                                   cwd=ROOT, text=True).strip()
    if head != tree or subprocess.check_output(
            ["git", "status", "--porcelain", "--", "third_party/opendcc"], cwd=ROOT):
        raise ValueError("Unreviewed OpenDCC source")
    print("OpenDCC", head)
    for name in ("studio-jammy.sha256", "studio-sources.lock"):
        rows = (ROOT / "runtimes" / name).read_text().splitlines()
        for row in rows:
            digest, filename, *url = row.split()
            if not legacy and (filename in ("tbb", "usd2405", "ads") or re.search(
                    r"/(qt[^/]*|pyside2|shiboken2|python3.10|embree|onetbb|tbb)/", filename)):
                continue
            path = ROOT / ".lab/studio-deps/archives" / (filename + ".tar.gz" if url else Path(filename).name)
            with path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError(f"Changed input {path}")
        print(name, "applicable inputs verified")


def check_capture(folder: Path, bridge: bool) -> None:
    events = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()]
    expected = ["host", "before", "completed"]
    if bridge:
        expected = ["host", "panel", "panel", "panel", "before", "worker", "panel", "after", "completed"]
    if [item["event"] for item in events] != expected:
        raise ValueError("Missing or misordered events")
    host = events[0]
    if (host["package"] != bridge or host["usd"] != [0, 24, 5] or
            "HdStormRendererPlugin" not in host["plugins"] or not host["qt"].startswith("5.")):
        raise ValueError("Unexpected studio environment")
    if host.get("qt_py") != "2.0.5" or host.get("move_lock") != [True, False]:
        raise ValueError("Missing platform viewport binding check")
    pin = next(row.split()[1] for row in (ROOT / "upstream.lock.yaml").read_text().splitlines()
               if row.startswith("sha:"))
    if f"/opendcc-{pin}/lib/libopendcc_core.so" not in (folder / "libs.log").read_text():
        raise ValueError("Host library differs from pinned installation")
    for item in events:
        label = item["event"]
        if label in ("before", "after"):
            position = [0, 0, 0] if label == "before" else [.55, 0, 0]
            if (item["selection"] != ["/World/Props/Tile"] or item["translation"] != position
                    or item["prim_count"] != 10):
                raise ValueError("Unexpected composed stage")
            for suffix in ([".png", "-viewport.png"] + (["-panel.png"] if bridge else [])):
                if not (folder / (label + suffix)).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("Missing PNG")
    if bridge:
        responses = [item["result"] for item in events if "result" in item]
        if [r["capability_id"] for r in responses] != [
                "runtime.check", "scene.inspect", "scene.inspect", "scene.apply_operations", "scene.inspect"]:
            raise ValueError("Wrong worker operations")
        if any(not r["ok"] or r["output"]["usd"] != [0, 26, 11] for r in responses):
            raise ValueError("Unexpected worker environment")
        before, after = events[4], events[7]
        revisions = [r["output"]["revision"] for r in responses[1:]]
        if (before["path"] != after["path"] or before["fixture"] != after["fixture"]
                or revisions[0] != revisions[1] or revisions[1] == revisions[2]
                or revisions[2] != revisions[3]):
            raise ValueError("Fixture or revision mismatch")
        if (folder / "before-viewport.png").read_bytes() == (folder / "after-viewport.png").read_bytes():
            raise ValueError("No change in viewport")
    print(folder.name, "capture metadata verified, visual review required")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--captures", type=Path)
    args = parser.parse_args()
    check_inputs(bool(args.captures))
    if args.captures:
        for mode in ("host", "bridge"):
            check_capture(args.captures / mode, mode == "bridge")
