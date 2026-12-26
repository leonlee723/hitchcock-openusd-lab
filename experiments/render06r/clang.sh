#!/bin/bash
set -eu
shift
u=$(realpath "$(dirname "$0")/../../.lab/studio-deps/root/usr")
export LD_LIBRARY_PATH=$u/lib/x86_64-linux-gnu:$u/lib
exec "$u/bin/clang++-14" "$@"
