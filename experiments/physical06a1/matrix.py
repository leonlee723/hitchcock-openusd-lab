"""Serial benchmark. Refuse incomplete work on resume. Never overwrite an attempt."""
from launch import *
V=('WHEEL_REF','SOURCE_PRISTINE','SOURCE_CUSTOM')
SIM=dict(gs1=('cpu','A',240,'run'),gs2=('cpu','B',240,'run'),gs3=('cpu','A',480,'run'),
         gs4=('cuda','A',240,'run'),gs5=('cuda','B',240,'run'),coast=('cpu','A',240,'coast'),
         ga0=('cpu','A',240,'plain0'),ge0=('cpu','A',240,'width0'),ge2=('cpu','A',240,'width2'),
         ge3=('cpu','A',240,'width3'))
def suite(root,lab,variants,mode):
    def execute(v,name,device,task,*args):
        job=lab/'jobs'/v
        if (job/name).exists():
            cmd,_=command(root,lab,v,device,task,[])
            check(load(job/name/'result.json')['rc']==0 and
                  load(job/name/'verified.json')['manifest']==cmd[4],'UNVERIFIED')
            return
        run(root,lab,v,device,job,name,task,*args)
    if mode=='screen':
        for v in variants:
            for d in ('cpu','cuda'):
                execute(v,'qd-'+d,d,'qtest')
                execute(v,'smoke-'+d,d,'sim','A',240,'run')
            execute(v,'rigid','cpu','gtest')
            execute(v,'raster','cpu','camera')
    elif mode=='measure':
        for i in range(3):
            for d in ('cpu','cuda'):
                for v in variants[i:]+variants[:i]:
                    execute(v,f'{d}-{i}',d,'kernels','bench')
        for d in ('cpu','cuda'):
            for m in ('warm','cold'):
                for v in variants:execute(v,d+'-'+m,d,'bridge',m)
        for i,(name,(d,p,hz,m)) in enumerate(SIM.items()):
            k=i%len(variants)
            for v in variants[k:]+variants[:k]:execute(v,name,d,'sim',p,hz,m)
        for v in variants:execute(v,'sensor','cpu','camera')
    elif mode=='recovery':
        for v in variants:
            for d in ('cpu','cuda'):
                execute(v,'restore-'+d,d,'kernels','bench')
                execute(v,'solve-'+d,d,'sim','A',240,'run')
    else:raise ValueError(mode)
if __name__=='__main__':
    root,lab,mode,*variants=sys.argv[1:]
    suite(Path(root),Path(lab),variants or V,mode)
