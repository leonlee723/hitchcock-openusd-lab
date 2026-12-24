#!/bin/bash
# Each launch has an independent package directory. The install remains read-only.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
if [[ -d "$root/runtimes/python" ]]; then
    data=${HITCHCOCK_DATA:-"$HOME/.local/share/Hitchcock"}
    sdk="$root/sdk"
    install="$root/host"
    plugins="$root/plugins/qt"
    home="$root/runtimes/python"
    modules="$root/packages"
    libs="$root/lib"
else
    data="$root/.lab"
    sdk="$root/.lab/h/sdk"
    install="$root/.lab/h/host"
    deps="$root/.lab/studio-deps"
    usr="$deps/root/usr"
    lib="$usr/lib/x86_64-linux-gnu"
    home=$root/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu
    qt=$root/.lab/h/qt/6.8.3/gcc_64
    modules="$root/.lab/h/runtime"
    plugins="$qt/plugins"
    libs="$root/.lab/h/extra/lib:$root/.lab/h/image/lib:$qt/lib:$home/lib:$lib:$usr/lib"
fi
[[ $data == /* ]] || exit 2
[[ -x "$install/bin/dcc_base.bin" ]] || { echo "BLOCKED: missing $install/bin/dcc_base.bin" >&2; exit 2; }
task=${1:-}
mode=${2:-interactive}
[[ $task =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$ && $task != publish ]] || exit 2
[[ $mode == interactive || $mode == host || $mode == bridge || $mode == unified || $mode == author ]] || exit 2
# The CLI validates the two layers, workspace, links and composition before GUI access.
scene=work.usda
if [[ $mode == author ]]; then
    check=$(printf '{"request_id":"preflight","workspace":"%s","version":"2","capability_id":"author.read","parameters":{}}' "$task" | ./hitchcock dcc)
    echo "$check"
    [[ $check =~ \"root\"[[:space:]]*:[[:space:]]*\"(rev-[0-9a-f]{32}\.usda)\" ]] || exit 2
    scene=${BASH_REMATCH[1]}
else
printf '{"request_id":"preflight","workspace":"%s","version":"1","capability_id":"scene.inspect","parameters":{}}' "$task" | ./hitchcock dcc
fi
run=$(mktemp -d "$data/studio.XXXXXXXX")
echo "Studio run $run"
mkdir "$run/home" "$run/app" "$run/app/bin" "$run/app/packages"
cp "$install/bin/dcc_base.bin" "$run/app/bin/"
for item in lib plugin configs icons i18n materialx; do
    if [[ -d "$install/$item" ]]; then ln -s "$install/$item" "$run/app/$item"; fi
done
for item in "$install"/packages/*; do
    [[ ${item##*/} == hitchcock ]] || ln -s "$item" "$run/app/packages/"
done
if [[ $mode != host ]]; then ln -s "$root/studio/packages/hitchcock" "$run/app/packages/hitchcock"; fi
for directory in "$install"/packages/*/lib; do
    if [[ -d "$directory" ]]; then libs="$libs:$directory"; fi
done
python="$root/src:$sdk/lib/python3.12/site-packages:$install/lib/python3.12/site-packages:$modules"
args=()
if [[ $mode != interactive ]]; then
    hook=opendcc
    [[ $mode != unified && $mode != author ]] || hook=unified
    python="$root/scripts/$hook/gui:$python"
    args=(timeout -k 5s 75s)
fi
cd "$run"
ulimit -c 0
exec env -i HOME="$run/home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
 DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
 __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia \
 PYTHONNOUSERSITE=1 PYTHONHOME="$home" PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$python" \
 QT_PLUGIN_PATH="$plugins" QT_PREFERRED_BINDING=PySide6 \
 OCIO="$root/scripts/opendcc/studio.ocio" PXR_PLUGINPATH_NAME="$sdk/lib/usd:$sdk/plugin/usd" \
 LD_LIBRARY_PATH="$sdk/lib:$install/lib:$install/plugin/opendcc:$install/plugin/usd:$modules/PySide6:$modules/shiboken6:$modules/numpy.libs:$libs" \
 HITCHCOCK_DATA="$data" HITCHCOCK_TRACE_PICK=1 HITCHCOCK_EVIDENCE="$run" HITCHCOCK_MODE="$mode" HITCHCOCK_ROOT="$root" HITCHCOCK_SMOKE="$task" \
 "${args[@]}" "$run/app/bin/dcc_base.bin" "$data/dcc/$task/$scene"
