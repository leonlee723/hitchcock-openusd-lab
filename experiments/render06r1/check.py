"""Offline delivery check, launched from the original workspace, never from the build."""
import hashlib,json,sys
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
d=repo/'reports/phase-0-6r-1'
def verify(root:Path,name:str,h:str,n=None):
    p=root/name
    assert not Path(name).is_absolute() and p.resolve()==p and p.is_relative_to(root)
    assert p.is_file() and (n is None or p.stat().st_size==n),p
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,p
paths=[str((d/'checksums.sha256').relative_to(repo))]
for row in (d/'checksums.sha256').read_text().splitlines():
    h,name=row.split('  ',1)
    verify(repo,name,h)
    paths.append(name)
assert sorted(paths)==(d/'delivery').read_text().splitlines() and len(paths)==len(set(paths))
local=json.loads((d/'local-files.json').read_bytes())
for path,row in local.items():verify(Path.cwd(),path,row['sha256'],row['bytes'])
print('delivery',len(paths),'local',len(local))
