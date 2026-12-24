#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
bash scripts/unified/worker.sh probe
for target in core openhands; do
  py=".lab/p1/envs/$target/bin/python"
  .lab/p1/uv pip check --offline --python "$py"
  env -i PATH=/usr/bin:/bin HOME="$PWD/.lab" OPENHANDS_SUPPRESS_BANNER=1 "$py" -I -B - "$target" <<'PY'
import sys
from importlib.metadata import version
if sys.argv[1] == "core":
    import strands
    print(version("strands-agents"), strands.__file__)
else:
    import openhands.sdk, openhands.tools
    print(version("openhands-sdk"), openhands.sdk.__file__)
    print(version("openhands-tools"), openhands.tools.__file__)
PY
done
