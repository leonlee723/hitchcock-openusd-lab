#!/bin/bash
# Use fresh copies of upstream working directories and relocate the MX output guard.
set -euo pipefail
w=$(realpath "$1")
d=$w/regression
mkdir "$d"
export TMPDIR=$w/tmp
run(){
 local label=$1 expected=$2 rc=0
 shift 2
 /usr/bin/time -v -o "$d/$label.time" "$@" > "$d/$label.log" 2>&1 || rc=$?
 printf '%s %d expected %d ' "$label" "$rc" "$expected" >> "$d/commands"
 printf '%q ' "$@" >> "$d/commands"
 echo >> "$d/commands"
 echo "$label $rc expected $expected"
}
lab=$PWD/.lab/compute05/lab
for path in "$lab"/tests/testExecUsd*; do
 name=${path##*/}
 cp -r "$path" "$d/"
 (cd "$d/$name"; run "$name" 0 env -i HOME="$w/home" PATH=/usr/bin:/bin PXR_WORK_THREAD_LIMIT=4 LD_LIBRARY_PATH="$OLDPWD/.lab/compute05/sdk/lib:$OLDPWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib" "$lab/$name")
done
run geometry 0 env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$PWD/.lab/h/sdk/lib" .lab/compute04/install/bin/geometry
run layers 0 bash -c 'cd .lab/dcc/author.2okgbZBY && sha256sum -c "$1/reports/phase-0-3/layers.sha256"' bash "$PWD"
mkdir "$d/mat.00000001"
m=$d/mat.00000001
sed -e "s|Path(__file__).resolve().parents\[2\]|Path('$PWD')|" -e "s|out.parent==w |out.parent==Path('$d') |" experiments/compute04/material.py > "$d/material.py"
sed -e "s|Path(__file__).resolve().parents\[2\]|Path('$PWD')|" -e "s@out.parent==root/\".lab/compute04\"@out.parent==Path('$d')@" experiments/compute04/shade.py > "$d/shade.py"
cp experiments/compute04/scene.py "$d/"
for n in material shade; do sed -e "s|experiments/compute04/|$d/|g" -e "s|HOME=\"\$PWD/.lab/compute04\"|HOME=\"$w/home\"|" "experiments/compute04/$n.sh" > "$d/$n.sh"; done
run material 0 bash "$d/material.sh" "$m"
run preview 0 bash "$d/shade.sh" preview "$m"
run discovery 2 bash "$d/shade.sh" discovery "$m"
run candidate 0 bash "$d/shade.sh" candidate "$m"
