import ast, re, subprocess, json, hashlib
from pathlib import Path
import sys
root=Path.cwd()
e=Path('reports/phase-0-4')
x=Path('experiments/compute04')
d=Path('.lab/c40.oiBmiFLD')
w=Path('.lab/compute04')
job=w/'job.snZrT0B7'
files=[p for p in x.rglob('*') if p.is_file()]
files.extend(Path(p) for p in ['tests/test_compute04.py','docs/architecture/COMPUTE_CANDIDATE.md','docs/learning_notes/phase-0-4-compute.md','docs/sdk/COMPUTE_DECISIONS.md','docs/sdk/COMPUTE_EVIDENCE.json','docs/sdk/CAPABILITY_MAP.md','reports/PHASE_0_4_REPORT.md'])
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def verify():
    for p in files:
        if p.suffix=='.py': ast.parse(p.read_bytes())
        if p.suffix=='.sh': subprocess.run(['bash','-n',p],check=True)
        if p.suffix=='.md':
            for link in re.findall(r'\]\(([^)]+)\)', p.read_text()):
                if link.startswith(('https:','#')):continue
                target=p.parent/link.split('#')[0]
                if not target.exists():
                    print('Missing:',target)
                    if 'final' in sys.argv:raise ValueError(link)
    for p in e.glob('*.json'):json.loads(p.read_bytes())
    for p in e.glob('*.jsonl'):
        for line in p.read_text().splitlines():json.loads(line)
    m=json.loads((e/'manifest.json').read_bytes())
    for k,h in m['project_hashes'].items():
        p=Path('.lab/dcc')/job.name/k
        assert digest(p)==h and not p.stat().st_mode & 0o222
    for a in m['artifacts']:
        name=a['path']
        assert digest(job/name)==a['sha256']==digest(w/'job.LxxOjJxQ'/name)
    assert digest(w/'install/bin/geometry')==m['components']['geometry']
    assert digest(x/'geometry.cpp')==m['components']['source']
    assert digest(w/'build/compile_commands.json')==m['components']['compile']
    assert digest(Path('.lab/h/sdk/lib/libosdCPU.so'))==m['components']['libosdCPU']
    for p in [*e.glob('*.usda'),*e.glob('*.mtlx')]:
        assert '/home/' not in p.read_text() and '.lab/' not in p.read_text(),p
    assert not subprocess.check_output(['git','diff','--cached','--name-only'])
    print('PASS syntax, metadata, protected hashes and same artifacts, clean index')
verify()
if 'collect' in sys.argv:
    wanted=[p for p in d.glob('*.log') if p.name!='check.log']
    wanted.extend(p for pattern in ['*.maps','*.whl','*.tar.gz','*.deb','build/compile_commands.json','install/bin/*','job.*/baked.usdc','job.*/mesh.txt','job.*/manifest.json','mat.*/*.maps','compat.*/*.maps','feature/files.json','feature/deps','feature/*/CMakeCache.txt','feature/*/compile_commands.json','feature/*/.ninja_log'] for p in w.glob(pattern))
    (e/'local-files.json').write_text(json.dumps({str(p):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(wanted)},indent=2)+'\n')
    for name in ['delivery','checksums.sha256','exit']:
        (e/name).touch()
    files.extend(p for p in e.iterdir() if p.is_file())
    (e/'delivery').write_text(''.join(str(p)+'\n' for p in sorted(files)))
    status=subprocess.check_output(['git','status','-uall','--short','--branch']).decode()
    (e/'exit').write_text(status)
    before=set((d/'entry').read_text().splitlines())
    changed=set(status.splitlines())-before
    new={line[3:] for line in changed}
    assert new==set(map(str,files)),(new-set(map(str,files)),set(map(str,files))-new)
    (e/'checksums.sha256').write_text(''.join(digest(p)+'  '+str(p)+'\n' for p in sorted(files) if p.name!='checksums.sha256'))
    print(len(files),'deliverables')
