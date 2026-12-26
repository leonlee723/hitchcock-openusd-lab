"""Index retained evidence, excluding caches, dependencies and build intermediates."""
from worker import *
w=Path(sys.argv[1])
check(w.parent==R/'.lab' and w.name.startswith('phase06r.'),'SCOPE')
items={}
def add(p):
    if not p.is_file() or p.is_symlink():return
    check(p.resolve()==p and p.is_relative_to(w),'PATH')
    items[str(p.relative_to(R))]=dict(bytes=p.stat().st_size,sha256=digest(p))
for p in w.iterdir():
    if p.suffix in ('.log','.json','.rc','.sha','.stat','.png','.lock','.sh','.cpp') or p.name.startswith('host'):add(p)
for k in ('jobs','runs','scenes0','fixtures0','fixtures1','fixtures2','extra','settings','regression','test1','eval','optix','install','manifests'):
    for p in (w/k).rglob('*'):
        if {'app','home','xdg','cuda','__pycache__','.cache'} & set(p.relative_to(w/k).parts) and k!='install':continue
        if not p.name.startswith('tmpxft_'):add(p)
for p in (w/'kernel').glob('*.cubin'):add(p)
for n in ('build.ninja','CMakeCache.txt','compile_commands.json','.ninja_log'):add(w/'build'/n)
for p in (w/'data').glob('author.*/headless.*'):add(p)
save(R/'reports/phase-0-6r/local-files.json',dict(sorted(items.items())))
print(len(items),sum(v['bytes'] for v in items.values()))
