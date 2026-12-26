from contract import *
import sys
import numpy as np
root=Path(sys.argv[1])
def states(name):
    r=read(root/name/'session.json')
    require(r['complete'] and r['model']==read(root/'nt1/session.json')['model'],'scope')
    return np.load(check_ref(root/name,r['output'],'states.npy','poses-v1'),allow_pickle=False)
a=states('coast')
b=states('replay')
print('vx at .1 s',a[24,:,7],b[24,:,7],'final displacement',b[-1,:,0]-a[-1,:,0])
require(np.max(abs(a[:25,:,7]))<1e-5 and np.allclose(b[24,:,7],[.6,.2],atol=.003) and
    np.max(abs(a[:25,:,2]-b[:25,:,2]))<1e-5,'control')
