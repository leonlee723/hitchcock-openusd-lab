#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
export LD_LIBRARY_PATH=$Q/lib:$LD_LIBRARY_PATH
cmake -S "$B/ads" -B "$B/build-ads" -G Ninja -DADS_VERSION=4.3.1 -DBUILD_EXAMPLES=OFF \
 -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_INSTALL_LIBDIR=lib \
 -DCMAKE_INSTALL_PREFIX="$B/extra" -DCMAKE_PREFIX_PATH="$Q;$U" -DQT_VERSION_MAJOR=6 -DQt6_DIR="$Q/lib/cmake/Qt6"
cmake --build "$B/build-ads" -j 3
cmake --install "$B/build-ads"
