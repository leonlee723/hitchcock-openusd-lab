"""Thresholds are in limits.json, hashed before model build."""
import numpy as np
from contract import *
import sys

def inspect_run(folder):
    r=read(folder/'session.json')
    cfg=read(Path(__file__).with_name('limits.json'))
    require(r['complete'] and r['run_id']==folder.name and not r['published'],'incomplete')
    m=valid(r['projection'])
    require(r['model']==key([m,r['backend'],r['settings']['device'].split(':')[0]]),'identity')
    source=read(folder.parent/(r['source']+'.json'))
    require(source['revision']==r['revision']==key(source['closure']) and all(sha(folder.parent/p)==h
            for p,h in source['closure'].items()),"stale")
    arr=np.load(check_ref(folder,r['output'],'states.npy','poses-v1'),allow_pickle=False)
    dt=r['dt']
    require(dt==m['dt'] and arr.dtype=='<f4' and list(arr.shape)==r['shape']==[int(2/dt)+1,2,13]
        and np.isfinite(arr).all() and np.max(abs(np.linalg.norm(arr[:,:,3:7],axis=2)-1))<.001,'states')
    t=np.arange(len(arr))*dt
    k=t<=cfg['fall_until_s']
    g=9.81
    e=abs(arr[k,:,2]-(1.8-.5*g*t[k,None]**2))
    v=abs(arr[k,:,9]+g*t[k,None])
    q=int(round(cfg['push_seconds']/dt))
    response=arr[q,:,7]
    err=np.max(abs(response-cfg['push_seconds']*cfg['force_N']/np.array([2.,6.])))
    last=t>=2-cfg['settled_window_s']
    z=arr[:,:,2]
    rest=np.max(abs(z[last]-.5))
    speed=np.max(np.linalg.norm(arr[last,:,7:10],axis=2))
    hit=np.flatnonzero(np.array(r['contacts'])>0)
    contact=float(t[hit[0]]) if len(hit) else None
    pen=max(0.,float(.5-z.min()))
    slide=arr[-1,:,0]-arr[round(.48/dt),:,0]
    metrics=dict(fall_max=float(e.max()),velocity_max=float(v.max()),vx=response.tolist(),
        response_error=float(err),contact_s=contact,penetration=pen,last_height_error=float(rest),
        last_speed=float(speed),slide=slide.tolist(),max_contacts=max(r['contacts']))
    passed=dict(F01=e.max()<=cfg['fall_multiplier']*g*dt*cfg['fall_until_s']+1e-5 and v.max()<cfg['velocity_error_mps'],
        F02=contact is not None and cfg['contact_window_s'][0]<=contact<=cfg['contact_window_s'][1] and
          pen<=cfg['max_penetration_m'] and speed<cfg['settled_speed_mps'] and rest<cfg['settled_height_error_m'],
        F03=speed<cfg['settled_speed_mps'] and np.all(slide>0) and slide[0]>slide[1],
        F04=err<=cfg['response_error_mps'])
    print(folder.name,json.dumps(metrics),{k:bool(v) for k,v in passed.items()})
    require(all(passed.values()),'physics gate')
    return arr

if __name__=='__main__':
    data=[inspect_run(Path(arg)) for arg in sys.argv[1:]]
    if len(data)==2:
        e=np.max(abs(data[0][:,:,:3]-data[1][:,:,:3]))
        print('F06 max displacement difference',float(e))
        require(e<=read(Path(__file__).with_name('limits.json'))['max_equivalence_m'],'F06')

