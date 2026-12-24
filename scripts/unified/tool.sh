#!/bin/bash
set -eu
[[ $1 == usdrecord || $1 == usdchecker || $1 == usdcat ]] || exit 2
root=$(cd "$(dirname "$0")/../.." && pwd)
bash "$root/scripts/unified/worker.sh" probe >/dev/null
sdk=$root/.lab/h/sdk
usr=$root/.lab/studio-deps/root/usr
lib=$usr/lib/x86_64-linux-gnu
b=$root/.lab/h
qt=$b/qt/6.8.3/gcc_64
name=$1
shift
args=("$sdk/bin/$name")
if head -c 2 "$sdk/bin/$name" | grep -q '#!'; then
    args=("$root/.lab/h/usd-worker/bin/python" -B "$sdk/bin/$name")
fi
exec env -i HOME="$root/.lab/h" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONNOUSERSITE=1 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia \
 LD_LIBRARY_PATH="$sdk/lib:$qt/lib:$b/py/cpython-3.12.16-linux-x86_64-gnu/lib:$b/runtime/PySide6:$b/runtime/shiboken6:$lib" QT_PLUGIN_PATH="$qt/plugins" \
 PYTHONPATH="$sdk/lib/python3.12/site-packages:$b/runtime" "${args[@]}" "$@"
