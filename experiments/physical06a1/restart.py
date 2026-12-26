"""Exercise refusal after managed termination and real cold process restart."""
from launch import *
def restart(root,lab,v,first):
    job=lab/'jobs'/v
    for i,d in enumerate(('cpu','cuda'),first):
        co=job/f'gui-1-{i}'
        lost=co/'load-0'
        evidence=load(co/'observed.json')
        check(evidence['workers'][0]['exit']==-15 and evidence['workers'][0]['last'] and
              not (lost/'verified.json').exists(),'WORKER_LOST')
        run(root,lab,v,d,job,f'restart-{d}','kernels','bench')
        result=job/f'restart-{d}'
        check(load(result/'verified.json')['build']==load(lost/'startup.json')['build'],'WRONG_BUILD')
        print('restart',d,load(result/'bench.json')['pid'],evidence['workers'][0]['last'][-1])
if __name__=='__main__':restart(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
