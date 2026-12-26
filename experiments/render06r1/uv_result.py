"""Sample projected cell centers. Camera z=12, left x=-1.5,z=2, right x=1.5,z=-2."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw
w=Path(sys.argv[1])
out=Path(sys.argv[2])
folder=w/'runs'
images=sorted(r.name for r in folder.glob('patch*') if (r/'complete.json').exists())
sheet=Image.new('RGB',(960,204*((len(images)+2)//3)),(25,28,34))
draw=ImageDraw.Draw(sheet)
data={}
for i,key in enumerate(images):
    x,y=i%3*320,i//3*204
    sheet.paste(Image.open(folder/key/'preview.png'),(x,y))
    draw.text((x+5,y+182),key,fill='white')
    rgb=np.fromfile(folder/key/'color.bin','<f4').reshape((180,320,4))[::-1,:,:3]
    receipt=data[key]=[]
    for center,z in [(-1.5,10),(1.5,14)]:
        cells=[]
        for row in range(4):
            for col in range(4):
                u=int(160+320*45/27*(center-.75+.5*col)/z)
                v=int(90-320*45/27*(.75-.5*row)/z)
                c=rgb[v-2:v+3,u-2:u+3].mean((0,1))
                cells.append(dict(u=u,v=v,rgb=c.tolist(),expectedRed=bool((row+col+int(key=='patchflip'))%2),red=bool(c[0]>c[2])))
        receipt.append(dict(samples=cells,correct=sum(c['red']==c['expectedRed'] for c in cells),mean=np.mean([c['rgb'] for c in cells],axis=0).tolist()))
sheet.save(out/'uv.png')
(out/'uv.json').write_text(json.dumps(data,indent=1))
