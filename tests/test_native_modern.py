"""Phase 0.2 real build and runtime checks."""
import json
import subprocess

import pytest

from scripts.unified.native_audit import flags, graph
from src.hitchcock.sdk_identity import BUILD_ID, ROOT, SDK, check_native

group = SDK.parent


@pytest.mark.parametrize("name", ["libQt5Core.so.5", "libpyside2.so", "libshiboken2.so",
                                  "libtbb.so.2", "libpython3.10.so", "libQt6Core.so.6"])
def test_foreign_abi(tmp_path, name):
    with pytest.raises(RuntimeError, match="wrong ABI|foreign Qt"):
        check_native([str(tmp_path/name)], False)


@pytest.mark.parametrize("name", ["USD_ROOT", "TBB_DIR", "Qt6_DIR", "EMBREE_LIBRARY", "OIIO_OpenImageIO_LIBRARY", "PYTHON_LIBRARY"])
def test_cmake_rejects_wrong_search_root(tmp_path, name):
    cache = group/"build-host/CMakeCache.txt"
    if not cache.exists():
        pytest.skip("configure host first")
    args = ["-D"+line.split(":",1)[0]+"="+line.split("=",1)[1] for line in cache.read_text().splitlines()
            if line.startswith(("USD_", "TBB_", "EMBREE_", "OIIO_", "HITCHCOCK_", "Qt6_DIR:", "QT_DIR:",
                                "Python3_", "PYTHON_")) and "=" in line]
    result = subprocess.run([ROOT/".venv/bin/cmake", *args, f"-D{name}={tmp_path}",
                             "-P", ROOT/"scripts/unified/check-inputs.cmake"], capture_output=True, text=True)
    assert result.returncode and "Unapproved "+name+":" in result.stderr, result.stderr


@pytest.mark.parametrize("name", ["ads", "embree", "oiio", "usd", "probe", "host"])
def test_optimized_build(name):
    build = group/("build-"+name)
    if not (build/"compile_commands.json").exists():
        pytest.skip("build required")
    assert flags(build)["counts"]


def test_real_native_stress():
    if not (group/"bin/native-stress").exists():
        pytest.skip("native stress probe required")
    result = subprocess.check_output(["bash", ROOT/"scripts/unified/stress.sh", "0"], text=True)
    assert BUILD_ID in result and "cycles=240 " in result and "TBB 2021.12" in result


def test_staging():
    candidates = sorted(group.glob("release.*/stage/manifest.json"), key=lambda p:p.stat().st_mtime_ns)
    if not candidates:
        pytest.skip("assemble staging first")
    stage = candidates[-1].parent
    assert json.loads(candidates[-1].read_text())["build_id"] == BUILD_ID
    edges = graph(stage)
    assert "libtbb.so.12" in edges["lib/libembree3.so.3"]["needed"]
    assert "libQt6Core.so.6" in edges["plugins/qt/platforms/libqxcb.so"]["needed"]
    assert not (stage/"packages/PySide6/Qt").exists()
