#!/bin/bash
# Reproduce the logged upstream sm86 offline compilation outside the render deadline.
set -euo pipefail
cd "$1"
mkdir kernel
cd kernel
src=$PWD/../install/source
export HOME=$PWD TMPDIR=$PWD PATH=/usr/local/cuda-12.8/bin:/usr/bin:/bin
nvcc -arch=sm_86 --cubin "$src/kernel/device/cuda/kernel.cu" -o cycles_kernel_sm_86_124FFF6F669783D1B4B244F0AAC06466.cubin -std=c++17 -m64 --ptxas-options="-v" --use_fast_math -DNVCC -I"$src"
sha256sum *.cubin
