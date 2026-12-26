#!/bin/bash
set -eu
h=$PWD/.lab/h
for name in A B motion quadrants cloth softstiffdrag; do
    echo "$name"
    env -i PATH=/usr/bin:/bin HOME="$PWD/.lab/physical06a/home" PXR_WORK_THREAD_LIMIT=4 \
        LD_LIBRARY_PATH="$h/sdk/lib:$h/py/cpython-3.12.16-linux-x86_64-gnu/lib" \
        "$h/sdk/bin/usdchecker" "$1/$name.usda"
done
