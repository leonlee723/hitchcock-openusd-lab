#!/bin/bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd -P)
if [[ -d "$root/runtimes/python" ]]; then
    python="$root/runtimes/python/bin/python3.10"
    libs="$root/sdk/lib:$root/lib"
else
    python="$root/.lab/u/worker/bin/python"
    libs="$root/.lab/u/sdk/lib:$root/.lab/studio-deps/root/usr/lib/x86_64-linux-gnu"
fi
exec env -i LANG=C.UTF-8 HOME="$HOME" PATH=/usr/bin:/bin LD_LIBRARY_PATH="$libs" \
 "$python" -I -B -S "$root/scripts/unified/boot.py" "$@"
