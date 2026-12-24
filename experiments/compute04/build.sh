#!/bin/bash
set -euo pipefail
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source scripts/unified/env.sh
x=experiments/compute04
w=$R/.lab/compute04
mkdir -p "$w"
bash scripts/unified/worker.sh probe >"$w/sdk.json"
cmake -G Ninja -S "$x" -B "$w/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2 -fno-strict-aliasing -DNDEBUG" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DH="$B" -DD="$D" -DCMAKE_PREFIX_PATH="$S" -DCMAKE_INSTALL_PREFIX="$w/install"
libs="$S/lib:$B/host/lib:$B/host/plugin/opendcc:$B/host/plugin/usd:$B/extra/lib:$B/image/lib:$Q/lib:$P/lib:$B/runtime/PySide6:$B/runtime/shiboken6:$L:$U/lib"
LD_LIBRARY_PATH="$libs" cmake --build "$w/build" -j2 -v
cmake --install "$w/build"
ulimit -c 0
env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$libs" "$w/install/bin/host-query" >"$w/host.maps"
head -2 "$w/host.maps"
env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$S/lib" "$w/install/bin/geometry" >"$w/geometry.maps"
head -2 "$w/geometry.maps"
