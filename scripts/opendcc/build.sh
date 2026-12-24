#!/bin/bash
if [[ ${1:-} != --legacy && ${1:-} != --isolated ]]; then exec bash "$(dirname "$0")/../unified/host.sh"; fi
# Build the reviewed Git tree and patch a private copy, keeping vendor pristine.
set -euo pipefail
if [[ ${1:-} != --isolated ]]; then
    exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-12}" /bin/bash "$0" --isolated
fi
cd "$(dirname "$0")/../.."
tree=$(awk '/^tree:/{print $2}' upstream.lock.yaml)
[[ $(git rev-parse HEAD:third_party/opendcc) == "$tree" ]]
[[ -z $(git status --porcelain -- third_party/opendcc) ]]
pin=$(awk '/^sha:/{print $2}' upstream.lock.yaml)
cd .lab/studio-deps
# Keep incremental builds within one upstream revision. Never overlay deleted files.
if [[ -e src/host || -e build/host ]]; then
    if [[ ! -f host.sha || $(cat host.sha) != "$pin" ]]; then
        archive=$(mktemp -d "$PWD/previous-host.XXXXXXXX")
        echo "Retaining previous host in $archive"
        [[ ! -e src/host ]] || mv src/host "$archive/source"
        [[ ! -e build/host ]] || mv build/host "$archive/build"
    fi
fi
echo "$pin" >host.sha
[[ -f prefix/pxrConfig.cmake ]] || { echo 'Run scripts/opendcc/prepare.sh first' >&2; exit 2; }
# Patch a temporary archive. Unchanged sources retain their timestamps on incremental builds.
../../.venv/bin/python -I - "$tree" <<'PYTHON'
from pathlib import Path
import subprocess
import sys
import tempfile
with tempfile.TemporaryDirectory(dir=".") as tmp:
    archive = Path(tmp, "host.tar")
    subprocess.run(["git", "-C", "../..", "archive", sys.argv[1], "-o", archive.resolve()], check=True)
    src = Path(tmp, "host")
    src.mkdir()
    subprocess.run(["tar", "-xf", archive, "-C", src], check=True)
    with Path("../../scripts/opendcc/studio.patch").open("rb") as patch:
        subprocess.run(["patch", "--batch", "-p1", "-d", src], stdin=patch, check=True)
    subprocess.run(["../../.venv/bin/cmake", "-E", "copy_directory_if_different", src, "src/host"], check=True)
PYTHON
source ../../scripts/opendcc/native-env.sh
export CC=$U/bin/clang-14 CXX=$U/bin/clang++-14
export PYTHONPATH=$D/modules:$PYTHONPATH
export CPATH=$D/modules/pybind11/include:$P/include:$CPATH:$U/include/OpenEXR:$U/include/eigen3:$U/include/shiboken2
export LLVM_INSTALL_DIR=$U/lib/llvm-14
name=host
cmake -S src/$name -B build/$name -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O0 -DNDEBUG" -DCMAKE_INSTALL_PREFIX=$D/../install/opendcc-$pin \
 -Dpybind11_DIR=$D/modules/pybind11/share/cmake/pybind11 -Dshiboken_include_dir=$U/include/shiboken2 -DUSD_ROOT=$P -DUSD_LIBRARY_DIR=$P/lib -DTBB_ROOT_DIR=$P -DIGL_ROOT=$D/src/igl -DILMBASE_INCLUDE_DIR=$U/include \
 -DPYTHON_EXECUTABLE=/usr/bin/python3.10 -DPYTHON_INCLUDE_DIR=$U/include/python3.10 -DPYTHON_LIBRARY=$L/libpython3.10.so \
 -DPython3_EXECUTABLE=/usr/bin/python3.10 -DPython3_INCLUDE_DIR=$U/include/python3.10 -DPython3_LIBRARY=$L/libpython3.10.so \
 -DBOOST_ROOT=$U -DBOOST_LIBRARYDIR=$L -DCMAKE_POLICY_DEFAULT_CMP0167=OLD -DDCC_PYSIDE_CMAKE_FIND=ON \
 -DSHIBOKEN_CLANG_INSTALL_DIR=$LLVM_INSTALL_DIR -DDCC_BUILD_ARNOLD_SUPPORT=OFF -DDCC_USD_FALLBACK_PROXY_BUILD_ARNOLD_USD=OFF \
 -DDCC_USD_FALLBACK_PROXY_BUILD_CYCLES=OFF -DDCC_BUILD_BULLET_PHYSICS=OFF -DDCC_BUILD_ANIM_ENGINE=OFF \
 -DDCC_BUILD_EXPRESSIONS_ENGINE=OFF -DDCC_NODE_EDITOR=OFF -DDCC_BUILD_CRASH_REPORTER=OFF -DDCC_BUILD_RENDER_VIEW=OFF -DDCC_INSTALL_ADS=OFF -DDCC_INSTALL_SENTRY=OFF \
 -DDCC_EMBEDDED_PYTHON_HOME=OFF -DWITH_LINKER_GOLD=OFF -DDCC_LANG=en \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_UV_EDITOR=OFF -DDCC_PACKAGE_OPENDCC_USD_EDITOR_PAINT_PRIMVAR_TOOL=OFF \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_SCULPT_TOOL=OFF -DDCC_PACKAGE_OPENDCC_USD_EDITOR_POINT_INSTANCER_TOOL=OFF \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_TEXTURE_PAINT_TOOL=OFF -DDCC_PACKAGE_OPENDCC_USD_EDITOR_BEZIER_TOOL=OFF \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_LIVE_SHARE=OFF
cmake --build build/host --parallel "$JOBS"
cmake --install build/host
