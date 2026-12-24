"""Local runtime registry and application API. Only the Python standard library."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fields(data: dict, required: str) -> None:
    if not isinstance(data, dict):
        raise ValueError("expected a TOML table")
    missing = set(required.split()) - data.keys()
    extra = data.keys() - set(required.split())
    if missing or extra:
        raise ValueError(f"missing={sorted(missing)} unknown={sorted(extra)}")


def load_registry(path: Path) -> dict:
    doc = tomllib.loads(path.read_text())
    fields(doc, "schema_version runtimes environments workers")
    if type(doc["schema_version"]) is not int or doc["schema_version"] != 1:
        raise ValueError("unsupported schema_version")
    seen = set()
    for kind in ("runtimes", "environments", "workers"):
        if not isinstance(doc[kind], dict):
            raise ValueError(f"invalid {kind}")
        for key, spec in doc[kind].items():
            if not re.fullmatch(r"[a-z][a-z0-9_-]*", key) or key in seen:
                raise ValueError(f"invalid or duplicate ID: {key}")
            seen.add(key)
            if kind == "runtimes":
                fields(spec, "provider python_version os arch enabled")
                version = spec["python_version"]
                if (spec["provider"] != "managed-python" or not isinstance(version, str)
                        or not re.fullmatch(r"3\.\d+\.\d+", version)):
                    raise ValueError(f"invalid provider or version: {key}")
                if (spec["os"], spec["arch"]) != (sys.platform, platform.machine()):
                    raise ValueError(f"unsupported platform: {key}")
            elif kind == "environments":
                fields(spec, "runtime project lockfile enabled")
                if not all(isinstance(spec[k], str) and spec[k] for k in ("project", "runtime")):
                    raise ValueError(f"invalid environment: {key}")
                parent = doc["runtimes"].get(spec["runtime"])
                if not parent or (spec["enabled"] and not parent["enabled"]):
                    raise ValueError(f"unavailable runtime for {key}")
                project = Path(spec["project"])
                if (project.is_absolute() or ".." in project.parts or
                        not (ROOT / project).resolve().is_relative_to(ROOT) or
                        spec["lockfile"] != "uv.lock"):
                    raise ValueError(f"invalid project or lockfile: {key}")
            else:
                fields(spec, "environment entrypoint transport startup_ms request_ms idle_ms stop_ms reuse enabled")
                target = spec["environment"]
                parent = doc["environments"].get(target) if isinstance(target, str) else None
                if not parent or (spec["enabled"] and not parent["enabled"]):
                    raise ValueError(f"unavailable environment for {key}")
                entry = spec["entrypoint"]
                if (not isinstance(entry, str) or Path(entry).is_absolute()
                        or not (ROOT / entry).resolve().is_relative_to(ROOT)
                        or not entry.endswith(".py") or not (ROOT / entry).is_file()):
                    raise ValueError(f"invalid entrypoint: {key}")
                if spec["transport"] != "stdio-jsonrpc" or type(spec["reuse"]) is not bool:
                    raise ValueError(f"invalid transport or reuse: {key}")
                for name in ("startup_ms", "request_ms", "idle_ms", "stop_ms"):
                    if type(spec[name]) is not int or not 0 < spec[name] <= 86400000:
                        raise ValueError(f"invalid {name}: {key}")
            if type(spec["enabled"]) is not bool:
                raise ValueError(f"enabled must be boolean: {key}")
    if not doc["runtimes"]:
        raise ValueError("no runtimes")
    return doc


class ManagedPythonProvider:
    def __init__(self, home: Path):
        self.home = home
        self.uv = home / "uv"

    def interpreter(self, version: str) -> Path:
        folder = f"cpython-{version}-linux-x86_64-gnu"
        return self.home / "python" / folder / "bin" / ("python" + version.rsplit(".", 1)[0])

    def install(self, version: str) -> None:
        if not self.interpreter(version).is_file():
            subprocess.run([self.uv, "--no-config", "python", "install", "--no-bin",
                            "--install-dir", self.home / "python", version],
                           check=True, timeout=900)


class RuntimeManager:
    def __init__(self, home: Path, manifest: Path = ROOT / "configs/runtimes.toml"):
        registry = load_registry(manifest)
        self.runtimes = registry["runtimes"]
        self.envs = registry["environments"]
        self.workers = registry["workers"]
        self.provider = ManagedPythonProvider(home)
        self.home = home

    def sdk_status(self) -> dict:
        from .sdk_identity import REGISTRY, runtime
        entries = [runtime(key) for key, spec in REGISTRY["runtimes"].items() if spec.get("requires_usd")]
        for spec in entries:
            spec["installed"] = Path(spec["executable"]).is_file()
        return {"processes": entries}

    def select(self, target: str | None) -> list[str]:
        choices = self.runtimes | self.envs
        if target is None:
            return [key for key, entry in choices.items() if entry["enabled"]]
        if target not in choices or not choices[target]["enabled"]:
            raise ValueError(f"unknown or disabled target: {target}")
        return [target]

    def version(self, key: str) -> str:
        return self.runtimes[self.envs[key]["runtime"] if key in self.envs else key]["python_version"]

    def python(self, key: str) -> Path:
        if key in self.envs:
            return self.home / "envs" / key / "bin/python"
        return self.provider.interpreter(self.version(key))

    def describe(self, key: str) -> dict:
        return dict(id=key, version=self.version(key), runtime=self.envs.get(key, {}).get("runtime", key),
                    python=str(self.python(key)), installed=self.python(key).is_file())

    def _uv_sync(self, key: str, check: bool) -> None:
        spec = self.envs[key]
        project = ROOT / spec["project"]
        for filename in ["pyproject.toml", spec["lockfile"]]:
            if not (project / filename).is_file():
                raise ValueError(f"missing {project / filename}")
        env = {**os.environ, "UV_CACHE_DIR": str(self.home / "cache"),
               "UV_PROJECT_ENVIRONMENT": str(self.python(key).parents[1])}
        cmd = [self.provider.uv, "sync", "--locked", "--no-python-downloads",
               "--project", project, "--python", self.python(spec["runtime"])]
        if check:
            cmd += ["--check", "--offline"]
        subprocess.run(cmd, env=env, check=True, timeout=900)

    def sync(self, key: str) -> None:
        self.select(key)
        self.provider.install(self.version(key))
        if key in self.envs:
            self._uv_sync(key, False)

    def doctor(self, key: str) -> dict:
        self.select(key)
        python = self.python(key)
        probe = ("import json,sys,platform; print(json.dumps([platform.python_version(), "
                 "sys.prefix, sys.base_prefix]))")
        version, prefix, base = json.loads(subprocess.check_output(
            [python, "-I", "-c", probe], text=True, timeout=10))
        expected_base = self.provider.interpreter(self.version(key)).parents[1]
        if (version != self.version(key) or Path(prefix).resolve() != python.parents[1].resolve()
                or Path(base).resolve() != expected_base.resolve()):
            raise ValueError(f"{key}: unexpected interpreter {version}, prefix={prefix}, base={base}")
        result = self.describe(key)
        if key in self.envs:
            self._uv_sync(key, True)
            subprocess.run([self.provider.uv, "--no-config", "pip", "check", "--offline",
                            "--python", python], check=True, timeout=60)
            lock = ROOT / self.envs[key]["project"] / "uv.lock"
            result["lock_sha256"] = hashlib.sha256(lock.read_bytes()).hexdigest()
        return {**result, "base": base, "healthy": True}

    def execute(self, target: str, args: list[str]) -> int:
        self.select(target)
        python = self.python(target)
        env = dict(os.environ)
        env["PATH"] = str(python.parent) + os.pathsep + env.get("PATH", os.defpath)
        if target in self.envs:
            env["VIRTUAL_ENV"] = str(python.parents[1])
        return subprocess.call([python, "-I", "-B", *args], env=env)
