#!/bin/bash
set -euo pipefail
[[ $# == 0 ]] || exit 64
root=$(cd "$(/usr/bin/dirname "$0")/../.." && pwd -P)
cd "$root"
exec /usr/bin/env -i LANG=C.UTF-8 PATH=/usr/bin:/bin OPENBLAS_NUM_THREADS=1 \
 "$root/.venv/bin/python" -IBS "$root/scripts/geometry/job.py" prepare
