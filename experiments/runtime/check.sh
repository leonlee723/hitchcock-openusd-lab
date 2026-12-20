#!/bin/bash
# After bootstrap: no downloads, no global uv/python on PATH, no model traffic.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
home=${HITCHCOCK_HOME:-"$root/.lab/p1"}
scratch=$(mktemp -d "$root/.lab/runtime-check.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
mkdir "$scratch/path"
for name in dirname uname mkdir sha256sum; do
    ln -s "$(command -v "$name")" "$scratch/path/$name"
done
cli() {
    env -i HOME="$scratch" PATH="$scratch/path" HITCHCOCK_HOME="$home" UV_OFFLINE=1 \
        "$root/hitchcock" "$@"
}
cli bootstrap >"$scratch/first"
cli bootstrap >"$scratch/second"
diff -u "$scratch/first" "$scratch/second"
cat "$scratch/second"
for id in py312 py313 core openhands; do
    cli runtime run "$id" -c 'import sys;print(sys.executable,sys.version.split()[0],sys.prefix)'
done
cli runtime sync core
cli runtime sync openhands
cli runtime doctor
for id in core openhands; do
    # Network namespace for the test fixture only. The SDK model is a replay.
    env -i HOME=/tmp PATH=/usr/bin:/bin HITCHCOCK_HOME="$home" UV_OFFLINE=1 \
        /usr/bin/bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
        "$root/hitchcock" runtime run "$id" experiments/runtime/sdk_smoke.py "$id"
done
# Hide one package's metadata only in the test process.
metadata=("$home"/envs/core/lib/python*/site-packages/watchdog-*.dist-info)
test -d "${metadata[0]}"
if env -i HOME=/tmp PATH=/usr/bin:/bin HITCHCOCK_HOME="$home" UV_OFFLINE=1 \
    /usr/bin/bwrap --unshare-net --ro-bind / / --bind "$home" "$home" --dev /dev \
    --proc /proc --tmpfs /tmp --tmpfs "${metadata[0]}" \
    "$root/hitchcock" runtime doctor core >"$scratch/fault" 2>&1; then
    echo "doctor accepted broken metadata" >&2
    exit 1
fi
grep 'watchdog.*METADATA' "$scratch/fault"
cli runtime doctor core
