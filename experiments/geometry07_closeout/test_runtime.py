"""Exercise the real call boundary. Corrupt only disposable copies."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
import pytest
from hitchcock.geometry import installation as job, runtime, kernels
from hitchcock.geometry.model import MeshData
from hitchcock.protocol import Failure

ROOT = job.ROOT
BINARY = ROOT / job.SPEC["executable"]
SQUARE = MeshData([[0,0,0],[1,0,0],[1,1,0],[0,1,0]], [[0,1,2,3]])
DATA = (ROOT / job.REGISTRY).read_bytes()


@pytest.fixture
def copy(tmp_path, monkeypatch):
    pins, _ = job.contract()
    names = [job.REGISTRY, job.SPEC["lock"], job.SPEC["executable"]]
    names += [k for k in pins["local"] if k.startswith(("src/", "runtimes/"))
              or k.endswith("usd-sdk-manifest.json")]
    names.append(str(BINARY.with_name("identity.json").relative_to(ROOT)))
    for name in names:
        dest = tmp_path / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / name, dest)
    monkeypatch.setattr(job, "ROOT", tmp_path)
    return tmp_path / job.SPEC["executable"]


def refused(reason):
    with pytest.raises(ValueError, match=reason):
        kernels.igl(SQUARE)


def test_missing(copy):
    copy.unlink()
    refused("NOT_PREPARED")


def test_replaced(copy):
    copy.write_bytes(b"wrong")
    refused("NATIVE_IDENTITY geometry07")


def test_symlink(copy):
    copy.unlink()
    copy.symlink_to(BINARY)
    refused("NATIVE_IDENTITY geometry07")


def test_library(copy):
    p = job.ROOT / ".lab/h/sdk/lib/libosdCPU.so.3.6.1"
    p.parent.mkdir()
    p.write_bytes(b"wrong")
    refused("NATIVE_IDENTITY libosdCPU")


def test_sdk(copy):
    (job.ROOT / ".lab/h/sdk/usd-sdk-manifest.json").write_bytes(b"{}")
    refused("NATIVE_IDENTITY usd-sdk")


def test_python(monkeypatch):
    monkeypatch.setattr(sys, "version", "3.11.9")
    refused("NATIVE_IDENTITY")


def test_numpy_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "RUNTIME", tmp_path)
    with pytest.raises(Failure):
        runtime.numpy_runtime()


def test_numpy_wrong(monkeypatch):
    monkeypatch.setattr(sys.modules["numpy"].__spec__, "origin", "/tmp/numpy/__init__.py")
    with pytest.raises(Failure):
        runtime.numpy_runtime()


def test_duplicate():
    with pytest.raises(ValueError, match="DUPLICATE_PROVIDER"):
        job.registry(DATA.replace(b'"runtimes": {', b'"runtimes": {"geometry-native-cpu": {},'))


def test_unknown():
    with pytest.raises(ValueError):
        job.registry(DATA.replace(job.NAME.encode(), b"other"))


def test_legacy():
    obj = json.loads(DATA)
    del obj["runtimes"][job.NAME]
    assert job.registry(json.dumps(obj)) is None


def test_prepared():
    stamp = BINARY.stat()
    out = subprocess.check_output(["bash", "scripts/geometry/prepare.sh"], timeout=40)
    assert json.loads(out)["status"] == "READY"
    assert BINARY.stat().st_mtime_ns == stamp.st_mtime_ns


def test_unauthorized():
    assert subprocess.run(["bash", "scripts/geometry/probe.sh", "/tmp/binary"]).returncode == 64
    with pytest.raises(ValueError):
        job.registry(DATA.replace(job.SPEC["executable"].encode(), b"/tmp/binary"))


def test_timeout(monkeypatch):
    def deadline(*args, **kwargs):
        assert kwargs["timeout"] == 30
        raise subprocess.TimeoutExpired(args, 30)
    monkeypatch.setattr(kernels.subprocess, "run", deadline)
    with pytest.raises(subprocess.TimeoutExpired):
        kernels.igl(SQUARE)


def test_source(copy):
    (job.ROOT / "src/hitchcock/geometry/native/kernel.cpp").write_bytes(b"wrong")
    refused("NATIVE_IDENTITY kernel.cpp")


def test_maps():
    binary, paths, env = job.installed()
    result = kernels.igl(SQUARE)
    assert binary == BINARY and set(env) == {"LD_LIBRARY_PATH", "LC_ALL"}
    assert all(str(p) in result["maps"] for p in paths.values())
    assert not {"pxr", "PySide6", "bpy"} & sys.modules.keys()
    print(ROOT, job.__file__, runtime.__file__, binary, job.digest(binary))
