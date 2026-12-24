#!/bin/bash
# Two complete installations. Run sequentially after builds and stress have ended.
set -euo pipefail
cd "$(dirname "$0")/../.."
old=$(realpath "$1") new=$(realpath "$2")
out=$(mktemp -d "$PWD/.lab/h/comparison.XXXXXXXX")
echo "Output $out"
for name in old new;do
    root=${!name}
    bash scripts/unified/bench.sh "$root" >"$out/$name.log" 2>&1
    echo "$name stage ok"
done
data=$(awk 'NR==1{print $2}' "$out/new.log")
for side in 16 40;do
    fixture="$data/$side/scene.usdc"
    sha256sum "$fixture" "$data/$side/mesh.usdc" >"$out/$side.sha256"
    for name in old new;do
        bash scripts/unified/viewport.sh "${!name}" "$fixture" >"$out/$name-$side.log" 2>&1
        sha256sum -c "$out/$side.sha256"
        echo "$name $side ok"
    done
done
for sample in {1..6};do
    /usr/bin/time -f "sample=$sample wall=%e peakKiB=%M exit=%x" bash "$new/scripts/unified/stress.sh" 0 >>"$out/geometry.log" 2>&1
done
