"""Offline DCC gateway and independent pxr process regression."""
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess

import pytest

from src.hitchcock.gateway import dispatch
from src.hitchcock.runtime import ROOT

usd = pytest.mark.skipif(not (ROOT / ".lab/h/sdk/pxrConfig.cmake").exists(),
                         reason="requires existing 26.11 build")
EDIT = "scene.apply_operations"
PARAMS = dict(prim="/World/Props/Tile", translation=[.55, 0, 0])


def call(root, key="scene.inspect", params=None, **kw):
    request = dict(capability_id=key, version="1", workspace="sample", request_id="req",
                   parameters={} if params is None else params)
    return dispatch(json.dumps(request | kw).encode(), root)


def test_catalog(tmp_path):
    ids = call(tmp_path, "capability.list", dict(backend="portable", verification="tested",
               domain="Geometry", readiness="closed"))["output"]["ids"]
    assert "geo.contour.round" in ids
    row = call(tmp_path, "capability.describe", {"id": ids[0]})["output"]
    assert row["tests"] and not row["open_for_agent"] and row["usd_verification"] == "NOT_RUN"
    assert call(tmp_path, "capability.describe", {"id": "unknown"})["error"] == "UNKNOWN_ID"
    assert call(tmp_path, "capability.list", {"eval": "1"})["error"] == "INVALID_INPUT"


@pytest.mark.parametrize("workspace", ["..", "../x", "publish", "/tmp", "x/y", "."])
def test_escape(tmp_path, workspace):
    assert call(tmp_path, workspace=workspace)["error"] == "BAD_PATH"
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("bad", [[1, 2], [0, None, 0], [True, 0, 0], [11, 0, 0],
                                 [float("nan"), 0, 0], [float("inf"), 1, 2]])
def test_numbers(tmp_path, bad):
    assert call(tmp_path, EDIT, PARAMS | {"translation": bad},
                expected_revision="f"*64)["error"] == "INVALID_INPUT"


def test_schema(tmp_path):
    assert call(tmp_path, "runtime.check", {"runtime": "missing"})["error"] == "RUNTIME_UNAVAILABLE"
    assert call(tmp_path, version=2)["error"] == "VERSION_MISMATCH"
    assert call(tmp_path, "os.system")["error"] == "UNKNOWN_TOOL"
    assert call(tmp_path, EDIT, PARAMS | {"prim": "/World"},
                expected_revision="a"*64)["error"] == "BAD_PRIM"
    assert dispatch(b'{"a":1,"a":2}', tmp_path)["error"] == "PROTOCOL_ERROR"
    assert dispatch(b"x"*65537, tmp_path)["error"] == "TOO_LARGE"


def test_timeout(tmp_path, monkeypatch):
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("worker", 15)
    monkeypatch.setattr(subprocess, "run", timeout)
    assert call(tmp_path)["error"] == "TIMEOUT"


@usd
def test_reopen_and_concurrent_edit(tmp_path):
    first = call(tmp_path, "scene.create_fixture", expected_revision="new")["output"]
    before = call(tmp_path)["output"]
    assert before["pid"] != first["pid"] and before["translation"] == [0, 0, 0]
    assert before["weight"] == .25 and before["size_m"] == [2, 1, 0]
    assert call(tmp_path, "scene.create_fixture", expected_revision="new")["error"] == "ALREADY_EXISTS"
    directory = tmp_path / "sample"
    base = directory / "fixture.usda"
    frozen = base.read_bytes()
    with ThreadPoolExecutor(2) as pool:
        replies = list(pool.map(lambda _: call(tmp_path, EDIT, PARAMS,
                            expected_revision=before["revision"]), range(2)))
    assert {r["error"] for r in replies} == {None, "REVISION_CONFLICT"}
    after = call(tmp_path)["output"]
    assert after["translation"] == PARAMS["translation"] and after["revision"] != before["revision"]
    assert frozen == base.read_bytes()
    work = directory / "work.usda"
    work.write_text(work.read_text() + "# director\n")
    edited = work.read_bytes()
    assert call(tmp_path, EDIT, PARAMS, expected_revision=after["revision"])["error"] == "FOREIGN_EDIT"
    assert work.read_bytes() == edited
    base.write_text("#usda 1.0\n")
    assert call(tmp_path)["error"] == "BASE_CHANGED"


@usd
def test_readonly_and_worker_failure(tmp_path):
    publish = tmp_path / "publish"
    publish.mkdir()
    (tmp_path / "sample").symlink_to(publish)
    assert call(tmp_path)["error"] == "BAD_PATH"
    assert not list(publish.iterdir())
    call(tmp_path, "scene.create_fixture", workspace="safe", expected_revision="new")
    path = tmp_path / "safe/work.usda"
    path.write_text("invalid")
    assert call(tmp_path, workspace="safe")["error"] == "WORKER_ERROR"
    assert path.read_text() == "invalid"


@usd
def test_runtime_does_not_create_project(tmp_path):
    root = tmp_path / "projects"
    result = call(root, "runtime.check", {"runtime": "dcc-worker"})
    assert result["ok"] and result["output"]["usd"] == [0, 26, 11]
    assert not root.exists()


def test_package_and_contract():
    import ast
    import tomllib
    package = ROOT / "studio/packages/hitchcock"
    spec = tomllib.loads((package / "package.toml").read_text())
    assert spec["python"]["path"] == [{"path": "python"}]
    name = spec["python"]["entry_point"][0]["module"]
    tree = ast.parse((package / "python" / (name + ".py")).read_text())
    assert any(isinstance(n, ast.ClassDef) and n.name == "HitchcockEntryPoint" for n in tree.body)
    smoke = ast.parse((ROOT / "src/hitchcock/dcc/smoke.py").read_text())
    for node in ast.walk(smoke):
        if isinstance(node, ast.ImportFrom):
            assert node.module.split(".")[0] not in {"bpy", "opendcc", "Qt", "PySide2", "PySide6"}
