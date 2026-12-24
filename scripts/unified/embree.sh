#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-4}" bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
export CPLUS_INCLUDE_PATH=$S/include
cmake -S "$B/embree" -B "$B/build-embree" -G Ninja -DCMAKE_BUILD_TYPE=Release \
 -DCMAKE_INSTALL_PREFIX="$B/extra" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DTBB_ROOT="$S" \
 -DEMBREE_TASKING_SYSTEM=TBB -DEMBREE_TUTORIALS=OFF -DEMBREE_ISPC_SUPPORT=OFF \
 -DEMBREE_MAX_ISA=AVX2 -DCMAKE_PREFIX_PATH="$S"
grep -F "$S/lib/libtbb" "$B/build-embree/build.ninja" >/dev/null
cmake --build "$B/build-embree" -j "$JOBS"
cmake --install "$B/build-embree"
readelf -d "$B/extra/lib/libembree3.so" | grep 'libtbb.so.12'
