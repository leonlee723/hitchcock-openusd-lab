#!/usr/bin/env bash
set -euxo pipefail
cd "$(dirname "$0")/.."
: "${LAB_PREFIX:?run through environments/core.sh}"
build=.lab/build/cuda128
nvcc --version
cmake -S experiments/phase00/cuda -B "$build" -G Ninja -DCMAKE_CUDA_ARCHITECTURES=86 \
    -DCMAKE_CUDA_COMPILER="$CUDACXX" -DCUDAToolkit_ROOT="$CUDA_HOME"
cmake --build "$build"
ldd "$build/cuda_probe"
lib=$(ldd "$build/cuda_probe" | awk '/libcudart.so.12 /{print $3}')
[[ $(readlink -f "$lib") == "$CUDA_HOME/"* ]]
"$build/cuda_probe"
