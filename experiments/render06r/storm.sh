#!/bin/bash
set -euo pipefail
b=$PWD/.lab/h
sdk=$b/sdk
if [[ $1 == candidate ]];then sdk=$PWD/.lab/compute04/feature/sdk;fi
qt=$b/qt/6.8.3/gcc_64
usr=$PWD/.lab/studio-deps/root/usr
ulimit -c 0
env -i LANG=C.UTF-8 PATH=/usr/bin:/bin HOME="$1/home" TMPDIR="$1/tmp" C04_SDK="$sdk" \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia QT_PLUGIN_PATH="$qt/plugins" \
 LD_LIBRARY_PATH="$sdk/lib:$qt/lib:$b/py/cpython-3.12.16-linux-x86_64-gnu/lib:$b/runtime/PySide6:$b/runtime/shiboken6:$usr/lib/x86_64-linux-gnu" \
 PYTHONPATH="$sdk/lib/python3.12/site-packages:$b/runtime" PXR_WORK_THREAD_LIMIT=4 \
 "$b/usd-worker/bin/python" -BS experiments/render06r/storm.py "$@"
