#!/bin/bash
# Run from the original checkout. No fetch, deployment, acceptance, or Git write.
set -euo pipefail
x=$(realpath "$(dirname "$0")")
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
o=$PWD/.lab/phase06r.rVv6mGQU
export PYTHONDONTWRITEBYTECODE=1 LAB_ROOT=$PWD
if [[ ${1:-} == verify ]];then exec "$p" -B "$x/check.py";fi
[[ ${1:-} == local-rebuild && -d ${2:-}/include && ${ALLOW_SERIAL_GPU:-} == yes ]]
sdk=$(realpath "$2")
(cd "$sdk"; sha256sum --quiet -c "$x/locks/optix.sha256")
test "$(df -B1 --output=avail .|tail -1)" -ge $((120*1024**3))
w=$(mktemp -d "$PWD/.lab/phase06r1.XXXXXXXX")
echo "$w"
mkdir "$w"/{home,tmp,audit}
export TMPDIR=$w/tmp
ulimit -c 0
bash "$x/protect.sh" "$w" entry >"$w/audit/protection.log"
"$p" -B "$x/../render06r/check.py"
"$p" -B "$x/../render06r/history.py"
bash "$x/restore.sh" "$w" >"$w/restore.log" 2>&1
touch "$w/approved"
"$p" -B "$x/jobs.py" "$w" dynamic3 q1 interop camera1 noMSAA dynamicSingle >"$w/jobs.log" 2>&1
for i in dynamic3 q1 camera1 noMSAA;do grep -qx "$i 0" "$w/jobs.log";done
test -s "$w/interop/interop.json"
bash "$x/prepare.sh" "$w" "$o"
bash "$x/../render06r/sdk.sh" "$w" "$x/rebake.py" "$w"
bash "$x/../render06r/exec.sh" "$w" >"$w/exec.log" 2>&1
bash "$x/../render06r/old.sh" "$w" >"$w/old.log" 2>&1
awk '$2!=$4 {exit 1}' "$w/old.log"
for i in second repeat mx2;do
 mkdir -p "$w/$i"/{home,tmp,libs}
 cp -a "$o"/libs/{fmt,imath,opencolorio,openexr,openimageio,openjph,pugixml,zstd} "$w/$i/libs/"
done
bash "$x/protect.sh" "$w" deps
py=$w/envs/SOURCE_PRISTINE/bin/python
for i in second repeat;do
 n=$w/$i
 test "$(df -B1 --output=avail .|tail -1)" -gt $((50*1024**3))
 bash -x "$x/build.sh" "$n" "$sdk" >"$n/build.log" 2>&1
 echo 0 >"$n/build.rc"
 bash "$x/launch.sh" "$n" >"$n/launch.log" 2>&1
done
bash "$x/mx-build.sh" "$w/mx2" >"$w/mx2/build.log" 2>&1
bash "$x/protect.sh" "$w" build
"$py" -B "$x/mx.py" "$w"
n=$w/second
PHASE_JOB="$n" .venv/bin/python -B -m pytest -p no:cacheprovider -q "$x/test_contract.py"
"$p" -B "$x/verify_buffers.py" "$n"
"$py" -B "$x/resource_test.py" "$n"
bash "$x/storm.sh" "$n"
bash "$x/gui.sh" "$n"
"$py" -B "$x/results.py" "$n" "$w/results"
"$py" -B "$x/uv_result.py" "$n" "$w/results"
"$py" -B "$x/calibrate.py" "$n"
"$py" -B "$x/bake.py" "$n"
"$py" -B "$x/sensor.py" "$w" "$w/sensor-default.json"
"$py" -B "$x/sensor.py" "$w" "$w/sensor-single.json" dynamicSingle
"$py" -B "$x/pair.py" "$w"
"$py" -B "$x/rebuild_check.py" "$w"
"$py" -B "$x/metrics.py" "$n"
bash "$x/protect.sh" "$w" regression
bash "$x/protect.sh" "$w" exit
