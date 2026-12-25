#!/bin/bash
# Run after compiling and benchmarking. Keep every independent result on failures.
set -eu
root=$PWD
w=.lab/compute05
x=experiments/compute04
py=.lab/p1/envs/core/bin/python
out=$(mktemp -d "$w/recheck.XXXXXXXX")
echo "$out"
failed=0
record() {
    local name=$1 expected=$2 rc=0
    shift 2
    /usr/bin/time -f '%e wall %U user %S sys %M KiB' -o "$out/$name.time" "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s exit=%d expected=%d ' "$name" "$rc" "$expected" >>"$out/commands"
    printf '%q ' "$@" >>"$out/commands"
    echo >>"$out/commands"
    echo "$name $rc expected $expected"
    if [[ $rc != "$expected" ]]; then failed=1; fi
}
record full 0 bash environments/core.sh python -B -m pytest -q -p no:cacheprovider -ra
record replay 0 .venv/bin/python -B scripts/opendcc/replay.py "$out/v1"
record v1 0 bash scripts/unified/slice.sh headless
record v1gui 0 bash scripts/unified/slice.sh
record v2 0 bash scripts/unified/authoring-slice.sh headless
record stress 0 bash scripts/unified/stress.sh 0
record history 0 bash "$x/python.sh" author.2okgbZBY 2
record layers 0 bash -c 'cd .lab/dcc/author.2okgbZBY && sha256sum -c "$1/reports/phase-0-3/layers.sha256"' bash "$root"
record geometry 0 env -i PATH=/usr/bin:/bin LD_LIBRARY_PATH="$root/.lab/h/sdk/lib" .lab/compute04/install/bin/geometry
m=$(mktemp -d .lab/compute04/mat.XXXXXXXX)
record material 0 bash "$x/material.sh" "$m"
record preview 0 bash "$x/shade.sh" preview "$m"
record discovery 2 bash "$x/shade.sh" discovery "$m"
record candidate 0 bash "$x/shade.sh" candidate "$m"
record mx 0 "$py" -B "$x/native.py" "$m" --feature
record source 0 "$py" -B scripts/unified/verify-source.py
record subtree 0 .venv/bin/python -B scripts/opendcc/verify-native.py
record native 0 .venv/bin/python -B scripts/unified/native_audit.py .lab/h/release.T2sEL9k6/stage
record release 0 .venv/bin/python -B scripts/unified/audit.py .lab/h/release.T2sEL9k6
record hashes 0 sha256sum -c reports/phase-0-4/checksums.sha256 reports/phase-0-4/native.sha256 reports/phase-0-3/source.sha256 reports/phase-0-3/packages.sha256 reports/phase-0-3/hashes environments/sources.sha256
record local 0 "$py" -B -c 'import pathlib,hashlib,json
files=json.load(open("reports/phase-0-4/local-files.json"))
for name,v in files.items():
    p=pathlib.Path(name)
    with p.open("rb") as f:
        assert p.stat().st_size==v["bytes"] and hashlib.file_digest(f,"sha256").hexdigest()==v["sha256"],p
print(len(files),"matched")'
exit "$failed"
