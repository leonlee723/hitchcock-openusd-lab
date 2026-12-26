#!/bin/bash
set -eu
source experiments/physical06a/env.sh
d=$1
w=$d/logs
mkdir -p "$w"
id=$2
[[ "$id" =~ ^live[0-9]+$ && ! -e "$d/$id" ]]
log="$d/$id.gui"
set -C
bash "$x/viewport.sh" "$d" "$id" >"$log" 2>&1 &
gui=$!
for ((i=0;i<900;i++)); do
    dir=$(awk '$1=="Viewport"{print $2; exit}' "$log")
    if [[ -n "$dir" && -e "$dir/ready" ]]; then
        echo "$dir"
        sim "$id" nw cpu A 240 live
        wait "$gui"
        exit 0
    fi
    kill -0 "$gui" || break
    sleep .1
done
tail "$log"
exit 3
