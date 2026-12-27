from worker import *
from copy import deepcopy
w=Path(sys.argv[1])
source=w/'scenes0/SOURCE_PRISTINE/lit.usda'
q=packet(w,source,8)
def expect(reason,f):
    try:f()
    except ValueError as e:
        check(str(e)==reason,'WRONG_ERROR')
        print(reason,flush=True)
    else:raise AssertionError(reason)
for field,value,reason in [('device','GPU99','UNAVAILABLE_DEVICE'),('sdk','00','ABI_MISMATCH'),
    ('renderer','Storm','WRONG_RENDERER'),('passes',['madeup'],'UNSUPPORTED_PASS')]:
    expect(reason,lambda:validate(w,q|{field:value},q))
for field in ('revision','camera','variant','step','time','build','receipt','source'):
    expect('STALE_REVISION',lambda:validate(w,q|{field:None},q))
for change,reason in [({'step':79},'WRONG_STEP'),({'variant':'SOURCE_CUSTOM'},'WRONG_SOURCE'),
    ({'build':read(w/'scenes0/SOURCE_CUSTOM/transfer.json')['build']},'WRONG_BUILD'),
    ({'receipt':read(w/'scenes0/WHEEL_REF/transfer.json')['receipt']},'WRONG_BUILD'),
    ({'closure':{'../bad':'bad'}},'INVALID_ARTIFACT'),({'closure':{q['source']:'bad'}},'INVALID_ARTIFACT')]:
    altered=q|change
    expect(reason,lambda:validate(w,altered,altered))
for mode,reason in [('missing','BACKEND_LOST'),('cancel','CANCELLED'),('timeout','DEADLINE_EXCEEDED'),('lost','BACKEND_LOST')]:
    expect(reason,lambda:execute(w,'neg'+mode,q,deepcopy(q),mode))
    folder=w/'runs'/('neg'+mode)
    check(not (folder/'complete.json').exists(),'PUBLISHED')
    record=read(folder/'process.json')
    print(mode,record['rc'])
    if mode=='missing':check(record['rc']==5,'DISCOVERY')
    time.sleep(.2)
    try:os.killpg(record['pgid'],0)
    except ProcessLookupError:continue
    raise AssertionError('leak')
execute(w,'retry',q,deepcopy(q))
