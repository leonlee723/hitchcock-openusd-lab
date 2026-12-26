"""Isolated CPU process for MaterialX-enabled SDK; no formal SDK in this loader."""
import os,json,time,subprocess,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image
w=Path(sys.argv[1])
n=w/'mx2'
sdk=Path.cwd()/'.lab/compute04/feature/sdk'
py=Path.cwd()/'.lab/h/py/cpython-3.12.16-linux-x86_64-gnu'
src=w/'regression/mat.00000001'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
jobs={}
for label in ['candidate-red','candidate-blue','candidate-flat','preview-red','preview-blue']:
    for profile in ['direct','lit']:
        name=profile+'-'+label
        d=n/name
        d.mkdir()
        source=src/(label+'.usda')
        scene=source
        if profile=='lit':
            scene=d/'lit.usda'
            scene.write_text('#usda 1.0\n(\n subLayers = [@'+os.path.relpath(source,d)+'@]\n metersPerUnit = 1\n upAxis = "Y"\n)\nover "World" {\n over "Lights" {\n  over "Key" {\n   bool inputs:normalize = 1\n  }\n }\n}\n')
        env=dict(PATH='/usr/bin:/bin',HOME=str(d),TMPDIR=str(d),PXR_PLUGINPATH_NAME=str(n/'install/hydra'),CYCLES_DEVICE='CPU',CYCLES_LOGGING='1',CYCLES_LOGGING_LEVEL='info',PXR_WORK_THREAD_LIMIT='4',OMP_NUM_THREADS='4',
            LD_LIBRARY_PATH=':'.join(map(str,[sdk/'lib',py/'lib',*sorted((n/'libs').glob('*/lib'))])))
        cmd=list(map(str,['taskset','-c','0-3',n/'host',scene,'/World/Cameras/Top',0,336,192,'CPU',8]))
        t=time.monotonic()
        with (d/'stdout').open('x') as log,(d/'stderr').open('x') as err:
            rc=subprocess.call(cmd,cwd=d,env=env,stdout=log,stderr=err,timeout=180)
        r=jobs[name]=dict(elapsed=time.monotonic()-t,rc=rc,command=cmd,source=digest(source),plugin=digest(n/'install/hydra/hdCycles.so'),environment=env)
        if rc==0:
            paths={l.split()[-1] for l in (d/'maps').read_text().splitlines() if '/' in l}
            assert str(n/'install/hydra/hdCycles.so') in paths
            assert all(p.startswith(str(sdk)+'/') for p in paths if '/libusd_' in p)
            assert 'device CPU' in (d/'stdout').read_text()
            rgb=np.fromfile(d/'color.bin','<f4').reshape(192,336,4)[::-1,:,:3]
            assert np.isfinite(rgb).all()
            r.update(color=digest(d/'color.bin'),mean=rgb.mean((0,1)).tolist(),roi=rgb[80:112,140:196].mean((0,1)).tolist(),peak=float(rgb.max()))
            Image.fromarray(np.uint8(np.clip(rgb,0,1)**(1/2.2)*255)).save(d/'preview.png')
        print(name,rc,r.get('roi'),flush=True)
        (n/'results.json').write_text(json.dumps(jobs,indent=2))
