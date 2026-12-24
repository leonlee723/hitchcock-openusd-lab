#!/bin/bash
set -euo pipefail
source scripts/unified/env.sh
b="$R/.lab/compute04/feature"
export S="$b/sdk" CPATH="$b/sdk/include" PYTHONPATH="$B/modules"
export LD_LIBRARY_PATH="$S/lib:$P/lib:$L:$U/lib"
cmake --build "$b/usd" -j14
cmake --install "$b/usd"
ninja -C "$b/usd" -t deps >"$b/deps"
if grep -E '/\.lab/h/sdk|studio-deps/.*/(oneapi|tbb|opensubdiv)/' "$b/deps"; then exit 2; fi
