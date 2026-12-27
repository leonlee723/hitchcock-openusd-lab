#!/bin/bash
set -eo pipefail
B=$(cd "$(dirname "$0")/../../.." && pwd)
cd "$B/worktree"
E=$PWD/experiments/world06b1
task=${5:-$(bash experiments/render06r/sdk.sh "$B" "$E/provision.py" "$2")}
echo "$task"
d=$PWD/.lab/world-lab/$task/$task
root=$(.venv/bin/python -c "import json;print(json.load(open('$d/current.json'))['history'][-1]['root'])")
MODE=${4:-full} WIDTH=$3 bash "$E/launch.sh" "$d/$root" "$B/$1"
