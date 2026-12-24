#!/bin/bash
# Test extracted runtimes in isolation against the generated stage benchmark.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$(realpath "$1")
scene=$(realpath "$2")
[[ $scene == /tmp/tmp.*/16/scene.usdc || $scene == /tmp/tmp.*/40/scene.usdc ]]
run=$(mktemp -d)
echo "Viewport $run"
host=$root/host
abi=3.12
binding=PySide6
if [[ -f "$root/runtimes/python/bin/python3.10" ]];then abi=3.10;binding=PySide2;fi
mkdir -p "$run/app/bin" "$run/home"
cp "$host/bin/dcc_base.bin" "$run/app/bin/"
for dir in lib plugin configs packages i18n;do ln -s "$host/$dir" "$run/app/";done
libs=$root/sdk/lib:$host/lib:$host/plugin/opendcc:$host/plugin/usd:$root/lib:$root/packages/PySide6:$root/packages/shiboken6
for dir in "$host"/packages/*/lib;do libs="$libs:$dir";done
repo=$PWD
cd "$run"
ulimit -c 0
/usr/bin/time -f 'wall=%e peakKiB=%M exit=%x' timeout -k 5 100 env -i HOME="$run/home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia PXR_WORK_THREAD_LIMIT=4 \
 PYTHONNOUSERSITE=1 PYTHONHOME="$root/runtimes/python" PYTHONDONTWRITEBYTECODE=1 \
 PYTHONPATH="$repo/scripts/unified/bench:$root/sdk/lib/python$abi/site-packages:$host/lib/python$abi/site-packages:$root/packages" \
 QT_PLUGIN_PATH="$root/plugins/qt" QT_PREFERRED_BINDING="$binding" LD_LIBRARY_PATH="$libs" \
 OCIO="$repo/scripts/opendcc/studio.ocio" PXR_PLUGINPATH_NAME="$root/sdk/lib/usd:$root/sdk/plugin/usd" \
 BENCH_DIR="$run" START_NS="$(date +%s%N)" "$run/app/bin/dcc_base.bin" "$scene"
cat "$run/times.json"
