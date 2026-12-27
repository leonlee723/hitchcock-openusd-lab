"""Opt-in deterministic 8-bit linear PNG bake, never replace the source."""
from worker import *
import numpy as np
from PIL import Image
import shutil
n=Path(sys.argv[1])
dst=n/'calibration/bake'
dst.mkdir()
for name in ('planes.usda','patchraw.usda'):shutil.copyfile(n/'fixtures2'/name,dst/name)
src=n/'fixtures2/check.png'
c=np.asarray(Image.open(src)).astype(float)/255
b=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
Image.fromarray(np.rint(b*255).astype('uint8')).save(dst/'check.png')
cmd=list(map(str,['taskset','-c','0-3',n/'host',dst/'patchraw.usda','/World/Cameras/Front',0,320,180,'CPU',8]))
with (dst/'stdout').open('x') as so,(dst/'stderr').open('x') as se:
    subprocess.run(cmd,env=environment(n,dst,'CPU'),cwd=dst,stdout=so,stderr=se,timeout=180,check=True)
assert 'device CPU' in (dst/'stdout').read_text() and str(n/'install/hydra/hdCycles.so') in (dst/'maps').read_text()
def image(folder):return np.fromfile(folder/'color.bin','<f4').reshape(180,320,4)[::-1,:,:3]
output=image(dst)
errors=[]
for side in read(n.parent/'results/uv.json')['patchraw']:
    for cell in side['samples']:
        x,y=cell['u'],cell['v']
        ref=image(dst.parent/('red-linearized' if cell['expectedRed'] else 'blue-linearized'))
        errors.append(float(np.abs(ref[y-2:y+3,x-2:x+3]-output[y-2:y+3,x-2:x+3]).mean()))
save(dst/'bake.json',dict(command=cmd,source=digest(src),derived=digest(dst/'check.png'),color=digest(dst/'color.bin'),mean=float(np.mean(errors)),max=max(errors),cells=len(errors)))
Image.fromarray(np.uint8(np.clip(output,0,1)**(1/2.2)*255)).save(dst/'preview.png')
print(np.mean(errors),max(errors))
