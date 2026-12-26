"""Verify whitelisted delivery and local evidence without touching any original job."""
from pathlib import Path
import hashlib,json
root=Path.cwd()
d=Path('reports/phase-0-6r')
def verify(name:str,h:str,n=None):
    path=root/name
    if Path(name).is_absolute() or path.resolve()!=path or not path.is_relative_to(root) or not path.is_file():
        raise ValueError(name)
    if n is not None and path.stat().st_size!=n:raise ValueError(name)
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=h:raise ValueError(name)
checks=d/'checksums.sha256'
paths=[str(checks)]
for line in checks.read_text().splitlines():
    h,name=line.split('  ',1)
    verify(name,h)
    paths.append(name)
if sorted(paths)!=(d/'delivery').read_text().splitlines() or len(set(paths))!=len(paths):
    raise ValueError('DELIVERY')
local=json.loads((d/'local-files.json').read_bytes())
for k,data in local.items():verify(k,data['sha256'],data['bytes'])
print('delivery',len(paths),'local',len(local))
