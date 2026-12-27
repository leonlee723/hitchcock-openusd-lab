#!/bin/bash
# Fresh read-only OpenDCC process. Never reload a user's active document.
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
root=$(realpath "$repo"/.lab/h/release.*/stage)
test -f "$root/manifest.json"
job=$(realpath "$1")
run=$(realpath "$2")
mkdir "$run"
host=$root/host
mkdir -p "$run/app/bin" "$run/home"
cp "$host/bin/dcc_base.bin" "$run/app/bin/"
for dir in lib plugin configs packages i18n;do ln -s "$host/$dir" "$run/app/";done
libs=$root/sdk/lib:$host/lib:$host/plugin/opendcc:$host/plugin/usd:$root/lib:$root/packages/PySide6:$root/packages/shiboken6
for dir in "$host"/packages/*/lib;do libs="$libs:$dir";done
cd "$run"
ulimit -c 0
timeout -k 5 90 env -i TMPDIR="$run/home" HOME="$run/home" CUDA_CACHE_PATH="$run/home/cuda" XDG_CACHE_HOME="$run/home/cache" PATH=/usr/bin:/bin LANG=C.UTF-8 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia PXR_WORK_THREAD_LIMIT=4 \
 PYTHONNOUSERSITE=1 PYTHONHOME="$root/runtimes/python" PYTHONDONTWRITEBYTECODE=1 \
 PYTHONPATH="$repo/experiments/world06b/gui:$root/src:$root/sdk/lib/python3.12/site-packages:$host/lib/python3.12/site-packages:$root/packages" \
 QT_PLUGIN_PATH="$root/plugins/qt" QT_PREFERRED_BINDING=PySide6 LD_LIBRARY_PATH="$libs" \
 OCIO="$repo/scripts/opendcc/studio.ocio" PXR_PLUGINPATH_NAME="$root/sdk/lib/usd:$root/sdk/plugin/usd" \
 HITCHCOCK_TRACE_PICK=1 OUT="$run" SCENE="$job" "$run/app/bin/dcc_base.bin" "$job"
test -s viewport.json
