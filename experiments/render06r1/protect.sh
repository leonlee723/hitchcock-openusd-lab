#!/bin/bash
set -euo pipefail
export LC_ALL=C TMPDIR=$1/tmp
d=$1/audit
n=$2
roots=(.lab/physical06a .lab/physical061 .lab/phase06r.rVv6mGQU .lab/h/{sdk,release.T2sEL9k6,py,usd-worker,runtime} .lab/p1/envs .venv .lab/compute04/feature/sdk .lab/compute05/sdk)
find "${roots[@]}" -printf '%p\t%y\t%m\t%s\t%T@\t%l\0' | sort -z > "$d/$n.stat"
if [[ "$n" == entry ]];then
 find "${roots[@]}" -type f \( -name '*.nb[ic]' -o -path '.lab/h/sdk/*' -o -path '.lab/h/release.T2sEL9k6/*' -o -path '*/jobs/*' -o -name '*.so' -o -name '*.cubin' -o -name '*.bc' -o -path '.lab/phase06r.rVv6mGQU/install/*' \) -print0 | sort -z | xargs -0 sha256sum > "$d/critical.sha"
else
 cmp "$d/entry.stat" "$d/$n.stat"
 .lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12 -B "$(dirname "$0")/critical.py" "$d/critical.sha"
fi
sha256sum "$d/$n.stat" "$d/critical.sha"
