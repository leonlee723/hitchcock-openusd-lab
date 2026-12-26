"""Trusted local render queue. Immutable caller pins, per-attempt scratch and atomic receipts."""
import fcntl, hashlib, json, os, signal, subprocess, sys, time, re
from pathlib import Path
R=Path(__file__).resolve().parents[2]
SDK=R/'.lab/h/sdk'
PY=R/'.lab/h/py/cpython-3.12.16-linux-x86_64-gnu'
PASSES=['color','depth','normal','primId','instanceId']
LIMITS=json.loads(Path(__file__).with_name('limits.json').read_bytes())

def digest(p:Path)->str:
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,indent=1,allow_nan=False))
def check(ok,msg):
    if not ok:raise ValueError(msg)
def packet(w,src,t,device='CPU',size=(320,180)):
    path=src.parent
    h=path/'transfer.json'
    source=read(h) if h.exists() else {}
    layers=[src]
    if source:layers+=[path/n for n in source['handoff']['files']]
    if h.exists():layers.append(h)
    if src.stem.startswith('litS'):layers.append(path/(src.stem[3:]+'.usdc'))
    if src.name.startswith('q-'):layers.append(path/'typed.json')
    if src.name.startswith('candidate-'):
        layers.append(path/(src.stem.split('-')[1]+'.mtlx'))
    if src.name.startswith('q-'):
        job=w/'jobs/q1'
        kind=src.stem.split('-')[1][:-1]
        index=src.stem[-1]
        layers.extend([job/('q-'+kind+'-cuda-'+index+'.bin'),job/'q1/verified.json',job/'bridge-cuda-warm.json',job/'exec.json'])
    exe='hostRefine' if src.stem in ('rounded','cage') else 'host'
    return dict(exe=exe,renderer='HdCyclesPlugin',library=digest(w/'install/hydra/hdCycles.so'),
        sdk=digest(SDK/'usd-sdk-manifest.json'),host=digest(w/exe),device=device,
        variant=source.get('variant',path.name),build=source.get('build'),receipt=source.get('receipt'),
        revision=source.get('handoff',{}).get('revision',digest(src)),run=source.get('handoff',{}).get('run'),
        step=t*10 if src.stem in ('motion','lit') else None,time=t,
        camera='/World/Cameras/'+('Top' if src.suffix=='.usdc' or src.stem.startswith(('litS','candidate-','preview-')) else 'Front'),
        source=str(src.relative_to(w)),closure={str(p.relative_to(w)):digest(p) for p in layers},
        size=size,samples=8,passes=PASSES,deadline=180,publish=False)
def validate(w,q,pinned):
    check(q['renderer']=='HdCyclesPlugin','WRONG_RENDERER')
    check(q['device'] in ('CPU','CUDA'),'UNAVAILABLE_DEVICE')
    check(q['passes']==PASSES,'UNSUPPORTED_PASS')
    check(q['sdk']==digest(SDK/'usd-sdk-manifest.json'),'ABI_MISMATCH')
    check(q==pinned,'STALE_REVISION')
    for key,h in q['closure'].items():
        p=w/key
        check(not Path(key).is_absolute() and p.resolve()==p and p.is_relative_to(w) and
              p.is_file() and digest(p)==h,'INVALID_ARTIFACT')
    check(q['source'] in q['closure'] and q['library']==digest(w/'install/hydra/hdCycles.so')
          and q['exe'] in ('host','hostRefine') and q['host']==digest(w/q['exe']),'WRONG_BUILD')
    if q['step'] is not None:
        check(q['step']==q['time']*10 and 0<=q['time']<=48,'WRONG_STEP')
        d=(w/q['source']).parent
        tr=read(d/'transfer.json')
        check(q['variant']==tr['variant']==d.name and q['revision']==tr['handoff']['revision'],'WRONG_SOURCE')
        if q['variant']!='Newton':
            v=read(d/'gs4/verified.json')
            pin=R/'experiments/physical06a1/locks'/(d.name+'.sha256')
            check(v['variant']==d.name and v['manifest']==pin.read_text().strip() and
                q['build']==v['build'] and q['receipt']==digest(d/'gs4/verified.json'),'WRONG_BUILD')
def environment(w,out,device):
    libs=[SDK/'lib',PY/'lib',*sorted((w/'libs').glob('*/lib')),Path('/usr/local/cuda-12.8/lib64')]
    return dict(PATH='/usr/local/cuda-12.8/bin:/usr/bin:/bin',HOME=str(out),TMPDIR=str(out),
        LD_LIBRARY_PATH=':'.join(map(str,libs)),PXR_PLUGINPATH_NAME=str(w/'install/hydra'),
        PXR_WORK_THREAD_LIMIT='4',OMP_NUM_THREADS='4',XDG_CACHE_HOME=str(out/'xdg'),
        CUDA_CACHE_PATH=str(out/'cuda'),CUDA_VISIBLE_DEVICES='0',CYCLES_LOGGING='1',
        CYCLES_LOGGING_LEVEL='info',CYCLES_DEVICE=device)
def execute(w,name,q,pinned,mode='normal'):
    check(w.parent==R/'.lab' and w.resolve()==w and w.name.startswith('phase06r.') and
          re.fullmatch('[A-Za-z0-9_-]+',name),'SCOPE')
    out=w/'runs'/name
    out.mkdir(parents=True)
    save(out/'request.json',q)
    validate(w,q,pinned)
    device=q['device']
    env=environment(w,out,device)
    if device=='CUDA' and (w/'kernel.lock').exists():
        import shutil
        kernel=w/'kernel/cycles_kernel_sm_86_124FFF6F669783D1B4B244F0AAC06466.cubin'
        check(digest(kernel)==(w/'kernel.lock').read_text().strip(),'WRONG_KERNEL')
        target=out/'xdg/cycles/kernels'/kernel.name
        target.parent.mkdir(parents=True)
        shutil.copyfile(kernel,target)
        check(digest(target)==digest(kernel),'WRONG_KERNEL')
        save(out/'kernel.json',dict(sha256=digest(kernel),name=kernel.name))
    if q['exe']=='hostRefine':env['REFINE_TEST']='1'
    if mode=='missing':env.pop('PXR_PLUGINPATH_NAME')
    cmd=list(map(str,['/usr/bin/time','-v','-o','time','/usr/bin/taskset','-c','0-3',w/q['exe'],w/q['source'],
          q['camera'],q['time'],*q['size'],device,q['samples']]))
    start=time.monotonic()
    rec=dict(job=name,cmd=cmd,env=env,request=digest(out/'request.json'),samples=[],published=False)
    with (w/'worker.lock').open('a') as lock,(out/'stdout').open('x') as so,(out/'stderr').open('x') as se:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if device=='CUDA':
            free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).splitlines()[0])
            check(free>=10240,'BUDGET')
        proc=subprocess.Popen(cmd,env=env,cwd=out,start_new_session=True,stdout=so,stderr=se)
        rec['pgid']=proc.pid
        try:
            while proc.poll() is None:
                dt=time.monotonic()-start
                if mode=='lost':os.killpg(proc.pid,signal.SIGKILL);break
                check(mode!='cancel' and not (out/'cancel').exists(),'CANCELLED')
                check(dt<q['deadline'] and mode!='timeout','DEADLINE_EXCEEDED')
                if device=='CUDA':
                    rows=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits'],env=env,text=True)
                    for row in rows.splitlines():
                        pid,mem=map(int,row.split(','))
                        try:
                            if os.getpgid(pid)==proc.pid:
                                rec['samples'].append([dt,pid,mem])
                                check(mem<=8192,'RESOURCE_EXHAUSTED')
                        except ProcessLookupError:pass
                time.sleep(.05)
        finally:
            if proc.poll() is None:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
            rec.update(rc=proc.wait(),wall=time.monotonic()-start)
            save(out/'process.json',rec)
    check(rec['rc']==0,'BACKEND_LOST')
    log=(out/'stdout').read_text()
    check('renderer HdCyclesPlugin' in log and 'device '+device in log and 'converged ' in log,'WRONG_RENDERER')
    maps={l.split()[-1] for l in (out/'maps').read_text().splitlines() if '/' in l}
    check(str(w/'install/hydra/hdCycles.so') in maps and all(p.startswith(str(SDK)+'/') for p in maps if '/libusd_' in p),'ABI_MISMATCH')
    if device=='CUDA':check(rec['samples'] and any('/libcuda.so.' in p for p in maps),'GPU_UNVERIFIED')
    import numpy as np
    from PIL import Image
    width,height=q['size']
    stats={}
    for a,c in zip(PASSES,(4,1,3,1,1)):
        p=out/(a+'.bin')
        check(p.stat().st_size==width*height*c*4,'SHAPE')
        values=np.fromfile(p,'<i4' if a.endswith('Id') else '<f4').reshape(height,width,c)[::-1]
        check(np.isfinite(values).all(),'INVALID_ARTIFACT')
        stats[a]=[float(values.min()),float(values.max())]
        if a=='color':
            rgb=values[:,:,:3]
            stats['rgb']=[float(rgb.max()),float(rgb.mean()),int((rgb.max(axis=2)>.001).sum())]
            Image.fromarray(np.uint8(np.clip(rgb,0,1)**(1/2.2)*255)).save(out/'preview.png')
    validate(w,q,pinned)
    rec.update(stats=stats,files={p.name:[p.stat().st_size,digest(p)] for p in out.iterdir() if p.is_file()})
    save(out/'pending',rec)
    (out/'pending').replace(out/'complete.json')
    print(name,rec['wall'],stats['rgb'],flush=True)
if __name__=='__main__':
    w=Path(sys.argv[1])
    q=packet(w,w/sys.argv[3],int(sys.argv[4]),sys.argv[5],tuple(map(int,sys.argv[6:8])))
    execute(w,sys.argv[2],q,q.copy())
