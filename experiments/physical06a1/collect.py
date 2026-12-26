"""Index only experiment-owned outputs. Do not recurse into environment or cache trees."""
from matrix import *
import re,json
def collect(root,lab,e):
    indexed={}
    def add(p):
        check(p.is_file() and p.resolve()==p and p.is_relative_to(root),'INVALID_ARTIFACT')
        indexed[p.relative_to(root).as_posix()]=dict(bytes=p.stat().st_size,sha256=sha(p))
    def emit(folder,name,data):
        p=e/folder/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')
    for p in lab.iterdir():
        if not p.is_file():continue
        if p.suffix in ('.rc','.time','.log','.exit','.conflict','.approved','.install','.deb') or p.name in (
            'glsl.tar.xz','before-matrix','check.py','measure','after1','resume','compile','resource-plan.json',
            'comparison.json','source-inventory.json','retained.diff','rehearsal-history','realqd.ls','compare-first.py'):
            add(p)
    for n in ['InRelease','Packages.gz','key.asc','toolchain','history','recover-final','before-matrix','cache-incident.sha256','recover-comparison.json','repeat-cuda.json','isolated-camera.json','prep-SOURCE_PRISTINE','prep-SOURCE_CUSTOM','prepare0','drill-v1.sh','second','resolve','verifytool.log']:
        if (lab/n).is_file():add(lab/n)
    for p in (lab/'chunks').glob('*.deb'):add(p)
    for p in (lab/'wheels').glob('*.whl'):add(p)
    for p in (lab/'deps').glob('*.json'):add(p)
    for n in ['Q0d','Q1','Q2','G0','G1','G2']:
        add(lab/n/'source')
        for p in (lab/n/'dist').glob('*.whl'):add(p)
        if n in ('Q0d','Q1'):
            for pattern in ('CMakeCache.txt','build.ninja','compile_commands.json','.ninja_log'):
                for p in (lab/n/'src/build').glob('*/'+pattern):add(p)
    add(lab/'abi/libz3.so.4')
    for p in (lab/'manifests').iterdir():
        add(p)
        if p.suffix=='.json':
            shutil.copyfile(p,e/'build-manifests'/p.name)
    for p in lab.glob('*.abi.json'):
        add(p)
        shutil.copyfile(p,e/'runtime-manifests'/p.name)
    for folder in ['jobs','negative','regenerated']:
        for p in sorted((lab/folder).rglob('*')):
            if p.is_symlink() or not p.is_file() or 'home' in p.relative_to(lab).parts or 'app' in p.relative_to(lab).parts:continue
            add(p)
    for p in (lab/'jobs/SOURCE_PRISTINE').glob('gui-*/observed.json'):
        info=load(p)
        if not info.get('studio') or info['studio']=='None':continue
        d=Path(info['studio'])
        check(d.parent==root/'.lab' and d.name.startswith('studio.'),'WRONG_SOURCE')
        for file in [d/'events.jsonl',*d.glob('*.png')]:add(file)
    for v in (*V,'UPDATE','ROLLBACK'):
        job=lab/'jobs'/v
        rows={}
        for p in sorted(job.glob('*/result.json')):
            d=p.parent
            r=load(p)
            row=dict(rc=r['rc'],elapsed=r['elapsed'],gpu_mib=r['gpu_mib'],cache=[r.get('cache_before'),r.get('cache_after')])
            if (d/'startup.json').exists():row['preflight_s']=load(d/'startup.json')['check_s']
            if (d/'verified.json').exists():
                info=load(d/'verified.json')
                info.pop('maps')
                row.update(info)
                row['elapsed_worker']=row.pop('elapsed')
                row['elapsed']=r['elapsed']
                row['evidence']=str(d.relative_to(root))
                row['peak_kib']=int(re.search(r'Maximum resident set size .*?: (\d+)',(d/'time').read_text())[1])
                if v!='WHEEL_REF':
                    if str(Path(row['native']).relative_to(root)) not in indexed:add(Path(row['native']))
                    for f in (Path(row['qd']).parent/'_lib').rglob('*.bc'):add(f)
            rows[d.name]=row
        emit('runtime-manifests',v+'.json',rows)
    for p in sorted((lab/'negative').glob('*/cases.json')):emit('negative-tests',p.parent.name+'.json',load(p))
    for p in (lab/'negative').glob('cases.json'):emit('negative-tests','cases.json',load(p))
    emit('comparison','summary.json',load(lab/'comparison.json'))
    for n in ('G0','G1','G2','Q0','Q0b','Q0c','Q0d','Q1','Q2'):
        log=(lab/(n+'.log')).read_text(errors='replace')
        detail=[line for line in log.splitlines() if any(s in line for s in
            ('error:', 'timed out','CMake Error','Successfully built','CMake version','The CXX compiler identification','Compiling LLVM byte','Building wheel','*** Created'))]
        (e/'build-logs'/n).write_text('rc='+str((lab/(n+'.rc')).read_text().strip())+'\n'+
            '\n'.join(s.replace(str(root),'$ROOT')[:400] for s in detail[:25])+'\n')
    emit('','local-files.json',dict(sorted(indexed.items())))
    print(len(indexed),sum(v['bytes'] for v in indexed.values()))
if __name__=='__main__':collect(*map(Path,sys.argv[1:]))
