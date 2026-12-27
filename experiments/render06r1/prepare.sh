#!/bin/bash
set -euo pipefail
w=$(realpath "$1")
o=$(realpath "$2")
x=$(realpath "$(dirname "$0")")
[[ $w == "$PWD"/.lab/phase06r1.???????? && ! -e $w/fixtures2 ]]
cp -r "$o"/{fixtures2,settings,extra} "$w/"
mkdir "$w/scenes0"
for v in Newton WHEEL_REF SOURCE_PRISTINE SOURCE_CUSTOM;do
 mkdir "$w/scenes0/$v"
 (cd "$o/scenes0/$v"; cp -r *.json *.usda "$w/scenes0/$v/"; if [[ $v == Newton ]];then cp *.bin "$w/scenes0/$v/"; fi; if [[ -d gs4 ]];then cp -r gs4 "$w/scenes0/$v/";fi)
done
"$w/envs/SOURCE_PRISTINE/bin/python" -B - "$w" <<'PY'
from PIL import Image
import sys
i=Image.new('RGB',(64,64))
i.putdata([((192,32,24) if (x//16+y//16)%2 else (30,110,230)) for y in range(64) for x in range(64)])
i.save(sys.argv[1]+'/fixtures2/check.png')
PY
bash "$x/../render06r/sdk.sh" "$w" "$x/adapter.py" "$w/fixtures2"
