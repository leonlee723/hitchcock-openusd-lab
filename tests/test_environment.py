"""Run with bash environments/core.sh python -m pytest."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def test_python_environment() -> None:
    assert sys.version_info[:3] == (3, 12, 12)
    assert Path(sys.prefix) == Path(__file__).resolve().parents[1] / ".venv"
    assert "PYTHONHOME" not in os.environ


def test_cuda_selection() -> None:
    home = Path("/usr/local/cuda-12.8")
    for key in ("CUDA_HOME", "CUDA_PATH", "CUDAToolkit_ROOT", "CUDA_TOOLKIT_ROOT_DIR"):
        assert Path(os.environ[key]) == home
    assert shutil.which("nvcc") == os.environ["CUDACXX"] == str(home / "bin/nvcc")
    assert "release 12.8," in subprocess.check_output(["nvcc", "--version"], text=True)
    for key in ("PATH", "LD_LIBRARY_PATH"):
        assert "cuda-13" not in os.environ[key]
        assert "" not in os.environ[key].split(":")


def test_build_tools() -> None:
    for name in ("ninja", "cmake", "pyside6-uic"):
        assert shutil.which(name) == str(Path(sys.prefix) / "bin" / name)
    import OpenGL.GL
    from PySide6 import QtWidgets
    assert QtWidgets.QApplication and OpenGL.GL.glGetString
