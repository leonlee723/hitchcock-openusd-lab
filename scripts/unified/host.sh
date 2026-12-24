#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-12}" bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
python -I -c 'import json,hashlib,pathlib; p=pathlib.Path; s=json.loads(p("runtimes/native-deps.lock.yaml").read_text())["studio"]; assert hashlib.sha256(p(s["overlay"]).read_bytes()).hexdigest()==s["overlay_sha256"], "Unapproved Studio overlay"'
tree=$(awk '/^tree:/{print $2}' upstream.lock.yaml)
[[ $(git rev-parse HEAD:third_party/opendcc) == "$tree" && -z $(git status --porcelain -- third_party/opendcc) ]]
$P/bin/hitchcock-python -I -S -c 'import sys;sys.path.insert(0,"src");from hitchcock.sdk_identity import validate, SDK;validate(SDK)'
tmp=$(mktemp -d "$B/src.XXXXXXXX")
git archive "$tree" | tar -x -C "$tmp"
patch -F0 --batch -p1 -d "$tmp" <scripts/unified/studio.patch
cmake -E copy_directory_if_different "$tmp" "$B/source"
for dep in openmesh sentry; do
    cmake --install "$D/build/$dep" --prefix "$B/extra"
done
export CPATH=$B/modules/pybind11/include:$B/extra/include:$CPATH:$U/include/OpenEXR:$U/include/eigen3:$B/modules/shiboken6_generator/include
export LLVM_INSTALL_DIR=$B/parser/usr/lib/llvm-18
export LD_LIBRARY_PATH=$S/lib:$B/extra/lib:$B/image/lib:$Q/lib:$P/lib:$B/modules/PySide6:$B/modules/shiboken6:$L:$U/lib
export CMAKE_PREFIX_PATH=$S:$B/extra:$Q:$U
export PATH="$Q/bin:$PATH" QT_PREFERRED_BINDING=PySide6
cmake -S "$B/source" -B "$B/build-host" -G Ninja -DCMAKE_PROJECT_TOP_LEVEL_INCLUDES="$R/scripts/unified/check-inputs.cmake" -DUSD_CONFIG_FILE="$S/pxrConfig.cmake" -DUSD_INCLUDE_DIR="$S/include" -DUSD_GENSCHEMA_SCRIPT="$S/bin/usdGenSchema" -DOPENSUBDIV_DIR="$S" -DTBB_DIR="$S/lib/cmake/TBB" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2 -fno-strict-aliasing -DNDEBUG" -DCMAKE_INSTALL_PREFIX=$H \
 -DHITCHCOCK_EXTRA="$B/extra" -DHITCHCOCK_QT_ROOT="$Q" -DHITCHCOCK_MODULES="$B/modules" -DHITCHCOCK_BINDINGS="$R/scripts/unified/bindings.cmake" -DQT_DIR="$Q/lib/cmake/Qt6" -DQt6_DIR="$Q/lib/cmake/Qt6" -DEMBREE_LIBRARY="$B/extra/lib/libembree3.so" -DEMBREE_INCLUDE_DIR="$B/extra/include" \
 -DOIIO_OpenImageIO_LIBRARY="$B/image/lib/libOpenImageIO.so" -DOIIO_OpenImageIO_Util_LIBRARY="$B/image/lib/libOpenImageIO_Util.so" \
 -Dpybind11_DIR=$B/modules/pybind11/share/cmake/pybind11 -Dshiboken_include_dir=$B/modules/shiboken6_generator/include -DUSD_ROOT=$S -DUSD_LIBRARY_DIR=$S/lib -DTBB_ROOT_DIR=$S -DIGL_ROOT=$D/src/igl -DILMBASE_INCLUDE_DIR=$U/include \
 -DPYTHON_EXECUTABLE=$P/bin/hitchcock-python -DPYTHON_INCLUDE_DIR=$P/include/python3.12 -DPYTHON_LIBRARY=$P/lib/libpython3.12.so \
 -DPython3_EXECUTABLE=$P/bin/hitchcock-python -DPython3_INCLUDE_DIR=$P/include/python3.12 -DPython3_LIBRARY=$P/lib/libpython3.12.so \
 -DBOOST_ROOT=$U -DBOOST_LIBRARYDIR=$L -DCMAKE_POLICY_DEFAULT_CMP0167=OLD -DDCC_PYSIDE_CMAKE_FIND=ON \
 -DSHIBOKEN_CLANG_INSTALL_DIR=$LLVM_INSTALL_DIR -DDCC_BUILD_ARNOLD_SUPPORT=OFF -DDCC_USD_FALLBACK_PROXY_BUILD_ARNOLD_USD=OFF \
 -DDCC_USD_FALLBACK_PROXY_BUILD_CYCLES=OFF -DDCC_BUILD_BULLET_PHYSICS=OFF -DDCC_BUILD_ANIM_ENGINE=OFF \
 -DDCC_BUILD_EXPRESSIONS_ENGINE=OFF -DDCC_NODE_EDITOR=OFF -DDCC_BUILD_CRASH_REPORTER=OFF -DDCC_BUILD_RENDER_VIEW=OFF -DDCC_INSTALL_ADS=OFF -DDCC_INSTALL_SENTRY=OFF \
 -DDCC_EMBEDDED_PYTHON_HOME=OFF -DWITH_LINKER_GOLD=OFF -DDCC_LANG=en \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_UV_EDITOR=OFF -DDCC_PACKAGE_OPENDCC_USD_EDITOR_PAINT_PRIMVAR_TOOL=OFF \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_SCULPT_TOOL=OFF -DDCC_PACKAGE_OPENDCC_USD_EDITOR_POINT_INSTANCER_TOOL=OFF \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_TEXTURE_PAINT_TOOL=OFF -DDCC_PACKAGE_OPENDCC_USD_EDITOR_BEZIER_TOOL=OFF \
 -DDCC_PACKAGE_OPENDCC_USD_EDITOR_LIVE_SHARE=OFF
if grep -Eq 'studio-deps/prefix|usd-96c1989-gcc12-py312' "$B/build-host/compile_commands.json"; then
    echo "Conflicting SDK in compile commands" >&2
    exit 2
fi
cmake --build "$B/build-host" --parallel "$JOBS" -- -k 12
cmake --install "$B/build-host"
