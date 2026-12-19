#!/usr/bin/env bash
set -euxo pipefail
cd "$(dirname "$0")/.."
: "${LAB_PREFIX:?run through environments/core.sh}"
stage=experiments/phase00/storm/smoke.usda
cameras=benchmarks/domain_coding/T01/evaluation/cameras.usda
out=$(mktemp -d .lab/storm.XXXXXX)
for tool in usdcat usdchecker usdview usdrecord; do
    [[ $(command -v "$tool") == "$LAB_PREFIX/bin/$tool" ]]
done
glxinfo -B
python experiments/phase00/storm/probe.py
python experiments/phase00/storm/mesh_probe.py
ldd "$LAB_PREFIX"/lib/python3.12/site-packages/pxr/Usd/_usd.so | grep -E 'lib(usd_usd|tbb)|not found'
usdcat "$stage" -o "$out/check.usdc"
usdchecker "$out/check.usdc"
usdcat "$cameras" -o "$out/cameras.usdc"
usdchecker "$cameras"
timeout 90 usdview --defaultsettings --quitAfterStartup --renderer Storm "$stage"
for camera in front side perspective; do
    timeout 90 env LD_DEBUG=libs LD_DEBUG_OUTPUT="$out/loader-$camera" usdrecord --abortOnError --renderer Storm --sessionLayer "$cameras" \
        --camera "/Review/$camera" --imageWidth 640 --colorCorrectionMode sRGB "$stage" "$out/$camera.png"
    test -s "$out/$camera.png"
    grep -hE "calling init: .*(hdStorm|libGLX_nvidia|libnvidia-glcore)" "$out"/loader-"$camera".*
    grep -q "calling init: .*libGLX_nvidia" "$out"/loader-"$camera".*
    grep -q "calling init: .*hdStorm" "$out"/loader-"$camera".*
    [[ $(ffprobe -v error -show_entries stream=width,height -of csv=p=0 "$out/$camera.png") == 640,480 ]]
done
echo "$out"
