#!/bin/bash
set -euo pipefail
w=$(realpath "$1")
job=$w/$2
s=$PWD/.lab/h/sdk
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu
libs=$(echo "$w"/libs/*/lib|tr ' ' :)
mkdir "$job"
cd "$job"
ulimit -c 0
export LC_ALL=C
exec timeout -k 3 180 env -i LD_LIBRARY_PATH="$s/lib:$p/lib:$libs:/usr/local/cuda-12.8/lib64" \
 PXR_PLUGINPATH_NAME="$w/install/hydra" PXR_WORK_THREAD_LIMIT=4 OMP_NUM_THREADS=4 \
 HOME="$job" TMPDIR="$job" CUDA_CACHE_PATH="$job/cuda" XDG_CACHE_HOME="$job/xdg" \
 CUDA_VISIBLE_DEVICES=0 CYCLES_LOGGING=1 CYCLES_LOGGING_LEVEL=info CYCLES_DEVICE="$3" \
 PATH=/usr/local/cuda-12.8/bin:/usr/bin:/bin /usr/bin/taskset -c 0-3 "$w/host" "$w/fixtures1/base.usda" /World/Cameras/Front 0 320 180 "$3" 8
