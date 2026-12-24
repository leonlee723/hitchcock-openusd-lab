"""Application contract and real isolated native processes, no GUI dependencies."""
import json
from pathlib import Path
import subprocess

import pytest

from src.hitchcock.gateway import dispatch
from src.hitchcock.sdk_identity import ROOT, SDK, LOCK
from src.hitchcock.dcc.contract import TILE

native = pytest.mark.skipif(not (SDK / "pxrConfig.cmake").exists(), reason="needs native SDK")
H = dict(actor="human", session="H")
EDIT = dict(**H, work=0, prim=TILE, translation=[1, 0, 0])


def request(action, **params):
    return dict(request_id="test", workspace="sample", version="2",
                capability_id="author." + action, parameters=params)


def call(root, action, **params):
    return dispatch(json.dumps(request(action, **params)).encode(), root)


@pytest.mark.parametrize("bad", [dict(translation=[True, 0, 0]), dict(translation=[1, 2]),
    dict(translation=[1, float("nan"), 0]), dict(translation=[0, float("inf"), 0]),
    dict(translation=[0, 0, 11]), dict(prim="/World"), dict(prim=TILE + ".size"),
    dict(session="../other"), dict(file="base.usda"), dict(time=2), dict(work=False)])
def test_deny(tmp_path, bad):
    assert call(tmp_path, "edit", **(EDIT | bad))["error"] in ("BAD_PRIM", "INVALID_INPUT")
    assert not list(tmp_path.iterdir())


@native
def test_dependencies(tmp_path):
    root = tmp_path / "sample"
    assert call(tmp_path, "create")["ok"]
    view = call(tmp_path, "begin", **H)["output"]
    assert call(tmp_path, "rollback", actor="program", revision=0, expected=0)["error"] == "NOT_OWNER"
    old = (root / "current.json").read_bytes()
    for name in ("base.usda", view["root"], view["record"]["file"], view["target"]):
        path = root / name
        saved = tmp_path / name
        path.rename(saved)
        assert call(tmp_path, "edit", **EDIT)["error"] == "BAD_PATH"
        path.symlink_to(saved)
        assert call(tmp_path, "edit", **EDIT)["error"] == "BAD_PATH"
        path.unlink()
        path.write_text('#usda 1.0\n( subLayers = [@../../other.usda@] )\n')
        path.chmod(0o444)
        assert call(tmp_path, "edit", **EDIT)["error"] == "FOREIGN_EDIT"
        saved.replace(path)
    assert (root / "current.json").read_bytes() == old
    assert call(tmp_path, "read")["ok"]
    root.rename(tmp_path / "original")
    root.symlink_to(tmp_path / "original")
    assert call(tmp_path, "read")["error"] == "BAD_PATH"


@native
def test_exit_before_pointer_switch(tmp_path):
    for action, params in [("create", {}), ("begin", H), ("edit", EDIT)]:
        assert call(tmp_path, action, **params)["ok"]
    root = tmp_path / "sample"
    before = {p.name: p.read_bytes() for p in root.iterdir()}
    # Kill the actual publisher after candidate composition, just before rename.
    script = """
import os, sys, json
from pathlib import Path
sys.path[:0] = sys.argv[1:3]
from hitchcock.dcc.authoring import execute
def interrupted(self, target):
    assert target.name == "current.json"
    os._exit(93)
Path.replace = interrupted
execute(json.loads(sys.argv[3]))
"""
    params = dict(**H, expected=0, work=1)
    home = ROOT / ".lab/h"
    proc = subprocess.run([home/"usd-worker/bin/python", "-I", "-B", "-S", "-c", script,
                           ROOT/"src", SDK/LOCK["python_path"], json.dumps(request("publish", **params))],
                          env={"LD_LIBRARY_PATH": f"{SDK}/lib:{home}/py/cpython-3.12.16-linux-x86_64-gnu/lib"},
                          cwd=tmp_path, timeout=20)
    assert proc.returncode == 93 and len(list(root.glob("rev-*"))) == 2
    assert all((root / name).read_bytes() == value for name, value in before.items())
    assert call(tmp_path, "list")["output"]["revisions"] == [0]
    assert call(tmp_path, "publish", **params)["output"]["current"] == 1
    assert call(tmp_path, "publish", **params)["error"] == "CLOSED"


@native
def test_multiple_edits_and_rollback_barrier(tmp_path):
    assert call(tmp_path, "create")["ok"]
    assert call(tmp_path, "begin", **H)["ok"]
    assert call(tmp_path, "edit", **EDIT)["ok"]
    both = call(tmp_path, "edit", **(EDIT | dict(work=1, prim="/World/Props/Marker")))
    assert both["ok"], both
    assert call(tmp_path, "rollback", actor="director", expected=0, revision=0)["ok"]
    conflict = call(tmp_path, "rebase", **H, work=2, expected=1)
    assert len(conflict["details"]["properties"]) == 2
