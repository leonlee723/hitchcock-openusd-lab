#!/bin/bash
set -eu
h=$PWD/.lab/h
s=$h/sdk
p=$h/py/cpython-3.12.16-linux-x86_64-gnu
exec env -i PATH=/usr/bin:/bin HOME="$PWD/.lab/physical06a/home" LANG=C.UTF-8 PXR_WORK_THREAD_LIMIT=4 LD_LIBRARY_PATH="$s/lib:$p/lib" PYTHONPATH="$s/lib/python3.12/site-packages" "$h/usd-worker/bin/python" -Bs "$@"
