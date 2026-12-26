#!/bin/bash
set -euo pipefail
w=$(realpath "$1")
sdk=$PWD/.lab/h/sdk
py=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu
cmake=$PWD/.venv/lib/python3.12/site-packages/cmake/data/bin/cmake
export HOME=$w/home TMPDIR=$w/tmp PATH=$PWD/.venv/bin:/usr/local/cuda-12.8/bin:/usr/bin:/bin
cd "$w"
test "$(git -C cycles rev-parse HEAD)" = 7c48cb71e997a022595910549ab6c5a8bb6c0e8d
git -C cycles diff --exit-code HEAD
args=()
for flag in ALEMBIC EMBREE OPENIMAGEDENOISE OPENVDB NANOVDB OSL DEVICE_OPTIX DEVICE_HIP DEVICE_ONEAPI; do args+=("-DWITH_CYCLES_$flag=OFF"); done
"$cmake" -G Ninja -S cycles -B build -DPXR_ROOT="$sdk" -DCMAKE_PREFIX_PATH="$sdk;$w/libs/imath;$w/libs/openexr;$w/libs/openimageio;$w/libs/opencolorio;$w/libs/openjph;$w/libs/pugixml;$w/libs/fmt;$w/libs/zstd" \
 -DCMAKE_INSTALL_PREFIX="$w/install" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_BUILD_TYPE=Release \
 -DPYTHON_VERSION=3.12 -DPYTHON_ROOT_DIR="$py" -DWITH_LIBS_PRECOMPILED=OFF \
 -DWITH_CYCLES_NATIVE_ONLY=ON -DWITH_CYCLES_HYDRA_RENDER_DELEGATE=ON \
 -DWITH_CYCLES_DEVICE_CUDA=ON -DWITH_CYCLES_CUDA_BINARIES=OFF "${args[@]}" "${@:2}"
ninja -C build -j4 -v install
