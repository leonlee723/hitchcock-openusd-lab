#!/bin/bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
cd "$repo"
root=$(.venv/bin/python -B -c 'import sys;sys.path.insert(0,"scripts/opendcc");from managed_world import release;print(release())')
run=$(realpath "$1")
[[ "$run" = "$(git rev-parse --path-format=absolute --git-common-dir | xargs dirname)/.lab/phase06b1-closeout."*/legacy-* ]] || exit 2
mkdir "$run"
job=$run/legacy.usda
printf '#usda 1.0\n( upAxis = "Y" )\n' >"$job"
host=$root/host
mkdir -p "$run/app/bin" "$run/home"
cp "$host/bin/dcc_base.bin" "$run/app/bin/"
for dir in lib plugin configs packages i18n;do ln -s "$host/$dir" "$run/app/";done
libs=$root/sdk/lib:$host/lib:$host/plugin/opendcc:$host/plugin/usd:$root/lib:$root/packages/PySide6:$root/packages/shiboken6
for dir in "$host"/packages/*/lib;do libs="$libs:$dir";done
cd "$run"
ulimit -c 0
timeout -k 5 "${WINDOW_TIMEOUT:-220}" env -i TMPDIR="$run/home" HOME="$run/home" CUDA_CACHE_PATH="$run/home/cuda" XDG_CACHE_HOME="$run/home/cache" PATH=/usr/bin:/bin LANG=C.UTF-8 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia PXR_WORK_THREAD_LIMIT=4 \
 PYTHONNOUSERSITE=1 PYTHONHOME="$root/runtimes/python" PYTHONDONTWRITEBYTECODE=1 \
 PYTHONPATH="$repo/experiments/world06b1_closeout/legacy:$root/src:$root/sdk/lib/python3.12/site-packages:$host/lib/python3.12/site-packages:$root/packages" \
 QT_PLUGIN_PATH="$root/plugins/qt" QT_PREFERRED_BINDING=PySide6 LD_LIBRARY_PATH="$libs" \
 OCIO="$repo/scripts/opendcc/studio.ocio" PXR_PLUGINPATH_NAME="$root/sdk/lib/usd:$root/sdk/plugin/usd" \
 SCENE="$job" "$run/app/bin/dcc_base.bin" "$job"
test -s done.json
