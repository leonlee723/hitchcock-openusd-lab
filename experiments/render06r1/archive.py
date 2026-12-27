"""Index only the reviewed experiment, excluding source worktrees, dependencies and caches."""
from pathlib import Path
import hashlib,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
repo=Path(__file__).resolve().parents[2]
root=Path.cwd()
w=Path(sys.argv[1])
assert w.resolve()==w and w.parent==root/'.lab' and w.name.startswith('phase06r1.')
d=repo/'reports/phase-0-6r-1'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def describe(p):
    return str(p.relative_to(root)),dict(bytes=p.stat().st_size,sha256=sha(p),type=p.suffix[1:] or 'record')
def collect(base):
    for p in base.iterdir():
        if p.is_symlink():continue
        if p.is_dir():
            if p.name in ('.git','home','envs','abi','libs','uv','tmp','optix','Q0d','G0','feed','drill','candidate','cudacache','optixcache','data','xdg','cuda','cache','app','__pycache__','build','testdata'):continue
            yield from collect(p)
        elif p.is_file() and p.name not in ('local-files.json','checksums.sha256','approved.diff','ignored','refs','before','push','push2','dirty','log','worktrees','native','LICENSE.txt','license_info.txt') and not p.name.endswith(('.lock','.pyc')):yield p
paths=set(collect(w))
for p in w.glob('*/build/*'):
    if p.name in ('CMakeCache.txt','compile_commands.json','build.ninja','.ninja_log','install_manifest.txt'):paths.add(p)
for pattern in ['*/build/**/*.cubin','*/build/**/*.ptx','*/libs/*/lib/*.a','*/libs/*/lib/*.so*']:
    paths.update(p for p in w.glob(pattern) if p.is_file() and not p.is_symlink())
with ThreadPoolExecutor(3) as pool:local=dict(pool.map(describe,sorted(paths)))
(d/'local-files.json').write_text(json.dumps(local,indent=1)+'\n')
files=set(subprocess.check_output(['git','-C',repo,'diff','--name-only','baseline/pre-0.6R.1','--','third_party/cycles','experiments/render06r1','docs','reports/phase-0-6r-1','reports/PHASE_0_6R_1_REPORT.md'],text=True).splitlines())
files.update(str(p.relative_to(repo)) for p in d.rglob('*') if p.is_file())
files.add('reports/PHASE_0_6R_1_REPORT.md')
files.update(str(p.relative_to(repo)) for p in (repo/'experiments/render06r1').rglob('*') if p.is_file() and '__pycache__' not in p.parts)
files.update(str(p.relative_to(repo)) for p in (repo/'docs').rglob('*') if p.is_file() and ('0_6R_1' in p.name or 'phase06r1' in p.name or '0-6r-1' in p.name))
checks=d/'checksums.sha256'
files.update([str(p.relative_to(repo)) for p in (checks,d/'delivery')])
(d/'delivery').write_text(''.join(name+'\n' for name in sorted(files)))
checks.write_text(''.join(sha(repo/name)+'  '+name+'\n' for name in sorted(files) if repo/name!=checks))
print('registered',len(files),len(local))
