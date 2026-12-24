#!/bin/bash
set -euo pipefail
w=$PWD/.lab/compute04
mkdir -p "$w"
while read -r sha name url; do
    test -f "$w/$name" || curl -fsSL --max-time 180 "$url" -o "$w/$name"
    printf '%s  %s\n' "$sha" "$w/$name"|sha256sum -c -
done <experiments/compute04/materialx.lock
cd "$w"
if [[ ! -d materialx-1.39.5 ]]; then
    tar xzf materialx-1.39.5.tar.gz --exclude='*/resources/*' --exclude='*/documents/*'
fi
if [[ ! -d mxpython ]]; then
    mkdir mxpython
    unzip -q materialx-1.39.5-cp312-*.whl -d mxpython
fi
