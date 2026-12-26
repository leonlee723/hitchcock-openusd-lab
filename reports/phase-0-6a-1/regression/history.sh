set -euo pipefail
source "$(dirname "$0")/paths.sh"
git status --porcelain -uall |diff - "$w/post"
test "$(git rev-parse HEAD)" = "$(head -1 "$w/freeze")"
test "$(git rev-parse phase-0.6A)" = "$(tail -1 "$w/freeze")"
git diff --cached --exit-code --quiet
git diff --name-only HEAD^ HEAD|sort |diff - <(sort reports/phase-0-6a/delivery)
"$p" -B "$e/regression/check.py"
sha256sum --quiet -c "$w/inputs.sha256" reports/phase-0-4/native.sha256 reports/phase-0-5/{source,inputs}.sha256 environments/sources.sha256
.lab/p1/envs/core/bin/python -B scripts/subtrees.py verify
(cd "$c"; "$R/.lab/p1/envs/core/bin/python" -B scripts/subtrees.py verify)
"$p" -B "$x/verify_source.py" "$c" custom "$w"
"$p" - "$w" <<'PY'
import subprocess,sys
from pathlib import Path
w=Path(sys.argv[1])
paths=[Path(s[3:]) for s in (w/'post').read_text().splitlines()]
assert all(p.exists() and p.stat().st_mtime_ns<=(w/'entry').stat().st_mtime_ns for p in paths)
print(len(paths),'unchanged status, mtimes predate entry')
for s in (w/'refs').read_text().splitlines():
 if ' refs/' not in s:continue
 old,ref=s.split()
 if ref=='refs/heads/integration/opendcc-phase0':continue
 assert subprocess.check_output(['git','rev-parse',ref],text=True).strip()==old,ref
print('preexisting refs except authorized freeze match')
PY
.venv/bin/python -B scripts/opendcc/verify-native.py
.venv/bin/python -B scripts/unified/native_audit.py .lab/h/release.T2sEL9k6/stage >"$w/native.final"
.venv/bin/python -B scripts/unified/audit.py .lab/h/release.T2sEL9k6 >"$w/release.final"
sha256sum "$w/native.final" "$w/release.final"
sha256sum --quiet -c "$e/regression/cache-incident.sha256"
find .lab/physical06a -newer "$w/entry" -type f -print |sort|diff - <(cut -c67- "$e/regression/cache-incident.sha256"|sort)
echo 'Original SDK, release, physical06a diff checked against six previously reported cache files.'
