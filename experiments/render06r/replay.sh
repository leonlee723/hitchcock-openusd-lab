#!/bin/bash
# Explicit replay on the same machine with network, compute and foreground GUI authorized.
set -euo pipefail
ulimit -c 0
x=$PWD/experiments/render06r
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
w=$(realpath "$1")
[[ $w == "$PWD"/.lab/phase06r.* && -d "$w" && -z $(ls -A "$w") ]]
echo "Replay: $w"
mkdir "$w/home" "$w/tmp"
export TMPDIR=$w/tmp
exec > "$w/replay.log" 2>&1
set -x
test "$(df -B1 --output=avail . | tail -1)" -gt 128849018880
cp reports/phase-0-6r/baseline.sha256 "$w/"
bash "$x/regress.sh" "$w"
bash "$x/inventory.sh" "$w/start"
"$p" -B "$x/history.py"
bash "$x/restore.sh" "$w"
bash "$x/sdk.sh" "$w" "$x/imports.py" "$w/scenes0"
touch "$w/approved"
for pair in 'camera1 camera' 'q1 bridge' 'dynamic1 sim' 'noMSAA camera';do
 read -r name task <<< "$pair"
 "$p" -B "$x/physics.py" "$w" "$name" "$task"
done
check_old(){
 bash "$x/inventory.sh" "$w/$1"
 cmp "$w/start.sha" "$w/$1.sha"
 cmp "$w/start.stat" "$w/$1.stat"
}
check_old smoke
bash "$x/source.sh" "$w"
bash "$x/deps.sh" "$w"
bash "$x/build.sh" "$w" -DCMAKE_PROJECT_INCLUDE="$x/compat.cmake" -DHITCH_CLANG="$x/clang.sh"
bash "$x/host.sh" "$w"
bash "$x/host.sh" "$w" hostRefine
bash "$x/sdk.sh" "$w" "$x/fixtures.py" "$w" fixtures2
mkdir -p "$w/settings/exec"
cp "$w/fixtures2/"*.usdc "$w/settings/exec/"
for d in scenes0 settings;do bash "$x/sdk.sh" "$w" "$x/light.py" "$w/$d";done
bash "$x/sdk.sh" "$w" "$x/validate.py" "$w"
bash "$x/sdk.sh" "$w" "$x/extra.py" "$w"
py=$w/envs/SOURCE_PRISTINE/bin/python
render(){ "$py" -B "$x/worker.py" "$w" "$@"; }
render base fixtures2/base.usda 0 CPU 320 180
"$py" -B "$x/matrix.py" "$w"
"$py" -B "$x/negative.py" "$w"
bash "$x/exec.sh" "$w"
bash "$x/old.sh" "$w"
bash "$x/gui.sh" "$w"
bash "$x/storm.sh" "$w"
for m in candidate-red candidate-blue candidate-flat preview-red preview-blue; do
 render "$m" regression/mat.00000001/$m.usda 0 CPU 336 192 || echo "$m exit=$?"
done
for m in tilt instmesh instcontrol cage rounded far near focusOff points; do
 render "$m" extra/$m.usda 0 CPU 320 180
done
render points1 extra/points.usda 1 CPU 320 180
bash "$x/kernel.sh" "$w"
bash "$x/gpu.sh" "$w"
"$py" -B "$x/metrics.py" "$w"
"$p" -B "$x/trace.py" "$w"
check_old exit
"$p" -B "$x/history.py"
bash "$x/regress.sh" "$w"
