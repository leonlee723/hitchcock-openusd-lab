#!/bin/bash
set -euo pipefail
w=$1
x=$(realpath "$(dirname "$0")")
for v in SOURCE_PRISTINE Newton; do
 job=$w/scenes0/$v
 bash "$x/../render06r/viewport.sh" "$job" "$w" > "$w/$v.view.log" 2>&1 &
 pid=$!
 for i in $(seq 1 300);do
  if compgen -G "$job/view.*/ready" >/dev/null; then
   date +%s.%N
   "$w/../envs/SOURCE_PRISTINE/bin/python" -B "$x/worker.py" "$w" gui$v "scenes0/$v/lit.usda" 8 CPU 960 540
   date +%s.%N
   break
  fi
  kill -0 "$pid" 2>/dev/null || break
  sleep .1
 done
 wait "$pid" || echo "view $v rc=$?"
done
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
export HOME=$w/home TMPDIR=$w/tmp HITCHCOCK_DATA=$w/data PYTHONDONTWRITEBYTECODE=1
cd .lab/h/release.T2sEL9k6/stage
for script in slice authoring-slice; do
 bash scripts/unified/$script.sh headless > "$w/$script.log" 2>&1 && echo "$script pass" || echo "$script rc=$?"
done
