#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
group="$PWD/.lab/h"
if [[ -d runtimes/python ]]; then group=$PWD; fi
out=$(mktemp -d)
echo "work $out"
exec env -i PATH=/usr/bin:/bin HOME="$out" LANG=C.UTF-8 PXR_WORK_THREAD_LIMIT=4 \
 LD_LIBRARY_PATH="$group/sdk/lib:$group/extra/lib:$group/lib:$group/py/cpython-3.12.16-linux-x86_64-gnu/lib" \
 "$group/bin/native-stress" "$out/cycles" "${1:-1200}"
