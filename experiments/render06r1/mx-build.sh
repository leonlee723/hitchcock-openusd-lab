#!/bin/bash
set -euo pipefail
x=$(realpath "$(dirname "$0")")
repo=$(realpath "$x/../..")
export LAB_ROOT=$PWD
w=$(realpath "$1")
[[ $w == "$PWD"/.lab/phase06r1.????????/* && ! -e $w/build && ! -e $w/install ]]
test "$(git -C "$repo" rev-parse HEAD:third_party/cycles)" = "$(cat "$x/locks/tree")"
git -C "$repo" diff --exit-code HEAD -- third_party/cycles
test -z "$(git -C "$repo" status --porcelain -uall -- third_party/cycles)"
(cd "$w/libs"; sha256sum --quiet -c "$x/../render06r/locks/libs.sha256")
opt=OFF
if [[ -n ${2:-} ]];then opt=ON; test -s "$2/include/optix.h"; (cd "$2"; sha256sum --quiet -c "$x/locks/optix.sha256"); fi
sdk=$PWD/.lab/compute04/feature/sdk
py=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu
cmake=$PWD/.venv/lib/python3.12/site-packages/cmake/data/bin/cmake
export HOME=$w/home TMPDIR=$w/tmp PATH=$PWD/.venv/bin:/usr/local/cuda-12.8/bin:/usr/bin:/bin
cd "$w"
args=()
for flag in ALEMBIC EMBREE OPENIMAGEDENOISE OPENVDB NANOVDB OSL DEVICE_HIP DEVICE_ONEAPI; do args+=("-DWITH_CYCLES_$flag=OFF"); done
"$cmake" -G Ninja -S "$repo/third_party/cycles" -B build -DCMAKE_CXX_LINKER_LAUNCHER="$x/linux-mx-link.sh" -DX11_Xt_INCLUDE_PATH="$LAB_ROOT/.lab/compute04/xt/usr/include" -DX11_Xt_LIB=/usr/lib/x86_64-linux-gnu/libXt.so.6 -DPXR_ROOT="$sdk" -DCMAKE_PREFIX_PATH="$sdk;$w/libs/imath;$w/libs/openexr;$w/libs/openimageio;$w/libs/opencolorio;$w/libs/openjph;$w/libs/pugixml;$w/libs/fmt;$w/libs/zstd" \
 -DCMAKE_INSTALL_PREFIX="$w/install" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_BUILD_TYPE=Release \
 -DPYTHON_VERSION=3.12 -DPYTHON_ROOT_DIR="$py" -DWITH_LIBS_PRECOMPILED=OFF \
 -DWITH_CYCLES_NATIVE_ONLY=ON -DWITH_CYCLES_HYDRA_RENDER_DELEGATE=ON \
 -DWITH_CYCLES_DEVICE_CUDA=OFF -DWITH_CYCLES_CUDA_BINARIES=OFF -DCYCLES_CUDA_BINARIES_ARCH=sm_86 -DWITH_CYCLES_DEVICE_OPTIX=$opt -DOPTIX_ROOT_DIR="${2:-}" -DCMAKE_PROJECT_INCLUDE="$x/compat.cmake" -DHITCH_CLANG="$x/clang.sh" "${args[@]}"
grep -qx "WITH_CYCLES_DEVICE_OPTIX:BOOL=$opt" build/CMakeCache.txt
if [[ ${CONFIG_ONLY:-0} == 1 ]]; then exit 0; fi
ninja -C build -j4 -v install
cd "$LAB_ROOT"
bash "$x/mx-host.sh" "$w"
bash "$x/mx-host.sh" "$w" hostRefine
