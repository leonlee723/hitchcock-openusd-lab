import os,subprocess,sys,time,signal
from pathlib import Path
from lease import lease
w=Path(sys.argv[1])
x=Path(__file__).resolve().parent
assert w.parent==Path.cwd()/'.lab' and w.name.startswith('phase06r1.') and w.resolve()==w
for name in sys.argv[2:]:
    with lease(w,name):
        if name.startswith('interop'):
            dst=w/name
            dst.mkdir()
            env=dict(HOME=str(dst),PATH='/usr/local/cuda-12.8/bin:/usr/bin:/bin',CUDA_VISIBLE_DEVICES='0',TMPDIR=str(dst),LD_LIBRARY_PATH='/usr/local/cuda-12.8/lib64:'+str(w/'abi'),OMP_NUM_THREADS='4')
            with (dst/'log').open('x') as log:
                proc=subprocess.Popen([w/'envs/SOURCE_PRISTINE/bin/python','-IB',x/'interop.py'],cwd=dst,env=env,stdout=log,stderr=-2,start_new_session=True)
                try:
                    start=time.monotonic()
                    while proc.poll() is None:
                        rows=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits'],text=True)
                        for row in rows.splitlines():
                            pid,mb=map(int,row.split(','))
                            if pid==proc.pid:
                                print(name,time.monotonic()-start,pid,mb,flush=True)
                                assert mb<=8192
                        assert time.monotonic()-start<120
                        time.sleep(.15)
                finally:
                    if proc.poll() is None:os.killpg(proc.pid,signal.SIGKILL)
                    print(name,proc.wait())
        else:
            task={'q':'bridge','d':'sim','c':'camera','n':'camera'}[name[0]]
            rc=subprocess.call([sys.executable,'-B',x/'physics.py',w,name,task])
            print(name,rc,flush=True)
