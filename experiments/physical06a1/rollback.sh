#!/bin/bash
# Restore the original reviewed pair in an independent environment.
set -euo pipefail
root=$1 lab=$2 base=$3
x=$(cd "$(dirname "$0")" && pwd)
py=$root/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
"$py" -B "$x/verify_source.py" "$base" pristine "$lab"
manifest=$lab/manifests/SOURCE_PRISTINE
test "$(sha256sum < "$manifest.json" |cut -d' ' -f1)" = "$(cat "$x/locks/SOURCE_PRISTINE.sha256")"
test "$(sha256sum < "$x/locks/runtime.lock"|cut -d' ' -f1)" = "$("$py" -c 'import json,sys;print(json.load(open(sys.argv[1]))["inputs"]["runtime_lock"])' "$manifest.json")"
target=$lab/envs/ROLLBACK/bin/python
uv(){ env -i HOME="$lab/home" PATH=/usr/bin:/bin UV_CACHE_DIR="$lab/uv" UV_PYTHON_DOWNLOADS=never "$root/.lab/p1/uv" --offline pip "$@"; }
uv install --python "$target" --no-index --no-deps --require-hashes --link-mode copy --reinstall -r "$manifest.requirements"
uv check --python "$target"
