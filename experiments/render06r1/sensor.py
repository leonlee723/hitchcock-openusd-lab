"""Ray vs. three analytic world boxes. No fit to rendered images."""
from worker import *
import numpy as np
from itertools import product
w=Path(sys.argv[1])
tr=read(w/'scenes0/SOURCE_PRISTINE/transfer.json')
yy,xx=np.mgrid[:180,:320]
f=320*45/27
rays=np.stack(((xx+.5-160)/f,(89.5-yy)/f,-np.ones_like(xx)),axis=-1)
eye=np.array([0,1.2,12])
def hit(lo,hi):
    a=(lo-eye)/rays
    b=(hi-eye)/rays
    near=np.minimum(a,b).max(2)
    far=np.maximum(a,b).min(2)
    return np.where(far>=near,near,np.inf)
def interior(m):
    p=np.pad(m,2)
    return np.logical_and.reduce([p[i:i+180,j:j+320] for i,j in product(range(5),repeat=2)])
def errors(x):
    return dict(mae=float(np.abs(x).mean()),signed=float(x.mean()),max=float(np.abs(x).max()),over2cm=int((abs(x)>.02).sum()))
report={}
for t in (0,8,24,48):
    variant=sys.argv[3] if len(sys.argv)>3 else 'dynamic3'
    root=w/'jobs'/variant/variant
    clock=read(root/f'{10*t}.json')
    assert clock['timeCode']==t and clock['step']==10*t and abs(clock['seconds']-t/24)<1e-8
    a=np.load(root/f'{10*t}.npz')
    names=['Ground','LightBox','HeavyBox']
    boxes=[[[-5,-.2,-2],[5,0,2]]]+[tr['projection']['/World/Props/'+key][t][-2:] for key in names[1:]]
    z=np.stack([hit(*box) for box in boxes])
    nearest=z.min(0)
    valid=np.isfinite(nearest)
    job=w/'second/runs'/('aligned'+str(t))
    if (job/'complete.json').exists():
        ids=np.fromfile(job/'primId.bin','<i4').reshape(180,320)[::-1]
        depth=np.fromfile(job/'depth.bin','<f4').reshape(180,320)[::-1]
    for i,key in enumerate(names):
        mask=interior(valid&(z.argmin(0)==i))
        actual=a['depth'][mask]
        ref=nearest[mask]
        radial=ref*np.linalg.norm(rays[mask],axis=1)
        row=report[str(t)+'/'+key]=dict(n=int(mask.sum()),genesisZ=errors(actual-ref),genesisRange=errors(actual-radial),genesisWrong=int((a['ids'][mask]!=i+1).sum()))
        if (job/'complete.json').exists():
            row.update(cyclesZ=errors(depth[mask]-ref),cyclesWrong=int((ids[mask]!=i*2).sum()))
save(Path(sys.argv[2]),report)
