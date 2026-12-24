#!/bin/bash
set -euo pipefail
verifier=$(realpath "$(dirname "$0")/../../.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12")
release=$(realpath "$1")
cd "$release/packages"
shift
if [[ $# != 1 || $1 != stage ]];then sha256sum -c ../SHA256SUMS;fi
if [[ $# == 0 ]];then set -- stage tgz deb;fi
for type in "$@"; do
    [[ $type == stage || $type == tgz || $type == deb ]] || exit 2
    sandbox=$(mktemp -d /tmp/hitchcock.XXXXXXXX)
    echo "$type $sandbox"
    mkdir "$sandbox/home"
    case $type in
      stage) app="$release/stage" ;;
      tgz) tar -xzf ./*.tar.gz -C "$sandbox"; app=$(find "$sandbox" -name hitchcock -type f -print -quit |xargs dirname) ;;
      deb) dpkg-deb -x ./*.deb "$sandbox"; app="$sandbox/opt/hitchcock-test" ;;
    esac
    # Validate the installed file hashes before executing anything in the bundle.
    "$verifier" -I - "$app" <<'PY'
from pathlib import Path
import sys,json,hashlib
root=Path(sys.argv[1])
manifest=json.loads((root/'manifest.json').read_text())
assert {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()} == set(manifest['files'])|{'manifest.json'}
for name,spec in manifest['files'].items():
    path=root/name
    assert not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest()==spec['sha256'], name
print(len(manifest['files']), 'hashes verified')
PY
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" HITCHCOCK_DATA="$sandbox/tasks" \
        DISPLAY="${DISPLAY:-}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
        bash "$app/scripts/unified/slice.sh" >"$release/$type-smoke.log" 2>&1 || { tail -6 "$release/$type-smoke.log"; exit 1; }
    grep -E '^(Studio run|Slice |usd-v|C\+\+|HITCHCOCK_PICK)' "$release/$type-smoke.log"
    run=$(awk '/^Studio run /{print $3}' "$release/$type-smoke.log")
    grep -q '"event": "completed"' "$run/events.jsonl"
    grep -Eq 'HITCHCOCK_PICK .*terminal=1 .*Tile type=mesh' "$release/$type-smoke.log"
    if [[ $type != stage ]]; then
        if grep -Eq '\.lab/(u|h|install|studio-deps)/|\.venv/|/usr/lib/python3/dist-packages' "$run/events.jsonl"; then
            echo "Development tree loaded"; exit 1
        fi
    fi
    bash "$app/scripts/unified/stress.sh" 0 >"$release/$type-stress.log" 2>&1
    echo "$type OK"
done
