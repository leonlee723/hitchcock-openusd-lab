#!/bin/bash
# Derived from scripts/unified/viewport.sh. Only local validated job artifacts.
set -euo pipefail
repo=$PWD
root=$repo/.lab/h/release.T2sEL9k6/stage
[[ $1 =~ ^job\.[a-zA-Z0-9]{8}$ ]] || exit 2
job=$repo/.lab/compute04/$1
.venv/bin/python -IB - "$job" "$root" <<'PY'
from pathlib import Path
import json,sys,hashlib
job,root=map(Path,sys.argv[1:])
assert job.resolve()==job
meta=json.loads((job/"manifest.json").read_text())
assert meta["task"]==job.name and meta["verification"]["status"]=="PASS"
assert meta["input"]["sdk"]==json.loads((root/"manifest.json").read_text())["build_id"]
for name in ("control.usda","baked.usdc"):
    path=job/name
    assert path.resolve()==path and path.is_file()
    assert hashlib.sha256(path.read_bytes()).hexdigest()==next(a["sha256"] for a in meta["artifacts"] if a["path"]==name)
PY
run=$(mktemp -d "$job/view.XXXXXXXX")
echo "Viewport $run"
host=$root/host
mkdir -p "$run/app/bin" "$run/home"
cp "$host/bin/dcc_base.bin" "$run/app/bin/"
for dir in lib plugin configs packages i18n;do ln -s "$host/$dir" "$run/app/";done
libs=$root/sdk/lib:$host/lib:$host/plugin/opendcc:$host/plugin/usd:$root/lib:$root/packages/PySide6:$root/packages/shiboken6
for dir in "$host"/packages/*/lib;do libs="$libs:$dir";done
cd "$run"
ulimit -c 0
timeout -k 5 120 env -i HOME="$run/home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia PXR_WORK_THREAD_LIMIT=4 \
 PYTHONNOUSERSITE=1 PYTHONHOME="$root/runtimes/python" PYTHONDONTWRITEBYTECODE=1 \
 PYTHONPATH="$repo/experiments/compute04/gui:$root/src:$root/sdk/lib/python3.12/site-packages:$host/lib/python3.12/site-packages:$root/packages" \
 QT_PLUGIN_PATH="$root/plugins/qt" QT_PREFERRED_BINDING=PySide6 LD_LIBRARY_PATH="$libs" \
 OCIO="$repo/scripts/opendcc/studio.ocio" PXR_PLUGINPATH_NAME="$root/sdk/lib/usd:$root/sdk/plugin/usd" \
 HITCHCOCK_TRACE_PICK=1 OUT="$run" "$run/app/bin/dcc_base.bin" "$job/control.usda"
cat "$run/viewport.json"
