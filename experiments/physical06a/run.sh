#!/bin/bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
w=$repo/.lab/physical06a
x=$repo/experiments/physical06a
cuda=/usr/local/cuda-12.8
actor=$1; shift
case "$actor" in gen|nw) ;; *) exit 2;; esac
h=$w/home-$actor
mkdir -p "$h"
ulimit -c 0
exec env -i HOME="$h" PATH="$cuda/bin:/usr/bin:/bin" LANG=C.UTF-8 PYTHONNOUSERSITE=1 \
 CUDA_PATH="$cuda" CUDA_HOME="$cuda" LD_LIBRARY_PATH="$cuda/lib64" CUDA_VISIBLE_DEVICES=0 \
 PXR_WORK_THREAD_LIMIT=4 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=4 \
 PYOPENGL_PLATFORM=egl MPLBACKEND=Agg __NV_PRIME_RENDER_OFFLOAD=1 \
 "$w/$actor/bin/python" -Bs "$x/$1" "${@:2}"
