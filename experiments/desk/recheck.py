"""Rebuild archived, reviewed Phase 5 programs in temporary directories without LLMs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from hitchcock.desk import compare_width


def check(folder: Path, work: Path):
    result = json.loads((folder / "manifest.json").read_text())
    for ref in result["artifacts"]:
        data = (folder / ref["path"]).read_bytes()
        assert len(data) == ref["size"] and hashlib.sha256(data).hexdigest() == ref["sha256"]
    (work / "solution.py").write_bytes((folder / "solution.py").read_bytes())
    (work / "test_solution.py").write_bytes((folder / "test_solution.py.txt").read_bytes())
    env = dict(PATH="/usr/bin:/bin", LANG="C.UTF-8", HOME=str(work))
    subprocess.run([sys.executable, "-B", "-m", "unittest", "-q", "test_solution"], cwd=work,
                   check=True, env=env, timeout=30)
    for case in ("desk", "repeat", "wide"):
        scene = work / (case + ".usda")
        for action, source in (("build", work / "solution.py"), ("validate", scene)):
            cwd = work / (case + "-" + action)
            cwd.mkdir()
            subprocess.run(["/bin/bash", ROOT / "environments/core.sh", "python", "-P", "-B",
                            ROOT / "src/hitchcock/usd_host.py", action, source, folder / (case + ".json")],
                           cwd=cwd, env=env, check=True, timeout=30)
            if action == "build":
                (cwd / "desk.usda").rename(scene)
                assert scene.read_bytes() == (folder / scene.name).read_bytes()
            else:
                (cwd / "validation.json").rename(work / (case + ".validation.json"))
        print(folder.name, case, "PASS", hashlib.sha256(scene.read_bytes()).hexdigest(), flush=True)
    assert (work / "desk.usda").read_bytes() == (work / "repeat.usda").read_bytes()
    print(folder.name, json.dumps(compare_width(work)), flush=True)


if __name__ == "__main__":
    for route in ("prop", "chat", "loop"):
        with TemporaryDirectory() as directory:
            check(ROOT / "reports/v0.3/phase5" / route, Path(directory))
