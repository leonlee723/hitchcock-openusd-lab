#!/bin/bash
set -euo pipefail
w=$PWD/.lab/compute05
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib
for b in "$w"/install/{bin/*,lib/*.so} "$w"/sdk/lib/libusd_{execUsd,usdExecImaging}.so; do
    echo "$b"
    deps=$(env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$w/sdk/lib:$p:$w/install/lib" ldd -r "$b")
    echo "$deps"
    if grep -Eq 'undefined symbol|not found|/\.lab/(h/sdk|compute04)/' <<<"$deps"; then exit 1; fi
done
