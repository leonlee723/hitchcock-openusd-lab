#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
task="gui-$(date +%s)-$$"
printf '{"request_id":"create","workspace":"%s","version":"1","capability_id":"scene.create_fixture","parameters":{},"expected_revision":"new"}' "$task" | ./hitchcock dcc
for mode in host bridge; do
    log=".lab/$task-$mode.log"
    status=0
    bash scripts/opendcc/studio.sh "$task" "$mode" >"$log" 2>&1 || status=$?
    run=$(awk '/^Studio run /{print $3;exit}' "$log")
    echo "$mode $log $run exit=$status"
    [[ -f "$run/events.jsonl" ]] && cat "$run/events.jsonl"
    [[ $status == 0 ]] && grep -q '"event": "completed"' "$run/events.jsonl" || exit 1
done
printf '{"request_id":"reopen","workspace":"%s","version":"1","capability_id":"scene.inspect","parameters":{}}' "$task" | ./hitchcock dcc
