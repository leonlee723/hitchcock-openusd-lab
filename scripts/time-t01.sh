#!/usr/bin/env bash
set -euxo pipefail
cd "$(dirname "$0")/.."
base=reports/phase00/t01
out="$base/timing"
mkdir -p "$out"
for round in 1 2 3; do
    for run in 3 2 1; do
        for size in default combined; do
            dir="$out/$run-$size-$round"
            mkdir -p "$dir"
            stage="$base/$run/$size/asset.usda"
            python experiments/phase00/storm/timing.py "$stage" "$dir" > "$dir/timing.json"
            if [[ $size == default ]]; then
                /usr/bin/time -o "$dir/seconds" -f %e usdrecord --renderer Storm --abortOnError \
                    --sessionLayer benchmarks/domain_coding/T01/evaluation/cameras.usda \
                    --camera /Review/perspective --imageWidth 640 --colorCorrectionMode sRGB \
                    "$stage" "$dir/export.png"
                cmp "$dir/export.png" "$base/$run/$size/perspective.png"
            fi
        done
    done
done
