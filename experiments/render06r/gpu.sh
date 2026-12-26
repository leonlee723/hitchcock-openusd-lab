#!/bin/bash
set -euo pipefail
w=$1
ulimit -c 0
test ! -e "$w/kernel.lock"
sha256sum "$w"/kernel/*.cubin | cut -d' ' -f1 > "$w/kernel.lock"
for n in gpu2 gpu3; do
 "$w/envs/SOURCE_PRISTINE/bin/python" -B experiments/render06r/worker.py "$w" "$n" fixtures2/base.usda 0 CUDA 320 180
done
"$w/envs/SOURCE_PRISTINE/bin/python" -B experiments/render06r/worker.py "$w" gpu4 scenes0/SOURCE_PRISTINE/lit.usda 8 CUDA 960 540
nvidia-smi --query-compute-apps=pid,used_memory --format=csv
