from worker import *
w=Path(sys.argv[1])
kernels={str(p.relative_to(w)):digest(p) for p in (w/'install').rglob('*.zst')}
if not (w/'kernels.json').exists(): save(w/'kernels.json',kernels)
check(read(w/'kernels.json')==kernels,'KERNEL_DRIFT')
for device in sys.argv[2:]:
    for kind,src,t in [('base','fixtures2/base.usda',0),('adapt','fixtures2/adapt.usda',0),('complex','fixtures2/complex.usda',0),('physics','scenes0/SOURCE_PRISTINE/lit.usda',8)]:
        for i in range(1 if w.name!='second' else 4):
            name=f'{device}_{kind}_{i}'
            q=packet(w,w/src,t,device)
            try:execute(w,name,q,q.copy())
            except Exception as e:
                print('FAILED',name,e,flush=True)
                if i==0:break
