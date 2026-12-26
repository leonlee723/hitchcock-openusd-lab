#!/bin/bash
set -eu
base=$PWD
root=$1
kind=$2
device=$3
trial=$4
actor=nw
if [[ "$kind" == quad ]]; then actor=gen; fi
dir="$root/$kind-$device-$trial"
mkdir "$dir"
cd "$dir"
exec bash "$base/experiments/physical06a/run.sh" "$actor" kernels.py "$root" "$kind" "$device" bench
