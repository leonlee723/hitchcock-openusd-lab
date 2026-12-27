"""Submit two real GPU renders while the card is reserved. Test execution stays serial."""
from worker import *
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy

w=Path(sys.argv[1])
root=w.parent
def expect(code,fn):
    try:fn()
    except (ValueError,TimeoutError) as e:
        check(str(e)==code,'unexpected '+str(e))
        print('rejected',code,flush=True)
        return
    raise AssertionError(code)
def reserve(name,amount=8192):
    with lease(root,name,amount,timeout=.2):pass
expect('BUDGET',lambda:reserve('oversize',8193))
with lease(root,'duplicate'):
    expect('duplicate',lambda:reserve('duplicate'))
    (root/'withdraw.cancel').touch(exist_ok=False)
    expect('CANCELLED',lambda:reserve('withdraw'))
def render(name,device,mode='normal'):
    q=packet(w,w/'fixtures2/adapt.usda',0,device)
    execute(w,name,q,deepcopy(q),mode)
with ThreadPoolExecutor(max_workers=2) as pool:
    with lease(root,'queueBarrier'):
        futures=[pool.submit(render,'queued'+device,device) for device in ['CUDA','OPTIX']]
        for _ in range(80):
            queued={e['owner'] for e in map(json.loads,(root/'lease.jsonl').read_text().splitlines()) if e['state']=='QUEUED'}
            if all(w.name+'-queued'+dev in queued for dev in ('CUDA','OPTIX')):break
            time.sleep(.05)
        else:raise RuntimeError('queue not observed')
    for task in futures:task.result()
for mode,reason in [('hidden','BACKEND_LOST'),('cancel','CANCELLED'),('lost','BACKEND_LOST'),('timeout','DEADLINE_EXCEEDED'),('wrong','BACKEND_LOST')]:
    expect(reason,lambda:render('gpuFail'+mode,'CUDA',mode))
    assert not (w/'runs'/('gpuFail'+mode)/'complete.json').exists()
render('gpuRecovery','CUDA')
