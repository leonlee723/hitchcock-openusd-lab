#!/bin/bash
set -euo pipefail
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source scripts/unified/env.sh
w=$R/.lab/compute05
export S=$w/sdk CPATH=$w/sdk/include LD_LIBRARY_PATH="$w/sdk/lib:$P/lib:$L:$U/lib"
unset PYTHONPATH
ulimit -c 0
cmake -S experiments/compute05 -B "$w/lab" -G Ninja -DCMAKE_BUILD_TYPE=Release \
 -DCMAKE_CXX_FLAGS_RELEASE="-O2 -fno-strict-aliasing -DNDEBUG" -DSDK="$S" -DUSD="$R/.lab/src/usd" \
 -DCMAKE_PREFIX_PATH="$S" -DCMAKE_INSTALL_PREFIX="$w/install"
cmake --build "$w/lab" -j6 -v
cmake --install "$w/lab"
PXR_WORK_THREAD_LIMIT=4 ctest --test-dir "$w/lab" -V --output-on-failure
cd "$w/lab/tests/testExecUsdRecompilation"
"$P/bin/python3.12" -IB normalizeDotFiles.py *.dot
for f in baseline/*.out; do
    cmp "$f" "${f##*/}"
    echo "baseline match $f"
done
