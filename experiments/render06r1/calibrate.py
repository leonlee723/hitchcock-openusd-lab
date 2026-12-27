"""Compare actual PNG samples to constant raw and explicitly linearized shader values."""
from worker import *
import numpy as np
from PIL import Image
n=Path(sys.argv[1])
folder=n/'calibration'
folder.mkdir()
identity=read(n/'identity.json')
assert identity['host']['sha256']==digest(n/'host')
assert identity['plugin']['sha256']==digest(n/'install/hydra/hdCycles.so')
base=n/'fixtures2/planes.usda'
cube=read(n.parent/'results/uv.json')
report={}
sample=lambda path:np.fromfile(path,'<f4').reshape(180,320,4)[::-1,:,:3]
test=sample(n/'runs/patchraw/color.bin')
for code,rgb in [('red',(192,32,24)),('blue',(30,110,230))]:
    for transform in ['raw','linearized']:
        d=folder/(code+'-'+transform)
        d.mkdir()
        c=np.array(rgb)/255
        if transform=='linearized':c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
        text=base.read_text().replace('(-30, 20, 0)','(0, 0, 0)').replace('(0.7, 0.3, 0.1)',str(tuple(map(float,c))))
        assert text.count("inputs:diffuseColor = "+str(tuple(map(float,c))))==2
        path=d/'source.usda'
        path.write_text(text)
        cmd=list(map(str,['taskset','-c','0-3',n/'host',path,'/World/Cameras/Front',0,320,180,'CPU',8]))
        with (d/'stdout').open('x') as so,(d/'stderr').open('x') as se:
            subprocess.run(cmd,env=environment(n,d,'CPU'),cwd=d,stdout=so,stderr=se,timeout=180,check=True)
        assert 'device CPU' in (d/'stdout').read_text()
        assert str(n/'install/hydra/hdCycles.so') in (d/'maps').read_text()
        color=sample(d/'color.bin')
        assert np.isfinite(color).all()
        errors=[]
        for side in cube['patchraw']:
            for cell in side['samples']:
                if cell['expectedRed']!=(code=='red'):continue
                x,y=cell['u'],cell['v']
                errors.append(float(np.abs(test[y-2:y+3,x-2:x+3]-color[y-2:y+3,x-2:x+3]).mean()))
        report[d.name]=dict(command=cmd,mae=float(np.mean(errors)),samples=len(errors),source=digest(path),color=digest(d/'color.bin'),rgb=c.tolist())
        Image.fromarray(np.uint8(np.clip(color,0,1)**(1/2.2)*255)).save(d/'preview.png')
save(folder/'color.json',report)
print({k:v['mae'] for k,v in report.items()})
