"""Audit the completed queue against external locks and the original jobs."""
from worker import *
from consume import consume
from collections import Counter
w=Path(sys.argv[1])
old=R/'.lab/physical061'
lib=digest(w/'install/hydra/hdCycles.so')
def trace(job):
    q=read(job/'request.json')
    src=w/q['source']
    pin=packet(w,src,q['time'],q['device'],q['size'])
    # The initial capture used host before an explicit executable field was added.
    if 'exe' not in q:
        check(pin['exe']=='host','WRONG_HOST')
        pin.pop('exe')
    for k in pin.keys()-{'closure'}:
        check(q[k]==pin[k],k)
    for path,h in q['closure'].items():
        check(pin['closure'][path]==h,'INVALID_ARTIFACT')
    result=dict(request=digest(job/'request.json'),source=q['source'],input=pin['closure'],time=q['time'])
    if src.name.startswith('q-'):
        v=read(w/'jobs/q1/q1/verified.json')
        check(v['manifest']==(R/'experiments/physical06a1/locks/SOURCE_PRISTINE.sha256').read_text().strip(),'Q_BUILD')
        n=src.stem.split('-')[1]
        f='q-'+n[:-1]+'-cuda-'+n[-1]+'.bin'
        check(digest(w/'jobs/q1'/f)==digest(old/'jobs/SOURCE_PRISTINE'/f)==next(x['sha'] for x in read(src.parent/'typed.json') if x['name']==f),'Q_INPUT')
        result.update(backend=v['build'],receipt=digest(w/'jobs/q1/q1/verified.json'),typed=f)
    if src.stem.startswith('litS'):
        d=R/'.lab/compute05/run.vhcwc2lu'
        name=src.stem[3:]
        check(digest(src.with_name(name+'.usdc'))==read(d/'manifest.json')['assets'][name]['sha256'],'EXEC')
        result['execManifest']=digest(d/'manifest.json')
    if (src.parent/'transfer.json').exists():
        tr=read(src.parent/'transfer.json')
        check(tr['handoff']==read(Path(tr['original'])/'handoff.json'),'WRONG_SOURCE')
        for p,h in tr['handoff']['files'].items():
            check(digest(src.parent/p)==h,'STALE')
        if q['variant']!='Newton':
            check(q['variant']==src.parent.name and q['receipt']==digest(src.parent/'gs4/verified.json')
                  and q['build']==read(old/'manifests'/(q['variant']+'.json'))['build_id'],'IDENTITY')
    if (job/'complete.json').exists():
        try:consume(job,result['request'],lib)
        except ValueError as e:
            if str(e)!='DARK':raise
            result['state']='DARK'
        else:result['state']='ACCEPTED_BUFFER'
        maps={l.split()[-1] for l in (job/'maps').read_text().splitlines() if '/' in l}
        for stem in ('libtbb.so','libstdc++.so','libOpenImageIO.so','libusd_hd.so','hdCycles.so'):
            check(len({path for path in maps if Path(path).name.startswith(stem)})==1,'ABI '+stem)
        if q['device']=='CUDA':
            log=(job/'stdout').read_text()
            check('Using locally compiled kernel.' in log and 'device CUDA' in log and
                  'occupancy:' in log and 'RTX 3080 Laptop' in log and
                  digest(next((job/'xdg/cycles/kernels').glob('*.cubin')))==(w/'kernel.lock').read_text().strip(),'DEVICE')
    else:
        result['state']='NO_ARTIFACT'
    result['rc']=read(job/'process.json')['rc']
    return result
def audit_bridge(root):
    for meta in root.glob('bridge-*.json'):
        for row in read(meta):
            src=row['source']
            check(src==read(root/'exec.json')[str(row['version'])],'META')
            for a in (src[row['path']],row['output']):
                f=root/a['file']
                check(f.resolve()==f and f.parent==root and f.stat().st_size==a['bytes'] and digest(f)==a['sha256'],'BRIDGE')
for root in (R/'.lab/physical06a/world.BTGVLpa2',old/'jobs/SOURCE_PRISTINE',old/'jobs/SOURCE_CUSTOM',w/'jobs/q1'):
    audit_bridge(root)
jobs={d.name:trace(d) for d in sorted((w/'runs').iterdir())}
print(Counter(x['state'] for x in jobs.values()))
save(w/'trace.json',jobs)
