"""Copy small diagnostics only; index local raw artifacts without caches or home."""
from contract import *
from shutil import copyfile
import sys
w=Path('.lab/physical06a')
d=w/sys.argv[1]
dest=Path('reports/phase-0-6a')
local={}
def record(p):
    if p.is_file() and not p.is_symlink() and p.resolve()==p.absolute():
        local[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p))
def keep(p,rel):
    record(p)
    dst=dest/rel
    dst.parent.mkdir(exist_ok=True,parents=True)
    if dst.exists():require(sha(dst)==sha(p),'frozen evidence '+str(p))
    else:copyfile(p,dst)

for p in w.iterdir():
    if not p.is_file():continue
    record(p)
    if p.name in 'entry after dirty refs freeze inputs.sha256 gates platform resume.sh torch.check'.split() or p.suffix in ('.log','.time','.gpu','.install'):
        keep(p,p.name)
for p in (w/'src').iterdir():record(p)
keep(w/'src/refs','sources')
for p in d.rglob('*'):
    rel=p.relative_to(d)
    if 'home' in rel.parts or 'app' in rel.parts or not p.is_file():continue
    record(p)
    if len(rel.parts)==1 and (p.suffix in ('.usda','.bin','.png') or
        (p.suffix=='.json' and p.stat().st_size<150000)):
        keep(p,Path('world')/rel)
    elif str(rel) in ('cloth.json','softstiffdrag.json','nt4/states.npy'):keep(p,Path('world')/rel)
    elif p.name in ('session.json','observed.json','viewport.json','raw.json') or (
        rel.parts[0].startswith('view.') and p.name in ('f0.png','f8.png','f24.png','f48.png','live10.png','live110.png','live480.png')):
        keep(p,Path('world')/rel)
for p in d.glob('gui-*/observed.json'):
    studio=Path(read(p)['studio']).relative_to(Path.cwd())
    for f in [studio/'events.jsonl',*studio.glob('*.png')]:record(f)
for group in ['regression','resume']:
    run=Path((w/(group+'.log')).read_text().splitlines()[0])
    for p in run.iterdir():
        if p.is_file():
            record(p)
            if p.name in ('full.log','commands','full.time'):keep(p,Path(group)/p.name)
    for p in (run/'v1').rglob('*'):record(p)
for f in sys.argv[2:]:
    for p in Path(f).glob('*.png'):record(p)
for f in ['.lab/compute05/run.vhcwc2lu/S0.usdc','.lab/compute05/run.vhcwc2lu/S2.usdc']:record(Path(f))
write(dest/'local-files.json',local)
print(len(local),sum(v['bytes'] for v in local.values()))
