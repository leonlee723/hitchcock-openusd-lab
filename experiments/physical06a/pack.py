from validate import inspect_run
from contract import *
import sys
root=Path(sys.argv[1])
folder=root/sys.argv[2]
r=read(folder/'session.json')
arr=inspect_run(folder)
src=read(root/'A.json')
require(r['source']=='A' and r['projection']==src['model'],'unsupported projection')
frames=[dict(step=i,seconds=i*r['dt'],frame=i//10,state=arr[i].tolist(),contacts=r['contacts'][i])
    for i in range(0,len(arr),10)]
write(root/'snap.json',dict(schema='snapshot-v1',project=root.name,closure=src['closure'],
      session=r,frames=frames,fps=24,seed=6081,valid_steps=[0,480]))
