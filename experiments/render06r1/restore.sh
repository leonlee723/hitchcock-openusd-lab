#!/bin/bash
set -euo pipefail
root=$PWD
lab=$(realpath "$1")
[[ $lab == "$root"/.lab/phase06r1.???????? && ! -e "$lab/envs" ]]
src=$root/.lab/physical061
x=$root/experiments/physical06a1
v=SOURCE_PRISTINE
target=$lab/envs/$v
export TMPDIR=$lab/tmp HOME=$lab/home
mkdir "$lab/manifests" "$lab/abi"
cp "$src/abi/libz3.so.4" "$lab/abi/"
cp "$src/manifests/$v.json" "$lab/manifests/"
test "$(sha256sum "$lab/manifests/$v.json"|cut -d' ' -f1)" = "$(cat "$x/locks/$v.sha256")"
(cd "$src"; cp --parents Q0d/dist/*.whl G0/dist/*.whl "$lab")
sed "s|$src/|$lab/|g" "$src/manifests/$v.requirements" > "$lab/install.txt"
py=$root/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
runuv(){
 env -i HOME="$HOME" TMPDIR="$TMPDIR" PATH=/usr/bin:/bin UV_PYTHON_DOWNLOADS=never UV_CACHE_DIR="$lab/uv" "$root/.lab/p1/uv" --offline "$@"
}
runuv venv --python "$py" "$target"
args=(--python "$target/bin/python" --no-index --no-deps --require-hashes --link-mode copy)
runuv pip install "${args[@]}" --find-links "$root/.lab/physical06a/wheels" --find-links "$src/wheels" -r "$x/locks/runtime.lock"
runuv pip install "${args[@]}" -r "$lab/install.txt"
runuv pip check --python "$target/bin/python"
find "$target" -type l -printf '%p %l\n'
test -z "$(find "$target" -type f -links +1 -print -quit)"
! grep -rIl '/.lab/physical06' "$target/bin" | grep .
