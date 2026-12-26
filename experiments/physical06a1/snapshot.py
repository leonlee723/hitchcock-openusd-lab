import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"physical06a"))
from world import *
from source_identity import LOCK,load

def verify_snapshot(root:Path,snap:dict)->None:
    import struct,ast
    r=snap['session']
    require(r['revision']==key(snap['closure']) and snap['project']==root.name and snap['schema']=='snapshot-v1' and r['run_id']=='gs4' and
            r['backend']=='gen' and r['settings']['version']=='1.7.0' and r['settings']['device']=='cuda' and
            r['model']==key([r['projection'],'gen','cuda']) and r['complete'] and
            r['shape']==[481,2,13] and r['dtype']=='<f4' and r['dt']==1/240 and
            len(snap['frames'])==49 and snap['fps']==24 and snap['closure']==read(root/'A.json')['closure'],'scope')
    file=check_ref(root/'gs4',r['output'],'states.npy','poses-v1')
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

    folder=root/'gs4'
    receipt=read(folder/'verified.json')
    require(read(folder/'result.json')['rc']==0 and receipt['variant']==root.name and
        receipt['task']=='sim' and receipt['device']=='cuda' and receipt['probe']==[480] and
        receipt['manifest']==(LOCK/(root.name+'.sha256')).read_text().strip() and
        receipt['build']==load(root.parents[1]/'manifests'/(root.name+'.json'))['build_id'],'receipt')
