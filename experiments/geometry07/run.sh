#!/bin/bash
# Run from the candidate checkout, with an unused label in the phase lab.
set -euo pipefail
b=$(realpath "$1")
tag=${2:-final}
[[ $PWD == "$b/worktree" && $tag =~ ^[a-zA-Z0-9_-]+$ ]]
e=experiments/geometry07
r=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH="$PWD/src:$PWD/.lab/h/runtime"
run(){ local id=$1;shift;bash "$b/run" "$tag-$id" "$@"; }
run build timeout 300 bash "$e/build.sh" "$r/.lab/studio-deps"
run values timeout 180 .venv/bin/python -B -m pytest -s -q -p no:cacheprovider "$e/test_values.py" --junitxml="$b/$tag-values.xml"
run reference .venv/bin/python -B "$e/probe.py" "$b/golden.npz"
run native .venv/bin/python -B "$e/native.py"
run physical timeout 120 bash experiments/render06r/sdk.sh "$b" "$e/physical.py" "$b/$tag-physical"
run assets timeout 180 bash experiments/render06r/sdk.sh "$b" "$e/assets.py" "$b/$tag-assets"
