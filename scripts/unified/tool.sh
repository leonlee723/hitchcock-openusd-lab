#!/bin/bash
set -eu
[[ $1 == usdrecord || $1 == usdchecker || $1 == usdcat ]] || exit 2
root=$(cd "$(dirname "$0")/../.." && pwd)
bash "$root/scripts/unified/worker.sh" probe >/dev/null
sdk=$root/.lab/u/sdk
usr=$root/.lab/studio-deps/root/usr
lib=$usr/lib/x86_64-linux-gnu
name=$1
shift
args=("$sdk/bin/$name")
if head -c 2 "$sdk/bin/$name" | grep -q '#!'; then
    args=("$root/.lab/u/worker/bin/python" -B "$sdk/bin/$name")
fi
exec env -i HOME="$root/.lab/u" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONNOUSERSITE=1 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia \
 LD_LIBRARY_PATH="$sdk/lib:$lib" QT_PLUGIN_PATH="$lib/qt5/plugins" \
 PYTHONPATH="$sdk/lib/python3.10/site-packages:$usr/lib/python3/dist-packages" "${args[@]}" "$@"
