#!/bin/bash
set -eu
lab=$(cd "$(dirname "$0")/../../.." && pwd)
h=$PWD/.lab/h
for name in A B motion; do
    echo "$name"
    env -i PATH=/usr/bin:/bin HOME="$lab/home-usd" PXR_WORK_THREAD_LIMIT=4 \
        LD_LIBRARY_PATH="$h/sdk/lib:$h/py/cpython-3.12.16-linux-x86_64-gnu/lib" \
        "$h/sdk/bin/usdchecker" "$1/$name.usda"
done
