"""Measure raw delegate output. Buffers start at lower left. Sensor arrays start at top left."""
from worker import *
import numpy as np
from PIL import Image, ImageDraw
from itertools import product
w=Path(sys.argv[1])
runs=w/'runs'
def raw(name,buf='primId'):
    d=runs/name
    width,h=read(d/'request.json')['size']
    arr=np.fromfile(d/(buf+'.bin'),'<i4' if buf.endswith('Id') else '<f4').reshape(h,width,-1)[::-1]
    return arr.squeeze()
def interior(mask):
    h,b=mask.shape
    p=np.pad(mask,2)
    return np.logical_and.reduce([p[i:i+h,j:j+b] for i,j in product(range(5),repeat=2)])
def bounds(m):
    y,x=np.where(m)
    return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
def info(name):
    d=runs/name
    rec=read(d/'complete.json')
    check(all((d/p).stat().st_size==n and digest(d/p)==h for p,(n,h) in rec['files'].items()),'digest')
    ids=raw(name)
    paths={int(i):p for i,p in re.findall(r'^id (\d+) (\S+)',(d/'stdout').read_text(),re.M)}
    rgb=raw(name,'color')[:,:,:3]
    return dict(stats=rec['stats'],wall=rec['wall'],peak=max([r[2] for r in rec['samples']],default=None),
        converged=re.findall(r'converged ([0-9.]+)',(d/'stdout').read_text()),
        paths={path:[i,bounds(ids==i),int((ids==i).sum())] for i,path in paths.items()},
        visible=bool(np.ptp(rgb)>.02 and rec['stats']['rgb'][2]>100))
report={d.name:info(d.name) for d in runs.iterdir() if (d/'complete.json').exists()}
res=dict(render=report)
errors={}
for v in ('Newton','SOURCE_PRISTINE','SOURCE_CUSTOM'):
    tr=read(w/'scenes0'/v/'transfer.json')
    for t in ([8] if v=='SOURCE_CUSTOM' else (0,8,24,48)):
        name=v+str(t)
        for path,frames in tr['projection'].items():
            _,u,b,a,c=frames[t]
            corners=np.array([[480+1600*x/(12-z),270-1600*(y-1.2)/(12-z)] for x,y,z in product(*zip(a,c))])
            expect=np.r_[corners.min(0),corners.max(0)]
            i,box,num=report[name]['paths'][path+'/Visual']
            errors[name+path]=float(np.max(np.abs(box-expect)))
res['maxBoxEdgeErrorPx']=errors
res['planes']={}
for i,z in enumerate((10,14)):
    mask=interior(raw('planes')==i)
    res['planes'][i]=dict(n=int(mask.sum()),zErr=float(abs(raw('planes','depth')[mask]-z).max()),
        normalErr=float(np.linalg.norm(raw('planes','normal')[mask]-[0,0,1],axis=1).max()))
res['dynamic']={}
for t in (0,8,24,48):
    name='aligned'+str(t)
    a=np.load(w.parent/f'jobs/dynamic2/dynamic2/{10*t}.npz')
    for j,i in enumerate((0,2,4),1):
        x=a['ids']==j
        y=raw(name)==i
        z=raw(name,'depth')
        m=interior(y)
        delta=np.abs(z[m]-a['depth'][m])
        res['dynamic'][str(t)+'/'+str(i)]=dict(n=int(m.sum()),xor=int((x!=y).sum()),
            interiorWrongID=int((~x&m).sum()),maxDepthError=float(delta.max()),depthOutliers=int((delta>.02).sum()))
res['static']={}
for d in [R/'.lab/physical06a/world.BTGVLpa2',*sorted((R/'.lab/physical061/jobs').glob('*/sensor')),
          *sorted((R/'.lab/physical061/jobs').glob('*/isolated-camera')),w.parent/'jobs/camera1/camera1',w.parent/'jobs/noMSAA/noMSAA']:
    if not (d/'sensor.npz').exists():continue
    a=np.load(d/'sensor.npz')
    z=a['depth']
    m=a['ids']==1
    err=m!=(abs(z-2.5)<.02)
    res['static'][str(d.relative_to(R))]=dict(mismatch=int(err.sum()),away=int((err&(interior(m)|interior(~m))).sum()),
        center=float(z[45,80]),off=float(z[45,110]),mask=bounds(m))
res['difference']={}
for a,b in [('base',n) for n in ('repeat','dim','rough','metal','blur','dof','subdiv','instances','curves','area','moving')]+[
    ('S0','S2'),('q-exec0','q-exec2'),('q-exec2','q-ordinary2'),('SOURCE_PRISTINE8','SOURCE_CUSTOM8'),
    ('cloth0','cloth12'),('softstiffdrag0','softstiffdrag12')]:
    res['difference'][a+'-'+b]=[float(np.mean(abs(raw(a,'color')[:,:,:3]-raw(b,'color')[:,:,:3]))),int((raw(a)!=raw(b)).sum())]
res['gui']={}
for v in ('Newton','SOURCE_PRISTINE'):
    view=next((w/'scenes0'/v).glob('view.*/viewport.json'))
    data=read(view)
    dt=np.diff(data['ticks'])*1000
    res['gui'][v]=[len(dt),*np.percentile(dt,[50,95,100]).tolist(),data['gpu']]
save(w/'analysis.json',res)
def sheet(names,name):
    img=Image.new('RGB',(4*320,((len(names)+3)//4)*206),(22,27,35))
    draw=ImageDraw.Draw(img)
    for i,key in enumerate(names):
        if key.startswith('storm'):
            _,v,t=key.split()
            p=next((w/'scenes0'/v).glob('view.*/f'+t+'.png'))
        elif key.startswith('sensor'):p=w.parent/f"jobs/dynamic2/dynamic2/{key.split()[1]}.png"
        else:p=runs/key/'preview.png'
        frame=Image.open(p)
        frame.thumbnail((320,180))
        x,y=i%4*320,i//4*206
        img.paste(frame,(x,y))
        draw.text((x+6,y+183),key,fill='white')
    img.save(w/(name+'.png'))
sheet([v+str(t) for v in ('Newton','storm Newton ','SOURCE_PRISTINE','storm SOURCE_PRISTINE ','aligned','sensor ') for t in
       ((0,80,240,480) if v=='sensor ' else (0,8,24,48))],'motion')
sheet(['base','dim','area','planes','subdiv','curves','instances','moving','rough','metal','blur','dof',
       'S0','S2','q-exec0','q-exec2','cloth0','cloth12','softstiffdrag0','softstiffdrag12','SOURCE_CUSTOM8',
       'direct','repeat']+(['gpu2'] if 'gpu2' in report else []),'features')
