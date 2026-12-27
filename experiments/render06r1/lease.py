"""One physical GPU, one cooperating heavy process group. No driver isolation."""
import os, time, json, subprocess, fcntl
from pathlib import Path
from contextlib import contextmanager

def gpu():
    line=subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=uuid,pci.bus_id,memory.total,memory.free,utilization.gpu','--format=csv,noheader,nounits'],text=True)
    uid,pci,total,free,util=line.strip().split(', ')
    return dict(uuid=uid,pci=pci,total=int(total),free=int(free),util=int(util))

@contextmanager
def lease(root:Path,owner:str,request=8192,timeout=30):
    start=time.monotonic()
    def event(state,**extra):
        with (root/'lease.jsonl').open('a') as log:
            print(json.dumps(dict(time=time.time(),pid=os.getpid(),owner=owner,MiB=request,state=state,**gpu(),**extra)),file=log)
    event('REQUEST')
    if not 0<request<=8192:
        event('DENIED')
        raise ValueError('BUDGET')
    with (root/'physical.lock').open('a') as fd:
        queued=False
        while True:
            try:
                fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if not queued:event('QUEUED')
                queued=True
                if (root/(owner+'.cancel')).exists():
                    event('CANCELLED')
                    raise ValueError('CANCELLED')
                if time.monotonic()-start>timeout:
                    event('TIMEOUT')
                    raise TimeoutError(owner)
                time.sleep(.1)
        if gpu()['free']<request+2048:
            event('DENIED')
            raise ValueError('BUDGET')
        event('ACQUIRED',wait=time.monotonic()-start)
        try: yield
        finally:event('RELEASED')
