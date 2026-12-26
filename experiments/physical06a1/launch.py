"""One worker per task. A result is consumable only with a passing receipt."""
import sys,subprocess,time,os,signal,fcntl,shutil
from pathlib import Path
from source_identity import HERE,LOCK,load,save,sha,check

def runtime(root,lab,v):
    return root/'.lab/physical06a/gen' if v=='WHEEL_REF' else lab/'envs'/v

def command(root,lab,v,device,task,args):
    variant={'ROLLBACK':'SOURCE_PRISTINE','RESTORE':'SOURCE_CUSTOM'}.get(v,v)
    manifest=lab/'manifests'/(variant+'.json')
    digest=(LOCK/(variant+'.sha256')).read_text().strip()
    check(sha(manifest)==digest,'WRONG_BUILD')
    cache=lab/'home'/load(manifest)['build_id']/device
    check(device in ('cpu','cuda'),'UNAVAILABLE_DEVICE')
    cache.mkdir(parents=True,exist_ok=True)
    cuda='/usr/local/cuda-12.8'
    env=dict(HOME=str(cache),PATH=cuda+'/bin:/usr/bin:/bin',LANG='C.UTF-8',
        CUDA_PATH=cuda,CUDA_HOME=cuda,LD_LIBRARY_PATH=cuda+'/lib64',CUDA_VISIBLE_DEVICES='0',
        PXR_WORK_THREAD_LIMIT='4',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1',NUMBA_NUM_THREADS='4',
        PYOPENGL_PLATFORM='egl',MPLBACKEND='Agg',__NV_PRIME_RENDER_OFFLOAD='1')
    env.update(NUMBA_CACHE_DIR=str(cache/'numba'),NUMBA_CACHE_LOCATOR_CLASSES='UserProvidedCacheLocator')
    if variant!='WHEEL_REF':env['LD_LIBRARY_PATH']+=':'+str(lab/'abi')
    prefix=runtime(root,lab,v)
    return list(map(str,[prefix/'bin/python','-IB',HERE/'guard.py',manifest,digest,variant,device,prefix,lab,task,*args])),env

def prepare(root,lab,job):
    job.mkdir(parents=True)
    for p in (lab/'regenerated').iterdir():
        old=root/'reports/phase-0-6a/world'/p.name
        check(load(old)==load(p) if p.suffix=='.json' else sha(old)==sha(p),'INVALID_ARTIFACT')
        shutil.copyfile(old,job/p.name)
    with (job/'exec.log').open('xb') as stream:
        subprocess.run([runtime(root,lab,'WHEEL_REF')/'bin/python','-Bs',root/'experiments/physical06a/exec_input.py',job],
            env=dict(HOME=str(job),PATH='/usr/bin:/bin',OPENBLAS_NUM_THREADS='1'),cwd=root,stdout=stream,stderr=-2,check=True)

def run(root,lab,v,device,job,name,task,*opts):
    out=job/name
    args={'sim':[job,'gen',device,*opts[:2],out,*opts[2:]],'camera':[out],
          'kernels':[job,'quad',device,*opts],'bridge':[job,device,*opts]}.get(task,[])
    cmd,env=command(root,lab,v,device,task,args)
    out.mkdir()
    def cache():
        paths=[p for p in Path(env['HOME']).rglob('*') if p.is_file()]
        return dict(files=len(paths),bytes=sum(p.stat().st_size for p in paths))
    before=cache()
    started=time.monotonic()
    peak=0
    with (lab/'worker.lock').open('a') as lock,(out/'worker.log').open('xb') as stream:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        print(v,name,flush=True)
        proc=subprocess.Popen(['/usr/bin/time','-v','-o','time',*cmd],env=env,cwd=out,stdout=stream,stderr=-2,start_new_session=True)
        try:
            while proc.poll() is None:
                lines=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits'],env=env,text=True)
                for line in lines.splitlines():
                    pid,mem=line.split(', ')
                    try:
                        if os.getpgid(int(pid))==proc.pid:
                            peak=max(peak,int(mem))
                    except ProcessLookupError:pass
                check(peak<=8192 and time.monotonic()-started<600,'BUDGET')
                time.sleep(.45)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid,signal.SIGKILL)
                proc.wait()
            save(out/'result.json',dict(command=cmd,env=env,cache_before=before,cache_after=cache(),rc=proc.returncode,elapsed=time.monotonic()-started,gpu_mib=peak))
    check(proc.returncode==0 and load(out/'verified.json')['manifest']==cmd[4],'UNVERIFIED')
if __name__=='__main__':
    root,lab,v,name,*options=sys.argv[1:]
    job=Path(lab)/'jobs'/v
    if name=='prepare':prepare(Path(root),Path(lab),job)
    else:run(Path(root),Path(lab),v,options[0],job,name,*options[1:])
