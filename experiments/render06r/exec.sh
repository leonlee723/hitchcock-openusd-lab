#!/bin/bash
set -euo pipefail
lab=$PWD/.lab/compute05
d=$1/eval
mkdir "$d"
cp "$lab/run.vhcwc2lu/r1.usda" "$d/"
lib=$lab/sdk/lib:$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib:$lab/install/lib
cd "$d"
env -i PATH=/usr/bin:/bin HOME="$d" LD_LIBRARY_PATH="$lib" PXR_WORK_THREAD_LIMIT=4 \
  "$lab/install/bin/graph" steps "$d/r1.usda" "$lab/install/lib/schema"
for p in S*-?.bin;do cmp "$p" "$lab/run.vhcwc2lu/graph-steps/$p"; done
echo "identical $(ls S*-?.bin|wc -l)"
