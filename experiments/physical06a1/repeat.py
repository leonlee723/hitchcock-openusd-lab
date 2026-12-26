"""Counterbalance all six variant orders, preserving the 0.6A kernel and its 12 repeats."""
from itertools import permutations
from statistics import median,quantiles
from matrix import *
def repeat(root,lab,device):
    result={}
    for i,order in enumerate(permutations(V)):
        for v in order:
            job=lab/'jobs'/v
            name='repeat-'+device+'-'+str(i)
            d=job/name
            if not d.exists():run(root,lab,v,device,job,name,'kernels','bench')
            check(load(d/'result.json')['rc']==0 and load(d/'verified.json')['manifest']==
                  (LOCK/(v+'.sha256')).read_text().strip(),'UNVERIFIED')
            raw=load(d/'bench.json')['raw']
            row=result.setdefault(v,{})
            for r in raw:
                key=str(r['n'])
                check(r['max_abs']<3e-6 and len(r['launch_sync_us'])==12,'INVALID_ARTIFACT')
                timings=[sum(p) for p in r['launch_sync_us']]
                data=row.setdefault(key,dict(processes=[],all_us=[],digest=r['digest']))
                check(data['digest']==r['digest'],'INVALID_ARTIFACT')
                data['processes'].append(median(timings))
                data['all_us'].extend(timings)
    for v,row in result.items():
        for size,data in row.items():
            ref=result[V[0]][size]
            check(data['digest']==ref['digest'],'INVALID_ARTIFACT')
            data.update(p50=median(data['all_us']),p95=quantiles(data['all_us'],n=20,method='inclusive')[18],
                matched_ratios=[a/b for a,b in zip(data['processes'],ref['processes'])])
            print(v,size,round(data['p50'],2),round(data['p95'],2),round(median(data['matched_ratios']),3))
    save(lab/('repeat-'+device+'.json'),result)
if __name__=='__main__':repeat(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
