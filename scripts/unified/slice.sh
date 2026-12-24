#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
if [[ -d runtimes/python ]]; then
    data=${HITCHCOCK_DATA:-"$HOME/.local/share/Hitchcock"}
    cpp=(./hitchcock cpp)
else
    data=$PWD/.lab
    cpp=(env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$PWD/.lab/u/sdk/lib:$PWD/.lab/studio-deps/root/usr/lib/x86_64-linux-gnu" "$PWD/.lab/u/bin/usd-probe")
fi
task="unified-$(date +%s)-$$"
work="$data/dcc/$task"
request(){
    printf '{"request_id":"slice","workspace":"%s","version":"1","capability_id":"%s","parameters":%s%s}' "$task" "$1" "$2" "${3:-}" | ./hitchcock dcc
}
bash scripts/unified/worker.sh probe
request scene.create_fixture '{"profile":"unified"}' ',"expected_revision":"new"'
request scene.inspect '{}'
sha256sum "$work/fixture.usda" >"$work/base.sha256"
cp "$work/work.usda" "$work/initial.usda"
"${cpp[@]}" "$work"
cp "$work/work.usda" "$work/cpp-edit.usda"
request scene.inspect '{}'
bash scripts/unified/worker.sh inspect "$work/work.usda" '[-0.5,0,0]' '[1.5,0,0]'
if [[ ${1:-} != headless ]]; then
    bash scripts/opendcc/studio.sh "$task" unified | tee "$work/studio.log"
    run=$(awk '/^Studio run /{print $3;exit}' "$work/studio.log")
    grep -q '"event": "completed"' "$run/events.jsonl"
    request scene.inspect '{}'
fi
sha256sum -c "$work/base.sha256"
echo "Slice $work"
