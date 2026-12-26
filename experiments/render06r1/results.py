"""Measure only immutable files authenticated by the completed job receipt."""
from pathlib import Path
from itertools import combinations,product
import sys,re,json,statistics,hashlib
import numpy as np
from PIL import Image,ImageDraw
from worker import digest,read,save,check
w=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=True)
runs=w/'runs'
def raw(name,channel):
    r=runs/name
    width,height=read(r/'request.json')['size']
    return np.fromfile(r/(channel+'.bin'),'<i4' if channel.endswith('Id') else '<f4').reshape(height,width,-1)[::-1].squeeze()
def interior(m):
    h,b=m.shape
    p=np.pad(m,2)
    return np.logical_and.reduce([p[y:y+h,x:x+b] for x,y in product(range(5),repeat=2)])
def bounds(m):
    y,x=np.where(m)
    if not x.size:return []
    return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
def paths(name):
    return {p:int(i) for i,p in re.findall(r'^id (\d+) (\S+)',(runs/name/'stdout').read_text(),re.M)}
def obj(name,path):return raw(name,'primId')==paths(name).get('/World/Props/'+path,-9999)
def measure(r):
    rec=read(r/'complete.json')
    check(all((r/p).stat().st_size==n and digest(r/p)==h for p,(n,h) in rec['files'].items()),'invalid '+r.name)
    q=read(r/'request.json')
    check(all(digest(w/k)==v for k,v in q['closure'].items()),'stale')
    log=(r/'stdout').read_text()
    timing=(r/'time').read_text()
    return dict(device=q['device'],job=r.name,status=rec['status'],profile=q['profile'],wall=rec['wall'],queue=rec['queueSeconds'],
        stage=float(re.search('stage_seconds ([0-9.e+-]+)',log)[1]),convergence=float(re.search(r'converged ([0-9.e+-]+)',log)[1]),
        rssKiB=int(re.search(r'Maximum resident set size .*?: (\d+)',timing)[1]),cpuSeconds=sum(float(re.search(k+r' time .*?: ([.0-9]+)',timing)[1]) for k in ('User','System')),
        peakMiB=max([s[2] for s in rec['samples']],default=None),rgb=rec['stats']['rgb'],paths=paths(r.name),receipt=digest(r/'complete.json'))
def diff(a,b):
    ids=raw(a,'primId')
    m=np.zeros_like(ids,dtype=bool)
    for i in np.unique(ids[ids>=0]):m|=interior(ids==i)
    assert m.any()
    rgb=abs(raw(a,'color')[:,:,:3]-raw(b,'color')[:,:,:3])
    return dict(mae=float(rgb.mean()),maxRGB=float(rgb.max()),pixels=int(m.sum()),idMismatch=int(np.sum(ids[m]!=raw(b,'primId')[m])),
        normalMax=float(np.linalg.norm(raw(a,'normal')[m]-raw(b,'normal')[m],axis=1).max()),
        depthMax=float(abs(raw(a,'depth')[m]-raw(b,'depth')[m]).max()))
def sheet(groups,name,cols):
    img=Image.new('RGB',(320*cols,206*((len(groups)+cols-1)//cols)),(24,29,38))
    draw=ImageDraw.Draw(img)
    for i,k in enumerate(groups):
        x,y=320*(i%cols),206*(i//cols)
        frame=Image.open(runs/k/'preview.png')
        frame.thumbnail((320,180))
        img.paste(frame,(x,y))
        draw.text((x+8,y+184),k,fill='white')
    img.save(out/name)
stats={r.name:measure(r) for r in sorted(runs.iterdir()) if (r/'complete.json').exists()}
save(out/'trace.json',dict(receipts=stats,rejected=[r.name for r in sorted(runs.iterdir()) if not (r/'complete.json').exists()]))
comparison={}
modes=('CPU','CUDA','OPTIX')
for scene in ('base','adapt','complex','physics'):
    result=comparison[scene]={'warm':{},'pairs':{},'ratios':{}}
    for dev in modes:
        prefix=dev+'_'+scene+'_'
        if prefix+'0' not in stats:continue
        result[dev]=stats[prefix+'0']
        jobs=[stats[prefix+str(i)] for i in range(1,4) if prefix+str(i) in stats]
        if not jobs:continue
        values=[r['wall'] for r in jobs]
        result['warm'][dev]=dict(n=len(jobs),min=min(values),median=statistics.median(values),max=max(values),
            repeat=[diff(prefix+'0',j['job']) for j in jobs],resources=jobs)
    for a,b in combinations(modes,2):
        key=a+'-'+b
        sa,sb=[v+'_'+scene+'_0' for v in (a,b)]
        if not {sa,sb}<=stats.keys():continue
        qa,qb=[read(runs/v/'request.json') for v in (sa,sb)]
        assert qa|{'device':b}==qb
        metric=diff(sa,sb)
        result['pairs'][key]=metric
        metric['strict']=metric['mae']<=1e-4 and metric['idMismatch']==0 and metric['depthMax']<=1e-4
        if scene in ('complex','physics'):metric['colorWithinBudget']=metric['mae']<=.03
        if {a,b}<=result['warm'].keys():result['ratios'][key]=result['warm'][a]['median']/result['warm'][b]['median']
        if scene=='complex':
            err=abs(raw(sa,'color')[:,:,:3]-raw(sb,'color')[:,:,:3])
            Image.fromarray(np.uint8(np.clip(err*20,0,1)*255)).save(out/('difference-x20-'+key+'.png'))
save(out/'device-comparison.json',comparison)
sheet([k for s in comparison for d in modes if (k:=d+'_'+s+'_0') in stats],'comparison.png',3)
if 'standmesh' not in stats:sys.exit()
sheet(['instances','adapt','standalone','standmesh','tex','texflip','texsrgb','CPU_complex_0','double','expose','unnorm','dark','sphere1','sphere2','lit-red','lit-blue'],'controls.png',4)
geom={}
for name in ('instances','adapt','standalone','standmesh'):
    row=geom[name]={}
    for part in ['Ball','Parent/Cube','Group/Proto','Box/Visual']:
        mask=obj(name,part)
        row[part]=dict(bounds=bounds(mask),pixels=int(mask.sum()))
    if name=='adapt':
        b=obj(name,'Ball')
        yy,xx=np.mgrid[:180,:320]
        f=320*45/27
        # Ray from camera through pixel center, parameterized by positive camera-z.
        u,v=(xx+.5-160)/f,(89.5-yy)/f
        aa=1+u*u+v*v
        bb=u*1.15+v*.03+12.5
        cc=1.15**2+.03**2+12.5**2-.78**2
        discr=bb**2-aa*cc
        pred=discr>=0
        dep=(bb-np.sqrt(np.maximum(discr,0)))/aa
        row['sphereOracle']=dict(bounds=bounds(pred),maskXor=int(np.sum(b!=pred)),zErrorCenter=float(abs(raw(name,'depth')[89,209]-dep[89,209])))
        g=obj(name,'Group/Proto')
        row['instances']=[dict(expectedCenter=[160+f*x/12,90-f/12],observed=bounds(g&(xx<167 if x<0 else xx>=167))) for x in (-.2,.5)]
lights={}
for name in ('instances','double','expose','unnorm','dark','sphere1','sphere2'):
    c=raw(name,'color')[:,:,:3]
    lights[name]=dict(roi=float(c[70:104,66:110].mean()),peak=float(c.max()))
for name,row in lights.items():row['ratio']=row['roi']/lights['sphere1' if name=='sphere2' else 'instances']['roi']
lights['sin2']=float(np.pi*np.sin(np.deg2rad(.53/2))**2)
colors={}
for name in ('base','metal','rough','tex','texflip','texsrgb','lit-red','lit-blue','preview-red','preview-blue'):
    a=raw(name,'color')[:,:,:3]
    colors[name]=dict(mean=a.mean((0,1)).tolist(),center=a[70:104,66:110].mean((0,1)).tolist(),floor=a[155:175,107:215].mean((0,1)).tolist())
for a,b in [('tex','texflip'),('tex','texsrgb'),('base','rough'),('base','metal')]:colors[a+'-'+b]=diff(a,b)
save(out/'controls.json',dict(geometry=geom,lights=lights,colors=colors))
sheet(['close'+part+str(t) for part in ('cloth','softstiffdrag') for t in (0,12,24)],'deformation.png',3)
