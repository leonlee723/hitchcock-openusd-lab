"""Explicit typed dispatch. One worker for the first five, another for reopen."""
import sys,time,os
from kernels import setup,compute
from sim import load
from contract import *
import numpy as np
root=Path(sys.argv[1])
device,mode=sys.argv[2:]
src=load(root,'A')
inputs=read(root/'exec.json')
require(mode in ('warm','cold'),'mode')
ops=setup('quad',device,root)
data=[]
for i in (range(5) if mode=='warm' else [5]):
    item=inputs[str(i)]
    require(item['revision']==src['revision'] and sha(root/'params.usda')==item['source'],'revision')
    for path in ['exec','ordinary']:
        start=time.perf_counter_ns()
        f=check_ref(root,item[path],path+str(i)+'.bin','xy-4x3-f32le-m/v1')
        require(f.stat().st_size==48,'length')
        p=np.fromfile(f,'<f4').reshape(4,3)
        q,row=compute(p,ops,1)
        out=root/f'q-{path}-{device}-{i}.bin'
        with out.open('xb') as stream:stream.write(q.tobytes())
        data.append(dict(version=i,path=path,source=item,device=device,owner=os.getpid(),dispatch=1,
                  total_us=(time.perf_counter_ns()-start)*.001,stats=row,output=ref(out,'xyzr-4x4-f32le-m/v1')))
    require(data[-1]['output']['sha256']==data[-2]['output']['sha256'],'different')
write(root/f'bridge-{device}-{mode}.json',data)

