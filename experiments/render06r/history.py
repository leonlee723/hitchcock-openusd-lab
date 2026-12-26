from pathlib import Path
import json,hashlib
def check(p,h,n=None):
 p=Path(p)
 assert p.resolve()==p.absolute() and p.resolve().is_relative_to(Path.cwd()) and p.is_file(),p
 with p.open('rb') as f:assert (n is None or p.stat().st_size==n) and hashlib.file_digest(f,'sha256').hexdigest()==h,p
for k in ['4','5','6a','6a-1']:
 d=Path('reports/phase-0-'+k)
 sums=d/'checksums.sha256'
 entries=(d/'delivery').read_text().splitlines()
 index=json.loads((d/'local-files.json').read_bytes())
 names=[]
 for row in sums.read_text().splitlines():
  h,p=row.split('  ',1);check(p,h);names.append(p)
 assert sorted(entries)==sorted(names+[str(sums)]) and len(set(entries))==len(entries)
 for p,v in index.items():check(p,v['sha256'],v['bytes'])
 print(k,len(entries),len(names),len(index),flush=True)
d=Path('reports/phase-0-6a')
files=json.loads((d/'world/handoff.json').read_bytes())['files']
for p,h in files.items():check(d/'world'/p,h)
print('handoff',len(files))
