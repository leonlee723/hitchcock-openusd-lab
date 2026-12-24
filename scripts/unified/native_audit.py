"""Verify compiler inputs and collect native dependency edges from installed ELF files."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
GROUP = ROOT / ".lab/h"
LEGACY = re.compile(r"lib(?:Qt5|tbb\.so\.2(?:$|\.)|python3\.10|pyside2|shiboken2)")


def flags(folder: Path) -> dict:
    cache = (folder/"CMakeCache.txt").read_text()
    if not re.search("^CMAKE_BUILD_TYPE:[^=]+=Release$", cache, re.M):
        raise ValueError(folder)
    commands = (folder/"compile_commands.json").read_bytes()
    counts = Counter()
    compiled = Counter()
    completed = {line.split("\t")[3] for line in (folder/".ninja_log").read_text().splitlines()
                 if line.count("\t") >= 4}
    sample = {}
    for row in json.loads(commands):
        cmd = row["command"]
        opts = re.findall(r"(?<!\S)-O\w*", cmd)
        if not opts or opts[-1] not in ("-O2", "-O3") or "-O0" in opts or "-DNDEBUG" not in cmd:
            raise ValueError(cmd)
        if re.search(r"/qt5/|/python3\.10|shiboken2|PySide2|/\.lab/u/", cmd, re.I):
            raise ValueError(cmd)
        counts[opts[-1]] += 1
        if row["output"] in completed and (folder/row["output"]).is_file():
            compiled[opts[-1]] += 1
        if not sample or "viewport_hydra_engine.cpp" in row["file"] or row["file"].endswith("/stage.cpp"):
            sample = row
    if not compiled:
        raise ValueError(folder)
    return dict(directory=str(folder), commands_sha256=hashlib.sha256(commands).hexdigest(),
                counts=counts, compiled=compiled, example=sample)


def graph(stage: Path, *, historical: bool = False) -> dict:
    data = json.loads((stage/"manifest.json").read_text())
    edges = {}
    for name in data["files"]:
        f = stage/name
        with f.open("rb") as stream:
            if stream.read(4) != b"\x7fELF":
                continue
        out = subprocess.check_output(["readelf", "-d", "-n", f], text=True)
        needed = re.findall(r"\(NEEDED\).*?\[(.*?)\]", out)
        if not historical and (LEGACY.match(f.name) or any(LEGACY.match(x) for x in needed)):
            raise ValueError(name)
        edges[name] = dict(needed=needed,
                           soname=re.findall(r"\(SONAME\).*?\[(.*?)\]", out),
                           build_id=re.findall(r"Build ID: ([a-f0-9]+)", out),
                           rpath=re.findall(r"\((?:RPATH|RUNPATH)\).*?\[(.*?)\]", out))
    return edges


if __name__ == "__main__":
    print(json.dumps(graph(Path(sys.argv[1]), historical=sys.argv[2:] == ["--historical"]) if len(sys.argv)>1 else [
        flags(GROUP/("build-"+k)) for k in ("usd","ads","embree","oiio","probe","host")
    ], indent=2))
