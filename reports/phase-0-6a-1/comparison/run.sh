set -eu
source "$(dirname "$0")/../regression/paths.sh"
test "$(cat "$w/Q1.rc" "$w/Q2.rc" "$w/screen1.rc" |paste -sd,)" = 0,0,0
cd "$R"
$p -B "$x/fresh.py" "$w" screen-cache >$w/archived.log
nvidia-smi --query-gpu=name,driver_version,memory.used,pstate,temperature.gpu,utilization.gpu --format=csv >$w/before-matrix
date
$p -B "$x/matrix.py" "$R" "$w" measure >"$w/measure.log" 2>&1 || { echo $? > "$w/measure.rc";exit 1; }
echo 0 > "$w/measure.rc"
date
bash "$x/consume.sh" "$w" >"$w/consumer.log" 2>&1 || { echo $? > "$w/consumer.rc";exit 1; }
echo 0 > "$w/consumer.rc"
date
