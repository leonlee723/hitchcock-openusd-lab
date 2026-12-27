#!/bin/bash
set -euo pipefail
E=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$E/../..")
B=$(dirname "$repo")
cd "$repo"
group=$1
axis=$2
width=$3
[[ $group =~ ^[A-Za-z0-9_-]+$ && $axis =~ ^[YZ]$ ]]
run(){ local label=$1;shift; bash "$E/record.sh" "$group-$label" "$@"; }
run full bash "$E/session.sh" "$group" "$axis" "$width"
task=$(head -1 "$B/logs/$group-full")
run reopen bash "$E/session.sh" "$group-reopen" "$axis" "$width" reopen "$task"
run new bash experiments/render06r/sdk.sh "$B" "$E/provision.py" "$axis"
direct=$(head -1 "$B/logs/$group-new")
run mirror .venv/bin/python -B "$E/mirror.py" "$task" "$direct"
run verify bash experiments/render06r/sdk.sh "$B" "$E/verify.py" "$task" "$direct" "$width"
