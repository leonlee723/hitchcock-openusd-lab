from pathlib import Path
from hashlib import sha256
from subprocess import check_output
import json
def git(*args):
    return check_output(["git",*args])
doc=Path("reports/phase-0-3")
old=git("rev-parse","phase-0.2^{}").decode().strip()
new=git("rev-parse","phase-0.3^{}").decode().strip()
assert new==git("rev-parse","HEAD").decode().strip()
assert old==git("rev-parse","HEAD^").decode().strip()
assert git("cat-file","-t","phase-0.3").strip()==b"tag"
assert not git("diff","--cached","--name-only")
paths=git("diff","--name-only",old,new).decode().splitlines()
assert set(paths)==set((doc/"delivery").read_text().splitlines())
hashes={}
for path in paths:
    hashes[path]=sha256(git("show","phase-0.3:"+path)).hexdigest()
for line in (doc/"source.sha256").read_text().splitlines():
    h,p=line.split()
    assert sha256(Path(p).read_bytes()).hexdigest()==h
    assert (hashes[p]!=h)==(p in ("ARCHITECTURE.md","ROADMAP.md"))
print(json.dumps(dict(before=old,commit=new,tree=git("rev-parse","HEAD^{tree}").decode().strip(),
    annotated_tag=git("rev-parse","phase-0.3").decode().strip(),files=hashes),indent=2))
