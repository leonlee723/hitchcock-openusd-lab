"""Bounded, single-writer, trusted local experiment. No publishing."""
from pathlib import Path
import hashlib, json, math, re

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def read(path):
    return json.loads(Path(path).read_bytes())

def write(path, value):
    with Path(path).open('x') as out:
        json.dump(value,out,allow_nan=False,indent=1)

def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def key(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,allow_nan=False).encode()).hexdigest()

def ref(path, schema):
    p=Path(path)
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,90}',p.name) and p.absolute()==p.resolve()
            and p.is_file() and p.stat().st_nlink==1 and 0<p.stat().st_size<=32000000,"artifact")
    return dict(file=p.name,bytes=p.stat().st_size,sha256=sha(p),schema=schema)

def check_ref(root,info,name,schema):
    require(info==ref(root/name,schema),"bad ref")
    return root/name

def valid(model):
    require(model["frame"]=="Z-up SI" and model["dt"] in (1/240,1/480) and
            model["duration"]==2 and model["gravity"]==[0,0,-9.81],"units or time")
    require([v['id'] for v in model['objects']]==['Ground','LightBox','HeavyBox'],'identity')
    for i,v in enumerate(model["objects"]):
        require(v["path"]=="/World/Props/"+v["id"],"object path")
        require(v["collider"]=="box" and v["dynamic"]==bool(i) and
                len(v["size"])==len(v["pos"])==3 and all(.001<=d<=10 for d in v["size"])
                and all(abs(d)<=10 for d in v["pos"]),"geometry")
        require(0<=v["mu"]<=1 and v["bounce"]==0,"material")
        if i:
            require(0<v["mass"]<=100 and len(v["inertia"])==3 and
                    all(math.isclose(t,s,rel_tol=1e-5) for t,s in zip(v["inertia"],moment(v["size"],v["mass"]))),"mass/inertia")
            require(v['pos'][2]>=v['size'][2]/2 and v["com"]==[0,0,0],"overlap or COM")
    key(model)
    return model

def moment(d,m):
    return [m*(d[(i+1)%3]**2+d[(i+2)%3]**2)/12 for i in range(3)]

def review(decision,source,patch,known):
    require(known and decision==dict(scope="synthetic-test-only",source=source,patch=patch,accept=True),"no approval")

def action(a,rev,step):
    require(a["revision"]==rev and a["frame"]=="world-Z" and a["unit"]=="N" and
            a["target"] in ("LightBox","HeavyBox") and step==a["step"]<=a["expires"]
            and math.isfinite(a["fx"]) and abs(a["fx"])<=12,"action")
    return a["fx"]

def projection_field(field:dict,old:dict,allowed:set)->None:
    require(field['origin'] in ('derived','estimated','authored','measured') and
            field['field'] in allowed and field['proof'] and field['revision']==old['revision'] and
            field['unit']==old['unit'] and field['prim']==old['prim'],'provenance')
    if old['origin'] in ('authored','measured'):
        require(field['value']==old['value'],'protected')
    if field['field']=='proxy':
        require(len(field['value'])==3 and all(math.isclose(a,b,rel_tol=1e-6)
                for a,b in zip(field['value'],old['extent'])),'coverage')
    key(field)

def verify_snapshot(root:Path,snap:dict)->None:
    import struct,ast
    r=snap['session']
    require(r['revision']==key(snap['closure']) and snap['project']==root.name and snap['schema']=='snapshot-v1' and r['run_id']=='nt4' and
            r['backend']=='nw' and r['settings']['version']=='1.9.0' and r['settings']['device']=='cuda:0' and
            r['model']==key([r['projection'],'nw','cuda']) and r['complete'] and
            r['shape']==[481,2,13] and r['dtype']=='<f4' and r['dt']==1/240 and
            len(snap['frames'])==49 and snap['fps']==24 and snap['closure']==read(root/'A.json')['closure'],'scope')
    file=check_ref(root/'nt4',r['output'],'states.npy','poses-v1')
    with file.open('rb') as f:
        require(f.read(8)==b'\x93NUMPY\x01\x00','npy')
        length=int.from_bytes(f.read(2),'little')
        require(length<4096 and ast.literal_eval(f.read(length).decode('ascii'))==
                dict(descr='<f4',shape=(481,2,13),fortran_order=False),'header')
        data=f.read()
    require(len(data)==481*104,'size')
    for i,row in enumerate(snap['frames']):
        require(row['step']==i*10 and row['frame']==i and abs(row['seconds']-i/24)<1e-7 and
            row['contacts']==r['contacts'][10*i] and len(row['state'])==2,'time')
        for j,a in enumerate(row['state']):
            require(tuple(a)==struct.unpack_from('<13f',data,(20*i+j)*52) and all(map(math.isfinite,a)),'copy')

