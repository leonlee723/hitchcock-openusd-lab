#!/bin/bash
# Run from the cache owner, with a fresh stage underneath a dedicated closeout.
set -euo pipefail
export CACHE=$PWD CLOSEOUT=$(realpath "$1") CHECKOUT=$(cd "$(dirname "$0")/../.." && pwd -P)
[[ $CLOSEOUT == "$CACHE"/.lab/phase07-closeout.* && $CLOSEOUT == "$1" ]]
case $2 in
 hard|hard2) [[ $CHECKOUT == "$CLOSEOUT/hardening" ]];;
 merge) [[ $CHECKOUT == "$CLOSEOUT/merge-review" ]];;
 main) [[ $CHECKOUT == "$CACHE" ]];;
 *) exit 2;;
esac
b=$CLOSEOUT/$2
w=$CHECKOUT
e=$w/experiments/geometry07
driver=$w/experiments/geometry07_closeout
mkdir "$b"
mkdir "$b"/{logs,tmp,home}
cp -r "$driver"/{run,prepare,regression,new,legacy,window,gui,render,solver,direct,verify,race,race_run.py,race_test,legacy-readonly} "$b/"
export SPACE=$b PYTHONDONTWRITEBYTECODE=1 UV_OFFLINE=1
if [[ $w == "$CACHE" ]];then export SPACE=$CLOSEOUT;fi
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
export HOME=$b/home TMPDIR=$b/tmp XDG_CACHE_HOME=$b/home/cache
run(){ bash "$b/run" "$@"; }
git -C "$w" log -1 --format='%H %T %P' > "$b/tested"
if [[ $w != "$CACHE" && ! -e $w/.lab ]];then run provision bash "$b/prepare" "$w";fi
cd "$w"
run prepare timeout 300 bash scripts/geometry/prepare.sh
run probe bash scripts/geometry/probe.sh
run worker bash scripts/unified/worker.sh probe
pure(){ local label=$1;shift;run "$label" env PYTHONPATH="$w/src:$w/.lab/h/runtime" OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$@"; }
suite(){ pure "final-$1" -m pytest -s -q -p no:cacheprovider "$2" --junitxml="$b/$1.xml"; }
suite runtime "$driver/test_runtime.py"
suite values "$e/test_values.py"
echo "efeddb2be52cd7f9af1cffbdc68a4a024e08ec6097ca90142dcc2b5e7b98cddd  $CLOSEOUT/golden.npz" | sha256sum -c
pure reference "$e/probe.py" "$CLOSEOUT/golden.npz"
pure native "$e/native.py"
sdk(){ local label=$1;shift;run "$label" bash experiments/render06r/sdk.sh "$b" "$@"; }
sdk physical "$e/physical.py" "$b/physical"
sdk assets "$e/assets.py" "$b/assets"
# Serial graphical and solver jobs. Independent CPU-only suites have separate stores.
cd "$CACHE"
bash "$b/legacy" "$w" final & managed=$!
bash "$b/new" "$w" final & entry=$!
bash "$b/regression" "$w" final core & core=$!
bash "$b/regression" "$w" final world & world=$!
bash "$b/render" assets
py=$CACHE/.lab/phase06r1.shVCGEgq/envs/SOURCE_PRISTINE/bin/python
run render-check "$py" -B "$e/metrics.py" render "$b/assets"
bash "$b/solver" genesis assets
wait "$entry"
(
cd "$w"
for axis in Y Z;do
 name=direct$axis
 space=$name
 if [[ $w == "$CACHE" ]];then space=$(basename "$SPACE");fi
 sdk "$name-provision" scripts/opendcc/managed_world.py provision "$space" "$axis"
 task=$(cat "$b/logs/$name-provision")
 run "$name" timeout 160 .venv/bin/python -B "$e/session.py" "$space" "$task"
 sdk "$name-verify" "$e/verify.py" "$w/.lab/$space" "$task"
 if [[ $axis == Y || $w != "$CACHE" ]];then
   sdk "$name-negative" "$e/negative.py" "$w/.lab/$space" "$task"
 fi
done
) & sessions=$!
for axis in Y Z;do
 group=screen$axis
 bash "$b/window" "$w" "$group" "$axis" full
 dir=$(cat "$b/logs/$group.root")
 run "$group-pixels" "$py" -B "$e/metrics.py" window "$dir/$group"
 (
  bash "$b/direct" "$w" "$group" "$axis"
  cd "$w"
  sdk "$group-verify" "$e/verify.py" "$dir" "$(cat "$b/logs/$group.task")" "$(cat "$b/logs/$group.direct")"
 ) & mirrors+=($!)
done
bash "$b/gui" "$w" faults Y fault
for pid in "$sessions" "${mirrors[@]}" "$managed" "$core" "$world";do wait "$pid";done
if [[ $w != "$CACHE" ]];then
 bash "$b/race_test" "$w" finalrace
 bash "$b/gui" "$w" priorUI Y full
 (bash "$b/direct" "$w" priorUI Y && bash "$b/verify" "$w" priorUI check) & prior=$!
 run old-host bash "$b/legacy-readonly" "$b/legacy-final"
fi
cd "$w"
run limit timeout -k 3 70 .venv/bin/python -B experiments/world06b1_closeout/replay.py "$(basename "$SPACE")" "$(cat "$SPACE/final.capacity")" final-limit limit
if [[ $w != "$CACHE" ]];then wait "$prior";fi
for i in cold1 cold2 cold3 hot;do
 n=1
 if [[ $i == hot ]];then n=10;fi
 pure "$i" "$e/performance.py" "$b/$i" "$n"
done
