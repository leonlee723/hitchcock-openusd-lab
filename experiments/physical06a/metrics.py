"""Condense raw records without replacing them. Times in seconds unless named."""
from contract import *
from statistics import median
import sys
import numpy as np
root=Path(sys.argv[1])
def stats(vals):
    return [round(float(f(vals)),5) for f in (min,median,max)]
for d in sorted(root.glob('gui-*')):
    r=read(d/'observed.json')
    data=[json.loads(line) for line in (d/'samples.jsonl').read_text().splitlines()]
    gpu=[list(map(int,line.split(',')[1:])) for line in (d/'gpu/stdout').read_text().splitlines() if line.count(',')==2]
    print(d.name,round(r['elapsed'],3),'util%/MiB',list(map(max,zip(*gpu))))
    for k in ('gui','load'):
        rows=[v[k] if k=='gui' else v[k][0] for v in data if v[k]]
        if rows:print(k,'peak KiB,CPU s',max(v['VmHWM'] for v in rows if v and 'VmHWM' in v),max(v['cpu_s'] for v in rows if v))
    replies=[v for v in r['events'] if 'ticks' in v]
    print('ticks',stats([v['ticks'] for v in replies]),'ms',stats([v['elapsed_ms'] for v in replies if v.get('elapsed_ms') is not None]))
for d in sorted(root.glob('view.*')):
    if not (d/'viewport.json').exists():continue
    v=read(d/'viewport.json')
    print(d.name,v['gpu'],[v['f'+str(i)]['centroid'] for i in [0,8,24,48]])
    if 'stream' in v:
        live=v['stream']
        a=np.load(root/'live1/states.npy',allow_pickle=False)
        require(all(np.array_equal(a[o['step'],:,:3],o['xyz']) for o in live),'live mismatch')
        print(len(live),'ages ms',stats([o['age_ms'] for o in live]))
for backend in ['nt','gs']:
    for j in range(1,6):
        r=read(root/(backend+str(j))/'session.json')
        print(r['run_id'],round(r['build_s'],3),round(r['step_observe_s'],3),r['peak_kib'])
    vals=(root.parent/(backend+'.gpu')).read_text().splitlines()[1:]
    print('GPU MiB',stats([int(row.split(',')[1].split()[0]) for row in vals if row.count(',')==2]))
for name in ['A','B']:
    r=read(root/('nw'+name+'-direct.json'))
    print(name,'direct',r['body_q'][0],r['body_inertia'][0],r['shape_scale'][-1])
    r=read(root/('gen'+name+'-direct.json'))
    print(name,'direct',[(o['links'],o['mass'],o['inertia']) for o in r if o['mass']==2])
for k in ['cpu','cuda']:
    data=read(root/f'bridge-{k}-warm.json')
    print('bridge us',k,[round(o['total_us']) for o in data])

