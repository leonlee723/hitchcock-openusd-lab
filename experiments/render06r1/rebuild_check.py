"""Compare actual CPU, CUDA and OptiX output from two separately installed builds."""
from worker import *
import numpy as np
root=Path(sys.argv[1])
first,second=root/'second',root/'repeat'
out={}
for mode in ('CPU','CUDA','OPTIX'):
    for kind in ('base','adapt','complex','physics'):
        job=f'{mode}_{kind}_0'
        a,b=[p/'runs'/job for p in (first,second)]
        src,other=[read(p/'request.json') for p in (a,b)]
        assert src['closure']==other['closure'] and src['device']==other['device']
        for base,d in [(first,a),(second,b)]:
            record=read(d/'complete.json')
            assert record['rc']==0 and str(base/'install/hydra/hdCycles.so') in (d/'maps').read_text()
            assert digest(d/'request.json')==record['request']
        row=out[job]={}
        for c in PASSES:
            dt='<i4' if c.endswith('Id') else '<f4'
            l,r=[np.fromfile(p/(c+'.bin'),dt) for p in (a,b)]
            row[c]=dict(identical=bool(np.array_equal(l,r)),mae=float(abs(l-r).mean()),max=float(abs(l-r).max()))
        row['within']=row['color']['mae']<=1.e-4 and row['primId']['identical'] and row['depth']['max']<=1.e-4
save(root/'rebuild-check.json',out)
print('matched',sum(d['within'] for d in out.values()),'of',len(out))
