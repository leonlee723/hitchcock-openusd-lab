"""Attach a camera before build and sample immediately after the accepted solver's steps."""
from pathlib import Path
import sys, math, time
import numpy as np
from PIL import Image
import genesis as gs
import genesis_adapter
import sim
from contract import require, write
root,backend,device,prefix,hz,out,mode=sys.argv[1:]
out=Path(out)
original=gs.Scene.build
fov=math.degrees(2*math.atan(15.1875/90))
def build(scene,*args,**kwargs):
    global camera
    camera=scene.add_camera(res=(320,180),pos=(0,-12,1.2),lookat=(0,0,1.2),up=(0,0,1),
        near=1.,far=1000000.,fov=fov,GUI=False)
    return original(scene,*args,**kwargs)
gs.Scene.build=build
class Sampled(genesis_adapter.Genesis):
    def __init__(self,m,device):
        super().__init__(m,device)
        self.k=0
        self.capture()
    def capture(self):
        a=self.observe()
        start=time.monotonic()
        rgb,z,ids,_=camera.render(rgb=True,depth=True,segmentation=True)
        require(self.scene.sim.cur_step_global==self.k and np.array_equal(a,self.observe()),'time')
        np.savez(out/f'{self.k}.npz',rgb=rgb,depth=z,ids=ids,state=a)
        Image.fromarray(rgb).save(out/f'{self.k}.png')
        write(out/f'{self.k}.json',dict(step=self.k,timeCode=self.k/10,seconds=self.k/240,
            elapsed=time.monotonic()-start,fov=fov,ids=np.unique(ids).tolist()))
    def advance(self,f):
        super().advance(f)
        self.k+=1
        if self.k in (80,240,480):self.capture()
genesis_adapter.Genesis=Sampled
sim.main(Path(root),backend,device,prefix,int(hz),out,mode)
