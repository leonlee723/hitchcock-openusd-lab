from genesis_adapter import boot
from contract import *
import numpy as np,sys
root=Path(sys.argv[1])
gs,torch=boot('cpu')
scene=gs.Scene(show_viewer=False)
scene.add_entity(gs.morphs.Box(size=(2,1,1),fixed=True))
cam=scene.add_camera(res=(160,90),pos=(0,-3,0),lookat=(0,0,0),up=(0,0,1),fov=40,GUI=False)
scene.build()
rgb,z,ids,_=cam.render(rgb=True,depth=True,segmentation=True)
from PIL import Image
Image.fromarray(rgb).save(root/'sensor.png')
np.savez(root/'sensor.npz',depth=z,ids=ids)
print(rgb.shape,z.shape,ids.shape,z[45,80],z[45,110],ids[45,80],ids[0,0])
require(z.shape==(90,160) and abs(z[45,80]-2.5)<.02 and abs(z[45,110]-2.5)<.02 and ids[45,80]!=ids[0,0],'z depth')
