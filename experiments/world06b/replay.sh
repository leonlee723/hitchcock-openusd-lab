#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$here/../..")
lab=$(realpath "$1")
[[ $lab == */.lab/phase06b.* && -d "$lab/tmp" && -d "$lab/home" ]]
export PYTHONDONTWRITEBYTECODE=1 TMPDIR=$lab/tmp
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
export HOME=$lab/home
exec "${WORLD_ANALYSIS_PYTHON:?provide an audited interpreter with Pillow and numpy}" -B "$here/replay.py" "$lab" "${2:-1}"
