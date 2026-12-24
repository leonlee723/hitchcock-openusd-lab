#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source scripts/unified/env.sh
"$CC" -O2 -I"$P/include/python3.12" scripts/unified/python-main.c -L"$P/lib" -Wl,-rpath,'$ORIGIN/../lib' -lpython3.12 -o "$P/bin/hitchcock-python.tmp"
mv "$P/bin/hitchcock-python.tmp" "$P/bin/hitchcock-python"
exec env -i HOME="$HOME" PATH=/usr/bin:/bin UV_PROJECT_ENVIRONMENT="$PWD/.lab/h/usd-worker" UV_PYTHON_DOWNLOADS=never \
 .lab/p1/uv sync --project runtimes/usd-python --python "$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/hitchcock-python" --offline --locked
