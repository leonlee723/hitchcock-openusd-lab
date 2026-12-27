"""Rebuild the four bridge scenes from this run's verified CUDA payloads."""
import sys,time,hashlib,json
from pathlib import Path
import numpy as np
from pxr import Usd,UsdGeom
w=Path(sys.argv[1])
dst=w/'rebake'
dst.mkdir()
job=w/'jobs/q1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
receipt=read(job/'q1/verified.json')
assert receipt['device']=='cuda' and receipt['task']=='bridge'
rows=[]
for record in read(job/'bridge-cuda-warm.json'):
    kind,i=record['path'],record['version']
    if i not in [0,2]: continue
    name=f'q-{kind}{i}.usda'
    data=job/f'q-{kind}-cuda-{i}.bin'
    source=job/f'{kind}{i}.bin'
    assert sha(data)==record['output']['sha256']
    start=time.monotonic()
    a=np.fromfile(source,'<f4').reshape(4,3).astype(float)
    b=np.fromfile(data,'<f4').reshape(4,4)
    expect=np.column_stack((.25-a[:,1],a[:,0]-.125,a[:,2]+.5,np.linalg.norm(a,axis=1)))
    assert np.max(abs(expect-b))<3e-6
    path=w/'fixtures2'/name
    stage=Usd.Stage.Open(str(path))
    mesh=UsdGeom.Mesh.Get(stage,'/World/Props/Result/Visual')
    assert mesh.GetPointsAttr().Set(b[:,:3].tolist())
    assert stage.GetRootLayer().Export(str(dst/name))
    assert sha(dst/name)==sha(path)
    rows.append(dict(file=name,source=sha(data),bytes=data.stat().st_size,usd=sha(path),usdBytes=path.stat().st_size,revision=record['source']['revision'],seconds=time.monotonic()-start))
assert len(rows)==4
(dst/'trace.json').write_text(json.dumps(rows,indent=2))
