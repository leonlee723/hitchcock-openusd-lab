"""Point rotation/translation + distance to input origin, FP32."""
from contract import *
import sys,os,time,ctypes,resource
import numpy as np
from time import perf_counter_ns as now

def validate(p):
    require(p.dtype==np.float32 and p.ndim==2 and p.shape[1]==3 and 0<len(p)<=10**6
            and p.flags.c_contiguous and np.isfinite(p).all() and abs(p).max()<=10,'points')

def oracle(p):
    v=p.astype('d')
    return np.column_stack((v@np.array([[0,1,0],[-1,0,0],[0,0,1]])+[.25,-.125,.5],np.linalg.norm(v,axis=1)))

def setup(kind,device,root):
    global qd,wp
    require(device in ('cpu','cuda'),'device')
    if kind=='quad':
        import quadrants as qd
        arch=qd.cuda if device=='cuda' else qd.cpu
        qd.init(arch=arch,enable_fallback=False,cpu_max_num_threads=4)
        require(qd.lang.impl.current_cfg().arch==arch,'fallback')
        print('quadrants',qd.__version__,arch,flush=True)
        @qd.kernel
        def move(p:qd.types.ndarray(dtype=qd.f32,ndim=2),q:qd.types.ndarray(dtype=qd.f32,ndim=2)):
            for i in range(p.shape[0]):
                q[i,0]=.25-p[i,1]
                q[i,1]=p[i,0]-.125
                q[i,2]=p[i,2]+.5
                q[i,3]=qd.sqrt(p[i,0]**2+p[i,1]**2+p[i,2]**2)
        def copy(a):
            p=qd.ndarray(qd.f32,shape=a.shape)
            p.from_numpy(a)
            return p,qd.ndarray(qd.f32,shape=(len(a),4))
        return copy,move,qd.sync,lambda q:q.to_numpy()
    if kind=='warp':
        import warp as wp
        wp.init()
        wp.set_device(device)
        require(wp.get_device().is_cuda==(device=='cuda'),'fallback')
        @wp.kernel
        def warp_move(p:wp.array2d(dtype=wp.float32),q:wp.array2d(dtype=wp.float32)):
            i=wp.tid()
            q[i,0]=.25-p[i,1]
            q[i,1]=p[i,0]-.125
            q[i,2]=p[i,2]+.5
            q[i,3]=wp.length(wp.vec3(p[i,0],p[i,1],p[i,2]))
        return (lambda a:(wp.array(a,device=device,copy=True),wp.empty((len(a),4),dtype=wp.float32,device=device)),
                lambda p,q:wp.launch(warp_move,dim=p.shape[0],inputs=[p,q],device=device),
                wp.synchronize_device,lambda q:q.numpy().copy())
    require(device=='cpu','cpu only')
    if kind=='cpp':
        call=ctypes.CDLL(str(root/'kernel.so')).transform
        call.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int]
        def fn(p,q): require(call(p.ctypes.data,q.ctypes.data,len(p))==0,'cpp')
    else:
        require(kind=='numpy','executor')
        def fn(p,q):
            q[:,0]=.25-p[:,1]
            q[:,1]=p[:,0]-.125
            q[:,2]=p[:,2]+.5
            q[:,3]=np.linalg.norm(p,axis=1)
    return lambda a:(a.copy(),np.empty((len(a),4),'f')),fn,lambda:None,lambda q:q.copy()

def compute(p,ops,repeats):
    validate(p)
    copy,kernel,sync,get=ops
    a=now()
    u,v=copy(p)
    sync()
    b=now()
    hot=[]
    for _ in range(repeats):
        start=now()
        kernel(u,v)
        submitted=now()
        sync()
        hot.append([(submitted-start)/1e3,(now()-submitted)/1e3])
    mid=now()
    out=get(v)
    sync()
    end=now()
    raw=out.tobytes()
    stop=now()
    y=oracle(p)
    require(out.dtype==np.float32 and out.shape==y.shape and np.isfinite(out).all()
           and np.allclose(out,y,rtol=3e-6,atol=3e-6),'oracle')
    err=abs(out-y)
    return out,dict(n=len(p),allocate_copy_us=(b-a)/1e3,launch_sync_us=hot,read_us=(end-mid)/1e3,
         pack_us=(stop-end)/1e3,all_us=(stop-a)/1e3,max_abs=float(err.max()),rms=float(np.sqrt((err**2).mean())),
         relative=float((err/np.maximum(abs(y),3e-6)).max()),digest=hashlib.sha256(raw).hexdigest())

if __name__=='__main__':
    root,kind,device,mode=sys.argv[1:]
    root=Path(root)
    start=now()
    ops=setup(kind,device,root)
    init=(now()-start)/1e6
    sample=np.array([[0,0,0],[3,-4,0],[-1,0,0]],dtype='f')
    q,cold=compute(sample,ops,1)
    require(np.array_equal(q,[[.25,-.125,.5,0],[4.25,2.875,.5,5],[.25,-1.125,.5,1]]),'hand')
    print('ready',kind,device,cold,flush=True)
    if mode=='bench':
        data=[]
        for n in [100,10000,1000000]:
            p=np.random.default_rng(6081).uniform(-2,2,(n,3)).astype('f')
            _,stats=compute(p,ops,12)
            data.append(stats)
        write(Path('bench.json'),dict(pid=os.getpid(),kind=kind,device=device,cold=cold,init_ms=init,
             raw=data,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        Path('loaded.maps').write_bytes(Path('/proc/self/maps').read_bytes())
    elif mode=='load':
        p=np.random.default_rng(6081).uniform(-2,2,(100000,3)).astype('f')
        u,v=ops[0](p)
        i=0
        while True:
            for _ in range(200):ops[1](u,v)
            ops[2]()
            i+=200
            if i%2000==0:print('completed',i,flush=True)
            time.sleep(.005)
    else:raise ValueError(mode)
