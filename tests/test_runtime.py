"""Unit coverage for Phase 1. No downloads or third-party SDK imports."""
from pathlib import Path
import subprocess

import pytest

from src.hitchcock.runtime import ROOT, RuntimeManager, load_registry

SOURCE = (ROOT / "configs/runtimes.toml").read_text()


@pytest.mark.parametrize(("old", "new"), [
    ("schema_version = 1", "schema_version = 9"),
    ("schema_version = 1", "schema_version = 1\nschema_version = 1"),
    ("schema_version = 1", "schema_version = 1\nignored = true"),
    ('runtime = "py312"', 'runtime = "bad"'),
    ('"managed-python"', '"other"'),
    ('"3.12.12"', '"latest"'),
    ('"x86_64"', '"other"'),
    ('"integrations/strands"', '"../external"'),
    ('"uv.lock"', '"other"'),
    ('enabled = true', 'enabled = 1'),
    ('enabled = true', 'enabled = false'),
    ('[environments.core]', '[environments.py312]'),
    ('[workers]', '[workers.test]'),
])
def test_invalid_schema(tmp_path: Path, old: str, new: str) -> None:
    manifest = tmp_path / "invalid.toml"
    manifest.write_text(SOURCE.replace(old, new, 1))
    with pytest.raises(ValueError):
        load_registry(manifest)


def test_registry_and_disabled(tmp_path: Path) -> None:
    config = tmp_path / "disabled.toml"
    config.write_text(SOURCE.replace(
        'enabled = true\n\n[environments.core]', 'enabled = false\n\n[environments.core]'))
    manager = RuntimeManager(tmp_path, config)
    assert manager.select(None) == ["py312", "core", "openhands"]
    assert manager.python("core") != manager.python("openhands")
    assert manager.version("core") == manager.version("openhands")
    for target in ("unknown", "py313", "../other"):
        with pytest.raises(ValueError):
            manager.execute(target, ["-V"])


def test_missing_interpreter(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        RuntimeManager(tmp_path).doctor("core")


def test_missing_uv_does_not_use_path(tmp_path: Path) -> None:
    proc = subprocess.run([ROOT / "hitchcock", "runtime", "status"], text=True,
                          capture_output=True, env={"HITCHCOCK_HOME": str(tmp_path)})
    assert proc.returncode and "missing or invalid uv" in proc.stderr


def test_offline_bootstrap_fails_closed(tmp_path: Path) -> None:
    proc = subprocess.run([ROOT / "hitchcock", "bootstrap"], capture_output=True,
                          env={"HITCHCOCK_HOME": str(tmp_path), "UV_OFFLINE": "1"})
    assert proc.returncode != 0 and b"offline" in proc.stderr


@pytest.mark.parametrize(("project", "sdk"), [
    ("strands", "strands-agents"),
    ("openhands", "openhands-sdk"),
])
def test_minimal_sdk_lock(project: str, sdk: str) -> None:
    import tomllib

    folder = ROOT / "integrations" / project
    config = tomllib.loads((folder / "pyproject.toml").read_text())
    packages = tomllib.loads((folder / "uv.lock").read_text())["package"]
    locked = {pkg["name"]: pkg for pkg in packages}
    version = locked[sdk].get("version")
    if sdk == "strands-agents":
        # Editable hatch-vcs projects can omit the dynamic version in uv.lock.
        variables = config["tool"]["uv"]["extra-build-variables"][sdk]
        version = variables["SETUPTOOLS_SCM_PRETEND_VERSION"]
    expected = [sdk, "openhands-tools"] if project == "openhands" else [sdk]
    assert config["project"]["dependencies"] == [f"{name}=={version}" for name in expected]
    for name in expected:
        assert locked[name]["source"] == {"editable": f"../../third_party/{name}"}
        if project == "openhands":
            assert locked[name]["version"] == version
    assert {name for name in locked if name.startswith(("strands-", "openhands-"))} == set(expected)
