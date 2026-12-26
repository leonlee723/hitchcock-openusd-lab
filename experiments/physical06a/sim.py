"""One owner, fixed-step state, no DCC libraries shared."""
import sys,time,os,resource
from contract import *
import numpy as np

def snapshot(obj):
    return obj.numpy().copy().tolist()

class Newton:
    def __init__(self,m,device):
        import newton as nt, warp as wp
        wp.init()
        wp.set_device(device)
        print('versions',nt.__version__,wp.__version__,flush=True)
        builder=nt.ModelBuilder(gravity=wp.vec3(*m['gravity']))
        for o in m['objects']:
            xf=wp.transform(wp.vec3(*o['pos']),wp.quat_identity())
            body=-1
            if o['dynamic']:
                a,b,c=o['inertia']
                body=builder.add_body(xform=xf,mass=o['mass'],com=wp.vec3(*o['com']),
                     inertia=wp.mat33(a,0.,0.,0.,b,0.,0.,0.,c),lock_inertia=True,label=o['path'])
            shape=builder.ShapeConfig(density=0.,mu=o['mu'],restitution=o['bounce'])
            x,y,z=[v/2 for v in o['size']]
            builder.add_shape_box(body=body,hx=x,hy=y,hz=z,cfg=shape,xform=xf if body==-1 else None,label=o['id'])
        self.model=model=builder.finalize(device=device)
        self.state=model.state()
        self.other=model.state()
        self.solver=nt.solvers.SolverXPBD(model,iterations=8)
        self.pipe=nt.CollisionPipeline(model)
        self.contacts=self.pipe.contacts()
        self.control=model.control()
        self.dt=m['dt']
        require(self.state.body_q.device.is_cuda==(device=='cuda'),'wrong device')
        self.info=dict(version=nt.__version__,warp=wp.__version__,solver='XPBD8',device=str(self.state.body_q.device),
           **{k:snapshot(getattr(model,k)) for k in ['body_mass','body_com','body_inertia','shape_scale','shape_material_mu','shape_material_restitution','world_gravity'] if hasattr(model,k)})
        print(self.info,flush=True)
    def advance(self,f):
        self.state.clear_forces()
        if any(f):
            forces=np.zeros((2,6),np.float32)
            forces[:,0]=f
            self.state.body_f.assign(forces)
        self.pipe.collide(self.state,self.contacts)
        self.solver.step(self.state,self.other,self.control,self.contacts,self.dt)
        self.state,self.other=self.other,self.state
    def observe(self):
        q=self.state.body_q.numpy()
        v=self.state.body_qd.numpy()
        return np.concatenate([q,v],axis=1).copy()
    def count(self):
        return int(self.contacts.rigid_contact_count.numpy()[0])
    def reset(self):
        self.state=self.model.state()

def load(root,prefix):
    d=read(root/(prefix+'.json'))
    require(d['schema']=='box-v1' and d['revision']==key(d['closure']),'schema')
    for name,h in d['closure'].items():
        require(ref(root/name,'usd')['sha256']==h and Path(name).name==name,'closure')
    check_ref(root,d['evidence'],prefix+'.review.json','fields-v1')
    valid(d['model'])
    return d

def main(root,backend,device,prefix,hz,out,mode):
    cfg=read(Path(__file__).with_name('limits.json'))
    require(hz in cfg['hz'] and device in ('cpu','cuda'),'budget')
    d=load(root,prefix)
    m=d['model']
    m['dt']=dt=1/hz
    revision=d['revision']
    edits=None
    if mode.startswith(('width','plain')):
        i=mode[5:]
        proj=read(root/'exec.json')[i]
        require(proj['revision']==revision,'stale width')
        box=m['objects'][1]
        branch='exec' if mode.startswith('width') else 'ordinary'
        f=check_ref(root,proj[branch],f'{branch}{i}.bin','xy-4x3-f32le-m/v1')
        points=np.fromfile(f,'<f4').reshape(4,3)
        dims=np.ptp(points,axis=0)[:2].tolist()
        require(dims==proj['dims'] and proj['source']==sha(root/'params.usda'),'input')
        edits=dict(generation=out.name,provider=branch,projection_version=proj['input_version'],
                   edit_revision=key([revision,proj['source'],proj['input_version']]),input=proj[branch])
        box['size'][0],box['size'][2]=dims
        box['inertia']=moment(box['size'],box['mass'])
    valid(m)
    model_id=key([m,backend,device])
    print('preflight',revision,model_id,sha(Path(__file__).with_name('limits.json')),flush=True)
    start=time.monotonic()
    if backend=='nw':engine=Newton(m,device)
    else:
        from genesis_adapter import Genesis
        engine=Genesis(m,device)
    built=time.monotonic()
    print("built",built-start,flush=True)
    init=engine.observe()
    require(init.shape==(2,13) and np.allclose(init[:,:3],[o['pos'] for o in m['objects'][1:]],atol=1e-5),'initial')
    require(np.allclose(engine.info['body_mass'],[2,6],atol=1e-5),'mass')
    frames=[init]
    contacts=[0]
    actions=[]
    observations=[]
    live=mode=='live'
    thrust=mode!="coast"
    for i in range(hz*cfg['duration']):
        f=[]
        for obj in m['objects'][1:]:
            cmd=dict(target=obj['id'],unit='N',frame='world-Z',revision=revision,step=i,expires=i,
                     fx=cfg['force_N'] if thrust and i*dt<cfg['push_seconds'] else 0)
            f.append(action(cmd,revision,i))
            if i in (0,round(.1*hz)):actions.append(cmd)
        engine.advance(f)
        state=engine.observe()
        require(state.shape==(2,13) and np.isfinite(state).all() and np.max(np.abs(state))<100,'state')
        frames.append(state)
        contacts.append(engine.count())
        if live and (i+1)%(hz//24)==0:
            tmp=out/'part'
            tmp.write_text(json.dumps(dict(step=i+1,t=time.monotonic(),xyz=state[:,:3].tolist(),revision=revision)))
            tmp.replace(out/'latest')
            time.sleep(.075)
        if i+1==round(.1*hz):
            require(np.all(state[:,7]>0) if thrust else np.max(abs(state[:,7]))<1e-5,'no feedback')
            thrust=False
            observations.append(dict(step=i+1,vx=state[:,7].tolist(),decision='stop thrust'))
    elapsed=time.monotonic()-built
    engine.reset()
    require(np.allclose(engine.observe(),init,atol=1e-5),'reset')
    file=out/'states.npy'
    with file.open('xb') as dst: np.save(dst,np.array(frames,dtype='<f4'),allow_pickle=False)
    (out/'loaded.maps').write_bytes(Path('/proc/self/maps').read_bytes())
    write(out/'session.json',dict(schema='session-v1',owner=os.getpid(),run_id=out.name,revision=revision,
        model=model_id,projection=m,source=prefix,edits=edits,backend=backend,settings=engine.info,dt=dt,
        frame='Z-up SI',shape=[len(frames),2,13],columns='xyz qxyzw vxyz wxyz',dtype='<f4',
        build_s=built-start,step_observe_s=elapsed,actions=actions,feedback=observations,
        contacts=contacts,output=ref(file,'poses-v1'),reset=True,complete=True,published=False,
        peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))

if __name__=='__main__':
    root,backend,device,prefix,hz,out,mode=sys.argv[1:]
    main(Path(root),backend,device,prefix,int(hz),Path(out),mode)
