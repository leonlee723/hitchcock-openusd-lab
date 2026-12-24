"""Check a release after relocate.sh without launching another GUI."""
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.sdk_identity import BUILD_ID, LOCK, digest, check

release = Path(sys.argv[1]).resolve()
stage = release / "stage"
manifest = json.loads((stage / "manifest.json").read_text())
check(manifest["build_id"] == BUILD_ID, "release ID")
packages = release / "packages"
subprocess.run(["sha256sum", "-c", "../SHA256SUMS"], cwd=packages, check=True)
deb, = packages.glob("*.deb")
for key, value in {"Architecture": "amd64", "Depends": manifest["deb_depends"],
                   "Package": "hitchcock-studio-test", "Version": "0.3.0" if "scripts/unified/authoring.py" in manifest["files"] else "0.2.0"}.items():
    actual = subprocess.check_output(["dpkg-deb", "-f", deb, key], text=True).strip()
    check(actual == value, key)
print("control fields verified", len(manifest["deb_depends"].split(", ")), "packages")
print("manifest sha256", digest(stage / "manifest.json"))
print(len(manifest["before_rpath_change"]), "RPATH changes")
print("licenses", sum(k.startswith("licenses/") for k in manifest["files"]))
print("system libraries", len(manifest["system"]))
print(*manifest["system"], sep="\n")
expected = set(manifest["files"]) | {"manifest.json"}
roots = set()
for kind in ("stage", "tgz", "deb"):
    log = (release / (kind + "-smoke.log")).read_text().splitlines()
    run, = [Path(x.removeprefix("Studio run ")) for x in log if x.startswith("Studio run ")]
    events = [json.loads(x) for x in (run / "events.jsonl").read_text().splitlines()]
    result = events[-1]
    check(result["event"] == "completed", kind)
    worker = json.loads(log[0])
    app = Path(worker["python"]).parents[3]
    check(app not in roots and (kind != "deb" or app.parts[-2:] == ("opt", "hitchcock-test")), kind)
    roots.add(app)
    check({str(f.relative_to(app)) for f in app.rglob("*") if f.is_file()} == expected, kind)
    check(digest(app/"manifest.json") == digest(stage/"manifest.json"), "changed manifest")
    for name, spec in manifest["files"].items():
        check(digest(app/name) == spec["sha256"], name)
    for proc in (worker, result):
        check(proc["build_id"] == BUILD_ID and proc["version"] == LOCK["api"], "identity")
        for name in proc["paths"] + list(proc["plugins"].values()):
            check(Path(name).resolve().is_relative_to(app/"sdk"), name)
        for name in proc["maps"]:
            if Path(name).name.startswith(("libGLX_nvidia", "libnvidia-glcore")):
                continue
            check(Path(name).resolve().is_relative_to(app), name)
    check(any(Path(x).name == "hdStorm.so" for x in result["maps"]), "Storm not mapped")
    check(any("terminal=1" in x and "Tile type=mesh" in x for x in log), "scene index")
    print(kind, app, "verified after smoke", len(expected), "files",
          sum((app/f).stat().st_size for f in expected), "bytes")
    print(next(x for x in events if x["event"] == "after"))
