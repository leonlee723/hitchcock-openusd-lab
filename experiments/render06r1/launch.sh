#!/bin/bash
set -euo pipefail
n=$(realpath "$1")
w=$(dirname "$n")
x=$(realpath "$(dirname "$0")")
py=$w/envs/SOURCE_PRISTINE/bin/python
export HOME=$w/home TMPDIR=$w/tmp PYTHONDONTWRITEBYTECODE=1
test "$(cat "$n/build.rc")" = 0
if [[ ! -e $n/preflight.json ]];then bash "$x/stage.sh" "$n";fi
"$py" -B "$x/hardware.py" "$n"
if [[ $n == "$w/first" ]];then
 "$py" -B "$x/compare.py" "$n" CPU CUDA
else
 "$py" -B "$x/compare.py" "$n" CPU CUDA OPTIX
fi
if [[ $n == "$w/second" ]];then
 "$py" -B "$x/worker.py" "$n" base fixtures2/base.usda 0 CPU 320 180
 "$py" -B "$x/matrix.py" "$n"
 "$py" -B "$x/extended.py" "$n"
 "$py" -B "$x/negative.py" "$n"
fi
