#!/bin/bash
set -euo pipefail
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source scripts/unified/env.sh
w="$R/.lab/compute04"
tmp=$(mktemp -d "$w/timing.XXXXXXXX")
echo "$tmp"
ulimit -c 0
for target in geometry host-query; do
    libs="$S/lib"
    if [[ $target == host-query ]]; then
        libs+=":$B/host/lib:$B/host/plugin/opendcc:$B/host/plugin/usd:$B/extra/lib:$B/image/lib:$Q/lib:$P/lib:$B/runtime/PySide6:$B/runtime/shiboken6:$L:$U/lib"
    fi
    echo "$target"
    for i in 1 2 3; do
        log="$tmp/$target.$i"
        /usr/bin/time -f 'wall_s=%e peak_KiB=%M' env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$libs" \
            LD_DEBUG=statistics PXR_WORK_THREAD_LIMIT=4 "$w/install/bin/$target" >"$log.maps" 2>"$log.time"
        head -2 "$log.maps"
        grep -E 'startup time|time needed to load|wall_s' "$log.time"
    done
done
/usr/bin/time -f 'wall_s=%e peak_KiB=%M' bash experiments/compute04/material.sh "$tmp"
