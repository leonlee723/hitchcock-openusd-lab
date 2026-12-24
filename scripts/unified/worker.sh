#!/bin/bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd -P)
if [[ -d "$root/runtimes/python" ]]; then
    python="$root/runtimes/python/bin/python3.12"
    libs="$root/sdk/lib:$root/lib"
else
    python="$root/.lab/h/usd-worker/bin/python"
    libs="$root/.lab/h/sdk/lib:$root/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib"
fi
exec env -i LANG=C.UTF-8 HOME="$HOME" PATH=/usr/bin:/bin LD_LIBRARY_PATH="$libs" \
 "$python" -I -B -S "$root/scripts/unified/boot.py" "$@"
