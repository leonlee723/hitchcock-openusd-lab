#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
id=$(python -c 'from src.hitchcock.sdk_identity import BUILD_ID; print(BUILD_ID)')
cmake -S scripts/unified/probe -B "$B/build-probe" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2 -fno-strict-aliasing -DNDEBUG" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DTBB_ROOT="$S" -DEMBREE_ROOT="$B/extra" -DSDK="$S" -DEXPECTED_ID="$id" -DCMAKE_PREFIX_PATH="$S" -DCMAKE_INSTALL_PREFIX="$B"
cmake --build "$B/build-probe"
cmake --install "$B/build-probe"
