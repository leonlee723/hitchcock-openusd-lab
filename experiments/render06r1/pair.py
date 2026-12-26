"""Reuse the frozen Cycles interior mask for both Genesis sensor conditions."""
from worker import *
from itertools import product
import numpy as np
root=Path(sys.argv[1])
out={}
for run in ('dynamic3','dynamicSingle'):
    item=out[run]={}
    d=root/'jobs'/run/run
    assert digest(d/'states.npy')==digest(root/'scenes0/SOURCE_PRISTINE/gs4/states.npy')
    for t in (0,8,24,48):
        source=root/f'second/runs/aligned{t}'
        ids=np.fromfile(source/'primId.bin','<i4').reshape(180,320)[::-1]
        z=np.fromfile(source/'depth.bin','<f4').reshape(180,320)[::-1]
        observation=np.load(d/f'{10*t}.npz')
        for j,i in enumerate((0,2,4),1):
            pad=np.pad(ids==i,2)
            valid=np.logical_and.reduce([pad[a:a+180,b:b+320] for a,b in product(range(5),repeat=2)])
            dz=np.abs(z[valid]-observation['depth'][valid])
            item[f'{t}/{i}']=dict(n=int(valid.sum()),badID=int((observation['ids'][valid]!=j).sum()),badDepth=int((dz>.02).sum()),max=float(dz.max()),mean=float(dz.mean()))
    print(run,sum(v['n'] for v in item.values()),sum(v['badID'] for v in item.values()),sum(v['badDepth'] for v in item.values()),max(v['max'] for v in item.values()))
save(root/'sensor-pair.json',out)
