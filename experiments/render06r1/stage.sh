#!/bin/bash
set -euo pipefail
n=$1
w=$(dirname "$n")
x=$(realpath "$(dirname "$0")")
[[ $n == "$PWD"/.lab/phase06r1.????????/* && ! -e $n/fixtures2 ]]
cp -r "$w"/{fixtures2,extra,settings,scenes0} "$n/"
mkdir "$n/jobs"
cp -r "$w/jobs/q1" "$n/jobs/"
if [[ -d $w/regression ]];then
 mkdir "$n/regression"
 cp -r "$w/regression/mat.00000001" "$n/regression/"
 for color in red blue;do sed '/float inputs:intensity/a\            bool inputs:normalize = 1' "$n/regression/mat.00000001/preview-$color.usda" >"$n/regression/mat.00000001/lit-$color.usda"; done
fi
bash "$x/../render06r/sdk.sh" "$w" "$x/uv.py" "$n/fixtures2"
bash "$x/../render06r/sdk.sh" "$w" "$x/close.py" "$n"
bash "$x/../render06r/sdk.sh" "$w" "$x/preflight.py" "$n" >"$n/preflight.log" 2>&1
