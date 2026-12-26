"""Validate raw runs before computing any ratios. No timing threshold inferred from observations."""
from matrix import *
import numpy as np
from PIL import Image
sys.path.insert(0,str(HERE.parent/'physical06a'))
from validate import inspect_run
from contract import check_ref,action
limits=load(HERE/'limits.json')
def receipt(d,v,device):
    verified=load(d/'verified.json')
    check(load(d/'result.json')['rc']==0 and verified['variant']==v and verified['device']==device
          and verified['manifest']==(LOCK/(v+'.sha256')).read_text().strip(),'UNVERIFIED')
def pair(a,b):
    displacement=float(np.max(abs(a[:,:,:3]-b[:,:,:3])))
    speed=float(np.max(abs(a[:int(.375*(len(a)-1)/2)+1,:,7:10]-b[:int(.375*(len(b)-1)/2)+1,:,7:10])))
    check(displacement<=limits['max_equivalence_m'] and speed<=limits['velocity_error_mps'],'F06')
    return dict(position_m=displacement,early_velocity_mps=speed,all_columns=float(np.max(abs(a-b))))
def physics(job,v):
    data={}
    result={}
    for name,(device,p,hz,m) in SIM.items():
        d=job/name
        receipt(d,v,device)
        s=load(d/'session.json')
        settings=s['settings']
        check(s['backend']=='gen' and s['dt']==1/hz and s['source']==p and s['reset'] and
              settings['device']==device and settings['solver']=='Rigid' and settings['version']=='1.7.0','DEVICE')
        check([action(a,s['revision'],i) for a,i in zip(s['actions'],[0,0,hz//10,hz//10],strict=True)]==
              ([0,0,0,0] if m=='coast' else [12,12,0,0]) and s['feedback'][0]['step']==hz//10,'CONTROL')
        for i,obj in enumerate(s['projection']['objects'][1:]):
            mass=[2,6][i]
            size=np.array([3 if name in ('ge2','ge3') and i==0 else 2,1,1])
            inertia=np.diag(mass/12*((size**2).sum()-size**2))
            box=np.array(obj['pos'])+np.array([-.5,.5])[:,None]*size
            check(abs(settings['body_mass'][i]-mass)<1e-5 and np.allclose(settings['aabb'][i],box,atol=1e-5)
                  and np.allclose(settings['inertia'][i],inertia,atol=1e-5),'BUILD')
        if name=='coast':
            arr=np.load(check_ref(d,s['output'],'states.npy','poses-v1'),allow_pickle=False)
            check(s['model']==load(job/'gs1/session.json')['model'] and np.isfinite(arr).all()
                  and arr.shape==(481,2,13) and abs(arr[:25,:,7]).max()<1e-5
                  and abs(arr[:25,:,2]-data['gs1'][:25,:,2]).max()<1e-5,'COAST')
        else:arr=inspect_run(d)
        data[name]=arr
        result[name]=dict(build_s=s['build_s'],step_s=s['step_observe_s'],vx=arr[hz//10,:,7].tolist(),
            penetration_m=float(.5-arr[:,:,2].min()),contact_s=s['dt']*int(np.flatnonzero(s['contacts'])[0]),
            sha256=s['output']['sha256'],peak_kib=s['peak_kib'],gpu_mib=load(d/'result.json')['gpu_mib'])
    for a,b in [('gs1','gs2'),('gs4','gs5'),('gs1','gs4'),('ga0','ge0'),('ge2','ge3')]:
        result[a+'-'+b]=pair(data[a],data[b])
    return result,data
def sensor(d):
    raw=np.load(d/'sensor.npz',allow_pickle=False)
    z,ids=raw['depth'],raw['ids']
    rgb=np.array(Image.open(d/'sensor.png'))
    mask=ids==1
    y,x=np.where(mask)
    check(z.shape==ids.shape==(90,160) and rgb.shape==(90,160,3) and np.isfinite(z).all()
        and set(np.unique(ids))=={0,1} and abs(z[45,80]-2.5)<.02 and abs(z[45,110]-2.5)<.02 and z[0,0]>2.5
        and mask[45,80] and mask[45,110] and not mask[0,0],'SENSOR')
    half=45/np.tan(np.deg2rad(20))/2.5
    check(np.allclose([min(x),max(x)+1,min(y),max(y)+1],[80-half,80+half,45-half/2,45+half/2],atol=2),'projection')
    yy,xx=np.indices(z.shape)
    interior=(abs(xx+.5-80)<half-1)&(abs(yy+.5-45)<half/2-1)
    exterior=(abs(xx+.5-80)>half+1)|(abs(yy+.5-45)>half/2+1)
    depth_mask=abs(z-2.5)<.02
    check(np.all(mask[interior]&depth_mask[interior]) and not mask[exterior].any() and
          (abs(z[exterior]-20)<.02).all(),'projection interior/background')
    mismatch=int(np.count_nonzero(mask!=depth_mask))
    return dict(edge_mismatch=mismatch,strict_alignment='FAIL' if mismatch else 'PASS',rgb=sha(d/'sensor.png'),depth=float(z[45,80]),off=float(z[45,110]),bg=float(z[0,0]),
                pixels=int(mask.sum()),id_hash=__import__('hashlib').sha256(ids.tobytes()).hexdigest())
def stats(points):
    return dict(zip(('p50','p95'),np.percentile(points,[50,95]).tolist()))
def compute(job,v,d):
    runs=[]
    for i in range(3):
        out=job/f'{d}-{i}'
        receipt(out,v,d)
        r=load(out/'bench.json')
        check(r['device']==d and [a['n'] for a in r['raw']]==[100,10000,1000000],'scope')
        runs.append(r)
    summary={'init_ms':[r['init_ms'] for r in runs],'first_us':[sum(r['cold']['launch_sync_us'][0]) for r in runs]}
    for items in zip(*(r['raw'] for r in runs)):
        times=np.array([r['launch_sync_us'] for r in items])
        check(times.shape==(3,12,2) and np.isfinite(times).all(),'timing')
        summary[str(items[0]['n'])]=dict(max_abs=max(r['max_abs'] for r in items),
            launch_us=stats(times[:,:,0]),sync_us=stats(times[:,:,1]),hot_us=stats(times.sum(axis=2)),
            per_process_us=np.median(times.sum(axis=2),axis=1).tolist(),
            allocate_copy_us=stats([r['allocate_copy_us'] for r in items]),read_us=stats([r['read_us'] for r in items]),
            digests=sorted({a['digest'] for a in items}))
    return summary
def compare(lab):
    result={}
    for v in V:
        job=lab/'jobs'/v
        item,data=physics(job,v)
        receipt(job/'sensor',v,'cpu')
        item['sensor']=sensor(job/'sensor')
        for d in ('cpu','cuda'):
            for mode in ('warm','cold'):receipt(job/(d+'-'+mode),v,d)
            item[d]=compute(job,v,d)
        if v==V[0]:ref=data
        else:
            item['vs_wheel']={n:pair(a,ref[n]) for n,a in data.items()}
            check(item['sensor']==result[V[0]]['sensor'],'sensor difference')
        result[v]=item
    save(lab/'comparison.json',result)
if __name__=='__main__':compare(Path(sys.argv[1]))
