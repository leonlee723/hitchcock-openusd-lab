#!/bin/bash
set -euo pipefail
root=$1 lab=$2 variant=$3 q=$4 g=$5
x=$(cd "$(dirname "$0")" && pwd)
python="$root/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12"
manifest="$lab/manifests/$variant"
mkdir -p "$lab/manifests"
"$python" -B "$x/source_identity.py" "$root" "$lab" "$variant" "$manifest.json" "$q" "$g"
# Separate trust decision: never update a prior pin silently.
pin=$x/locks/$variant.sha256
test ! -e "$pin"
(set -C; sha256sum < "$manifest.json" | cut -d' ' -f1 > "$pin")
envpy=$lab/envs/$variant/bin/python
if [[ ! -e "$envpy" ]]; then
  bash "$x/install.sh" "$root" "$lab" "$variant" "$manifest.requirements"
else
  uv(){ env -i HOME="$lab/home" PATH=/usr/bin:/bin UV_PYTHON_DOWNLOADS=never UV_CACHE_DIR="$lab/uv" "$root/.lab/p1/uv" --offline pip "$@"; }
  uv install --python "$envpy" --no-index --no-deps --require-hashes --link-mode copy -r "$manifest.requirements"
  uv check --python "$envpy"
fi
