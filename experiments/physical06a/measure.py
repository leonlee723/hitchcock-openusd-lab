"""Record independent processes; serialized GPU, no unbounded queues."""
import subprocess,time,sys,os
from contract import *
import statistics
repo=Path(__file__).resolve().parents[2]
root=Path(sys.argv[1])
group=Path(sys.argv[2])
group.mkdir()
summary={}
for i in range(3):
    for idx in range(6):
        kind,device=[('cpp','cpu'),('numpy','cpu'),('quad','cpu'),('warp','cpu'),('quad','cuda'),('warp','cuda')][(idx+i)%6]
        name=f'{kind}-{device}-{i+1}'
        cmd=['bash','experiments/physical06a/bench.sh',str(root),kind,device,str(i+1)]
        start=time.monotonic()
        with (group/(name+'.gpu')).open('x') as gpu,(group/(name+'.log')).open('x') as log:
            mon=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,memory.used,utilization.gpu',
                '--format=csv,noheader,nounits','-lms','100'],stdout=gpu)
            try:
                r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=120)
                wall=time.monotonic()-start
            finally:
                mon.terminate()
                mon.wait()
        rec=dict(command=cmd,exit=r.returncode,wall=wall)
        print(json.dumps(rec),flush=True)
        require(r.returncode==0,name)
        vram=[int(s.split(',')[1]) for s in (group/(name+'.gpu')).read_text().splitlines() if s.count(',')==2]
        summary[name]=dict(**read(root/name/'bench.json'),**rec,vram_peak_mib=max(vram,default=None))
write(group/'raw.json',summary)
for k in ('cpp-cpu','numpy-cpu','quad-cpu','warp-cpu','quad-cuda','warp-cuda'):
    tests=[v for n,v in summary.items() if n.startswith(k)]
    for j,size in enumerate([100,10000,1000000]):
        samples=[v['raw'][j] for v in tests]
        times=sorted(sum(row) for s in samples for row in s['launch_sync_us'][2:])
        print(k,size,'p50 p95 us',statistics.median(times),times[28],
            'io us',statistics.median(s['allocate_copy_us']+s['read_us'] for s in samples),
            'abs error',max(s['max_abs'] for s in samples),'vram',max((v['vram_peak_mib'] or 0 for v in tests)))

