#!/bin/bash
# From the original reviewed checkout. No production scene writes.
set -euo pipefail
root=$PWD lab=$1
x=$(cd "$(dirname "$0")" && pwd)
py=$lab/envs/SOURCE_PRISTINE/bin/python
run(){ env -i HOME="$lab/home" PATH=/usr/bin:/bin LANG=C.UTF-8 OPENBLAS_NUM_THREADS=1 "$py" -Bs "$@"; }
run "$x/compare.py" "$lab"
for v in WHEEL_REF SOURCE_PRISTINE SOURCE_CUSTOM; do
  job=$lab/jobs/$v
  run "$x/inventory.py" "$root" "$lab" "$v"
  run "$root/experiments/physical06a/pack.py" "$job" gs4
  chmod a-w "$job/snap.json"
  bash "$x/usd.sh" "$x/bake.py" "$job"
  bash "$x/usd.sh" "$x/reopen.py" "$job"
  bash "$x/check.sh" "$job"
done
bash "$x/viewport.sh" "$lab/jobs/SOURCE_CUSTOM"
