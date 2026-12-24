#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
if [[ -d runtimes/python ]]; then
    data=${HITCHCOCK_DATA:-"$HOME/.local/share/Hitchcock"}
    python=(env -i PATH=/usr/bin:/bin HOME="$HOME" HITCHCOCK_DATA="$data" LD_LIBRARY_PATH="$PWD/lib:$PWD/sdk/lib" "$PWD/runtimes/python/bin/python3.12")
else
    data="$PWD/.lab"
    python=(env -i PATH=/usr/bin:/bin HOME="$HOME" "$PWD/.venv/bin/python")
fi
[[ $data == /* && ! -L "$data/dcc" ]] || exit 2
mkdir -p "$data/dcc"
run=$(mktemp -d "$data/author.XXXXXXXX")
task=${run##*/}
echo "Author $run"
case ${1:-headless} in
headless)
    "${python[@]}" -IB scripts/unified/authoring.py "$task" >"$run/headless.jsonl" 2>"$run/headless.err"
    tail -1 "$run/headless.jsonl" ;;
gui)
    printf '{"request_id":"init","workspace":"%s","version":"2","capability_id":"author.create","parameters":{}}' "$task" | ./hitchcock dcc >"$run/init.json"
    bash scripts/opendcc/studio.sh "$task" author >"$run/studio.log" 2>&1
    gui=$(awk '/^Studio run /{print $3;exit}' "$run/studio.log")
    echo "Studio run $gui"
    grep -q '"event": "completed"' "$gui/events.jsonl"
    grep -Eq 'HITCHCOCK_PICK .*terminal=1 .*Tile type=mesh' "$run/studio.log"
    printf '{"request_id":"final","workspace":"%s","version":"2","capability_id":"author.read","parameters":{}}' "$task" | ./hitchcock dcc >"$run/final.json"
    grep -q '"current": 3' "$run/final.json" ;;
*) exit 2 ;;
esac
