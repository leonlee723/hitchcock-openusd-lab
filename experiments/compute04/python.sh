#!/bin/bash
set -eu
b=$PWD/.lab/h
exec env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$PWD/.lab/compute04" \
 LD_LIBRARY_PATH="$b/sdk/lib:$b/py/cpython-3.12.16-linux-x86_64-gnu/lib" \
 "$b/usd-worker/bin/python" -I -B -S "$PWD/experiments/compute04/usd.py" "$@"
