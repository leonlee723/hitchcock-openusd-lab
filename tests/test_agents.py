"""Phase 4 registry, delegation and offline CLI acceptance."""
import asyncio
from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

from experiments.agents.replay import replay
from src.hitchcock.agents import AgentRegistry, AgentSpec, configured
from src.hitchcock.coding import check_action
from src.hitchcock.invocation import Invocation
from src.hitchcock.protocol import Failure
from src.hitchcock.runtime import ROOT, RuntimeManager


def test_registry(tmp_path):
    app = configured(RuntimeManager(tmp_path))
    assert app.list() == [app.info(name) for name in ("openhands", "prop", "director")]
    assert app.info("openhands")["kind"] == "external"
    assert not app.info("openhands")["loaded"]
    assert "openhands.sdk" not in sys.modules and "strands" not in sys.modules
    with pytest.raises(Failure, match="unknown agent"):
        app.info("other")
    with pytest.raises(Failure, match="forbidden"):
        app.authorize("openhands", "unknown")
    spec = app.authorize("openhands", "cli")
    with pytest.raises(Failure, match="duplicate"):
        app.register("openhands", spec)
    for changed in (replace(spec, service="bad"), replace(spec, tools=()), replace(spec, output_schema="other")):
        with pytest.raises(Failure, match="binding"):
            app.register("wrong", changed)
    app.register("off", replace(spec, enabled=False))
    with pytest.raises(Failure, match="disabled"):
        app.authorize("off", "cli")


@pytest.mark.parametrize("toml", [False, True])
def test_internal_lazy_factory(tmp_path, toml):
    created = []
    async def internal(request, directory, emit):
        emit("started", {"pid": os.getpid()})
        return dict(output_schema="example.v1", output={"echo": request["input"]["task"]}, artifacts=[])

    def build():
        created.append(os.getpid())
        return internal

    registry = AgentRegistry(Invocation(RuntimeManager(tmp_path)))
    if toml:
        config = tmp_path / "agents.toml"
        config.write_text('''schema_version = 1
[agents.local]
kind="internal"
capabilities=["echo"]
input_schema="input.v1"
output_schema="example.v1"
tools=[]
callers=["cli"]
enabled=true
factory="example"
''')
        registry.load(config, {"example": build})
    else:
        registry.register("local", AgentSpec("internal", ("echo",), "input.v1", "example.v1", ("cli",)), build)
    assert not registry.info("local")["loaded"] and not created
    async def check():
        async with registry.invocation:
            for value in ("one", "two"):
                events = []
                response = await registry.invoke("local", value, task_id=value, caller="cli", on_event=events.append)
                assert response["output"] == {"echo": value}
                assert events[0]["payload"]["pid"] == os.getpid()
    asyncio.run(check())
    assert created == [os.getpid()] and registry.info("local")["loaded"]
    print("PASS internal lazy factory", "config" if toml else "API", created)


@pytest.mark.parametrize("endpoint", ["", "https://example.com/v1", "http://127.0.0.1:70000/v1"])
def test_no_model_or_external_endpoint(tmp_path, monkeypatch, endpoint):
    monkeypatch.setenv("HITCHCOCK_OPENHANDS_MODEL", "local")
    monkeypatch.setenv("HITCHCOCK_OPENHANDS_BASE_URL", endpoint)
    registry = configured(RuntimeManager(tmp_path))
    with pytest.raises(Failure) as exc:
        asyncio.run(registry.invoke("openhands", "example", caller="cli", task_id="example"))
    assert exc.value.code == ("MODEL_CONFIG" if endpoint else "MODEL_UNAVAILABLE")
    assert not (tmp_path / "tasks").exists()


def test_scope(tmp_path):
    check_action(SimpleNamespace(path=str(tmp_path / "solution.py")), tmp_path)
    for path in (tmp_path / "bad.py", tmp_path.parent / "solution.py"):
        with pytest.raises(Failure, match="forbidden"):
            check_action(SimpleNamespace(path=str(path)), tmp_path)
    (tmp_path / "solution.py").symlink_to(tmp_path / "other")
    with pytest.raises(Failure, match="forbidden"):
        check_action(SimpleNamespace(path=str(tmp_path / "solution.py")), tmp_path)


@pytest.mark.parametrize("mode, code", [("repair", None), ("forbidden", "FORBIDDEN"), ("incomplete", "TEST_FAILED")])
def test_cli_openhands(tmp_path, mode, code):
    home = Path(os.environ.get("HITCHCOCK_HOME", ROOT / ".lab/p1"))
    if not (home / "envs/openhands/bin/python").exists():
        pytest.skip("Requires ./hitchcock bootstrap")
    for name in ("uv", "python", "envs"):
        (tmp_path / name).symlink_to(home / name)
    with replay(mode) as (endpoint, requests):
        proc = subprocess.run([ROOT / "hitchcock", "agent", "invoke", "openhands", "--task-id", "volume",
                               "--task", "Implement volume(a,b,c) with tests"], text=True,
                              capture_output=True, timeout=100, env={"HOME": str(tmp_path),
                              "PATH": "/usr/bin:/bin", "HITCHCOCK_HOME": str(tmp_path),
                              "HITCHCOCK_OPENHANDS_MODEL": "local-fixture", "HITCHCOCK_OPENHANDS_BASE_URL": endpoint})
    print(mode, proc.stderr, proc.stdout)
    events = [json.loads(line) for line in proc.stderr.splitlines() if line.startswith("{")]
    if code:
        assert not proc.stdout and proc.returncode == 1 and events[-1]["code"] == code
        assert all(e.get("type") != "artifacts" for e in events)
        if mode == "forbidden":
            assert len(requests) == 1 and all(e.get("type") != "observation" for e in events)
        return
    assert proc.returncode == 0 and len(requests) == 6
    result = json.loads(proc.stdout)
    assert result["output"]["tests_passed"] and result["output"]["test_runs"] == 2
    assert {a["path"] for a in result["artifacts"]} == {"solution.py", "test_solution.py"}
    assert all(e["request_id"] == result["request_id"] for e in events)
    assert [e["payload"]["exit_code"] for e in events if "exit_code" in e["payload"]] == [1, 0]
    assert "FAIL" in str(requests[3]["messages"][-1])
    subprocess.run([sys.executable, "-B", "-c",
                    "from solution import volume; assert volume(5,4,3)==60 and volume(0,2,4)==0"],
                   cwd=tmp_path / "tasks/volume", check=True, timeout=5)


def test_preserve_existing_task(tmp_path):
    from src.hitchcock import coding, openhands_worker

    target = tmp_path / "solution.py"
    target.write_text("original")
    request = dict(protocol_version=coding.VERSION, service_id=coding.SERVICE, method="run",
                   input_schema=coding.INPUT, task_id="volume", request_id="retry", timeout_ms=1000,
                   input=dict(task="retry", model="local", endpoint="http://127.0.0.1:8000/v1"))
    with pytest.raises(Failure) as exc:
        asyncio.run(openhands_worker.run(request, tmp_path, None, "openhands"))
    assert exc.value.code == "TASK_EXISTS" and target.read_text() == "original"


def test_editor_paths():
    config = json.loads((ROOT / ".vscode/settings.json").read_text().replace("${workspaceFolder}", str(ROOT)))
    assert Path(config["python.defaultInterpreterPath"]) == ROOT / ".lab/p1/envs/core/bin/python"
    paths = [Path(p) for p in config["python.analysis.extraPaths"]]
    for module in ("hitchcock/agents.py", "strands/__init__.py", "openhands/sdk/__init__.py", "openhands/tools/__init__.py"):
        assert any((path / module).is_file() for path in paths), module


def test_model_profiles(tmp_path, monkeypatch):
    from src.hitchcock.models import settings

    path = tmp_path / "models.toml"
    for role in ("DIRECTOR", "OPENHANDS"):
        for key in ("MODEL", "BASE_URL"):
            monkeypatch.delenv(f"HITCHCOCK_{role}_{key}", raising=False)
    monkeypatch.setenv("HITCHCOCK_MODEL", "legacy")
    monkeypatch.setenv("HITCHCOCK_BASE_URL", "http://127.0.0.1:8002/v1")
    path.write_text('[director]\nmodel=""\nbase_url=""\n[openhands]\nmodel=""\nbase_url=""\n')
    with pytest.raises(Failure) as exc:
        settings("director", path)
    assert exc.value.code == "MODEL_UNAVAILABLE"
    assert settings("openhands", path) == ("legacy", "http://127.0.0.1:8002/v1")
    path.write_text('[director]\nmodel="main"\nbase_url="http://127.0.0.1:8000/v1"\n'
                    '[openhands]\nmodel="code"\nbase_url="http://127.0.0.1:8001/v1"\n')
    assert settings("director", path) == ("main", "http://127.0.0.1:8000/v1")
    monkeypatch.setenv("HITCHCOCK_DIRECTOR_BASE_URL", "http://127.0.0.1:8100/v1")
    assert settings("director", path) == ("main", "http://127.0.0.1:8100/v1")
    assert settings("openhands", path) == ("code", "http://127.0.0.1:8001/v1")


def test_model_key_config(tmp_path, monkeypatch):
    from src.hitchcock import models

    assert models.CONFIG == ROOT / "configs/models.toml"
    for role in ("director", "openhands"):
        name = f"HITCHCOCK_{role.upper()}_API_KEY"
        monkeypatch.setenv(name, role + "-fixture")
        assert models.api_key(role) == role + "-fixture"
    assert models.openhands_env() == {"HITCHCOCK_WORKER_API_KEY": "openhands-fixture"}
    path = tmp_path / "models.toml"
    path.write_text('[director]\nmodel="m"\nbase_url="http://127.0.0.1:8080/v1"\napi_key_env="CUSTOM_KEY"')
    monkeypatch.delenv("CUSTOM_KEY", raising=False)
    assert models.api_key("director", path) is None
    monkeypatch.setenv("CUSTOM_KEY", "alternate")
    assert models.api_key("director", path) == "alternate"
    monkeypatch.setenv("CUSTOM_KEY", "invalid\nheader")
    with pytest.raises(Failure) as exc:
        models.api_key("director", path)
    assert exc.value.code == "MODEL_CONFIG" and "header" not in str(exc.value)


def test_private_model_config(monkeypatch, tmp_path):
    from src.hitchcock import models

    monkeypatch.delenv("HITCHCOCK_OPENHANDS_API_KEY", raising=False)
    monkeypatch.delenv("HITCHCOCK_OPENHANDS_BASE_URL", raising=False)
    monkeypatch.delenv("HITCHCOCK_OPENHANDS_MODEL", raising=False)
    path = tmp_path / "models.toml"
    monkeypatch.setattr(models, "CONFIG", path)
    with pytest.raises(Failure) as exc:
        models.settings("openhands")
    assert exc.value.code == "MODEL_UNAVAILABLE"
    path.write_text('[openhands]\nmodel="fixture"\nbase_url="https://api.deepseek.com"\napi_key="private-fixture"')
    assert models.settings("openhands") == ("fixture", models.DEEPSEEK)
    assert models.configured_key("openhands") == "private-fixture"
    monkeypatch.setenv("HITCHCOCK_OPENHANDS_API_KEY", "override")
    assert models.configured_key("openhands") == "override"
    monkeypatch.delenv("HITCHCOCK_OPENHANDS_API_KEY")
    monkeypatch.setenv("HITCHCOCK_OPENHANDS_BASE_URL", "http://127.0.0.1:8080/v1")
    assert models.openhands_env() == {}
    monkeypatch.setenv("HITCHCOCK_OPENHANDS_BASE_URL", "https://api.deepseek.com.example.org")
    with pytest.raises(Failure) as exc:
        models.settings("openhands")
    assert exc.value.code == "MODEL_CONFIG"


def test_independent_prop_config(tmp_path, monkeypatch):
    from src.hitchcock import models

    path = tmp_path / "models.toml"
    path.write_text('[prop]\nmodel="prop-fixture"\nbase_url="http://127.0.0.1:8102/v1"')
    monkeypatch.setattr(models, "CONFIG", path)
    monkeypatch.setenv("HITCHCOCK_DIRECTOR_API_KEY", "main-only")
    monkeypatch.delenv("HITCHCOCK_PROP_MODEL", raising=False)
    monkeypatch.delenv("HITCHCOCK_PROP_BASE_URL", raising=False)
    monkeypatch.delenv("HITCHCOCK_PROP_API_KEY", raising=False)
    assert models.settings("prop") == ("prop-fixture", "http://127.0.0.1:8102/v1")
    assert models.api_key("prop") is None
    monkeypatch.setenv("HITCHCOCK_PROP_API_KEY", "prop-only")
    assert models.api_key("prop") == "prop-only"
