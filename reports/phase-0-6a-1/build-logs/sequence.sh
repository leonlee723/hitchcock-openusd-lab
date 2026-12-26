set -eu
source "$(dirname "$0")/../regression/paths.sh"
until test -f "$w/Q1.rc";do sleep 15;done
test "$(cat "$w/Q1.rc")" = 0
bash "$x/pair.sh" "$R" "$w" SOURCE_CUSTOM Q1 G1 >"$w/custom-pair.log" 2>&1
echo 'custom pair ok'
while [[ ! -f "$w/screen0.rc" ]];do sleep 15;done
test "$(cat "$w/screen0.rc")" = 0
"$p" -B "$x/matrix.py" "$R" "$w" screen SOURCE_CUSTOM >"$w/screen1.log" 2>&1 &
child=$!
/usr/bin/time -v -o "$w/Q2.time" bash "$x/incremental.sh" "$R" "$w" "$(cat $w/update)" >"$w/Q2.log" 2>&1 || { echo $? > "$w/Q2.rc";exit 1; }
echo 0 >"$w/Q2.rc"
bash "$x/pair.sh" "$R" "$w" UPDATE Q2 G2 >"$w/update-pair.log" 2>&1
echo 'update pair ok'
wait "$child" || { echo $? > "$w/screen1.rc";exit 1; }
echo 0 > "$w/screen1.rc"
echo 'screen passed'
