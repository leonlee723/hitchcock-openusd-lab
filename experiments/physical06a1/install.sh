#!/bin/bash
set -euo pipefail
# ROOT=reviewed project with managed Python and approved cache
root=$1
lab=$2
variant=$3
target=$lab/envs/$variant
x=$(cd "$(dirname "$0")" && pwd)
[[ $variant =~ ^(SOURCE_PRISTINE|SOURCE_CUSTOM|ROLLBACK|UPDATE|RESTORE)$ && ! -e $target ]]
py=$root/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
runuv(){
  env -i HOME="$lab/home" PATH=/usr/bin:/bin UV_PYTHON_DOWNLOADS=never UV_CACHE_DIR="$lab/uv" \
   "$root/.lab/p1/uv" --offline "$@"
}
mkdir -p "$lab/home"
runuv venv --python "$py" "$target"
args=(--python "$target/bin/python" --no-index --no-deps --require-hashes --link-mode copy)
runuv pip install "${args[@]}" --find-links "$root/.lab/physical06a/wheels" --find-links "$lab/wheels" -r "$x/locks/runtime.lock"
if [[ $# == 4 ]];then
  runuv pip install "${args[@]}" -r "$4"
  runuv pip check --python "$target/bin/python"
fi
