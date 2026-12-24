#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$(realpath "$1")
out=$(mktemp -d)
echo "Benchmark $out"
if [[ -d $root/runtimes/python ]];then
    python=$(find "$root/runtimes/python/bin" -name 'python3.*' -type f -print -quit)
    lib="$root/lib"
else
    python="$root/usd-worker/bin/python"
    lib="$root/py/cpython-3.12.16-linux-x86_64-gnu/lib"
fi
/usr/bin/time -f 'wall=%e peakKiB=%M exit=%x' env -i PATH=/usr/bin:/bin HOME="$out" PXR_WORK_THREAD_LIMIT=4 \
 LD_LIBRARY_PATH="$root/sdk/lib:$lib" "$python" -I -B -S scripts/unified/bench/stage.py "$root" "$out"
