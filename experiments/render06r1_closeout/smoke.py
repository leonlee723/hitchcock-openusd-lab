"""Execute pinned hosts from second, redirect all writes to an exclusive directory."""
import json
import os
import signal
import subprocess
import sys
import time
from contextlib import nullcontext
from pathlib import Path

import numpy as np
from PIL import Image
from evidence import DEVICES, JOB, REPORT, compare, identity, load, observe, raw, require
from capability_guard import accept, facts
from worker import PASSES, digest, environment, read, save, validate
from lease import gpu, lease


def render(root: Path, device: str, kind: str) -> dict:
    tag=device+'_'+kind
    out=root/tag
    out.mkdir()
    ref=JOB/'runs'/(tag+'_0')
    q=read(ref/'request.json')
    pin=facts('CPU_'+kind+'_0')
    require(accept(pin,['beauty'])['semantic'] and pin['revision']==q['revision'],'profile')
    require(read(JOB/'runs'/('CPU_'+kind+'_0')/'request.json')['closure']==q['closure'],'scene')
    validate(JOB,dict(q,size=tuple(q['size'])),dict(q,size=tuple(q['size'])))
    require(q['device']==device and q['exe']=='host','target')
    elf=identity(JOB,device,q)
    save(out/'request.json',q)
    env=environment(JOB,out,device)
    env['OPTIX_CACHE_PATH']=str(out/'optix')
    cmd=list(map(str,['taskset','-c','0-3',JOB/q['exe'],JOB/q['source'],q['camera'],
                      q['time'],*q['size'],device,q['samples']]))
    rec=dict(cmd=cmd,env=env,elf=elf,request=digest(out/'request.json'),gpuMiB=[],published=False)
    with (lease(root,tag) if device!='CPU' else nullcontext()), (out/'stdout').open('x') as so, (out/'stderr').open('x') as se:
        start=time.monotonic()
        proc=subprocess.Popen(cmd,env=env,cwd=out,stdout=so,stderr=se,start_new_session=True)
        try:
            while proc.poll() is None:
                require(time.monotonic()-start<q['deadline'],'deadline')
                if device!='CPU':
                    rows=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_memory',
                        '--format=csv,noheader,nounits'],text=True)
                    total=0
                    for row in rows.splitlines():
                        pid,mem=map(int,row.split(','))
                        try:
                            if os.getpgid(pid)==proc.pid:
                                total+=mem
                        except ProcessLookupError:
                            continue
                    rec['gpuMiB'].append(total)
                    require(total<=8192 and gpu()['free']>=2048,'GPU budget')
                time.sleep(.04)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid,signal.SIGKILL)
            rec.update(rc=proc.wait(),wall=time.monotonic()-start)
            save(out/'process.json',rec)
    require(rec['rc']==0 and (device=='CPU' or max(rec['gpuMiB'],default=0)>0),'worker')
    observe(JOB,out,device)
    delta=compare(out,ref,kind=='adapt')
    pix=raw(out)['color'][:,:,:3]
    Image.fromarray(np.uint8(np.clip(pix,0,1)**(1/2.2)*255)).save(out/'preview.png')
    result=dict(device=device,scene=q['source'],time=q['time'],elf=elf,rc=0,delta=delta,
                wall=rec['wall'],gpuMiB=max(rec['gpuMiB'],default=0),publish=False,
                hashes={name:digest(out/(name+'.bin')) for name in PASSES})
    save(out/'complete.json',result)
    return result


if __name__=='__main__':
    root=Path(sys.argv[1])
    require(root.resolve()==root and root.parent.parent==Path.cwd()/'.lab' and
            root.parent.name.startswith('phase06r1-closeout.'),'isolation')
    root.mkdir()
    require(gpu()['uuid']==load(REPORT+'gpu-resource-inventory.json')['device']['uuid'],'GPU')
    results=[render(root,device,'adapt') for device in DEVICES]
    results.append(render(root,'CPU','physics'))
    print(json.dumps(results,indent=2))
