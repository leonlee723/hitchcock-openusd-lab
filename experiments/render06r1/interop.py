"""One-shot in-process producer/consumer, no pointer exchange across processes."""
import torch, quadrants as qd, json, time, hashlib
from pathlib import Path
qd.init(arch=qd.cuda,enable_fallback=False,cpu_max_num_threads=4)
assert qd.lang.impl.current_cfg().arch==qd.cuda
torch.cuda.set_device(0)
a=qd.ndarray(qd.f32,shape=(4096,3))
@qd.kernel
def fill(buf:qd.types.ndarray(dtype=qd.f32,ndim=2)):
    for i,j in buf:
        buf[i,j]=3*i+j
fill(a)
qd.sync()
t=time.perf_counter()
b=torch.utils.dlpack.from_dlpack(a.to_dlpack())
torch.cuda.synchronize()
dt=time.perf_counter()-t
assert b.is_cuda and b.device.index==0 and tuple(b.shape)==(4096,3) and b.is_contiguous()
assert torch.equal(b.flatten(),torch.arange(12288,device='cuda',dtype=torch.float32))
c=torch.utils.dlpack.from_dlpack(a.to_dlpack())
assert b.data_ptr()==c.data_ptr()
b[2,1]=99
torch.cuda.synchronize()
t=time.perf_counter()
v=a.to_numpy()
snapshot=time.perf_counter()-t
assert v[2,1]==99
result=dict(device=str(b.device),name=torch.cuda.get_device_name(),dtype=str(b.dtype),shape=list(b.shape),stride=list(b.stride()),bytes=v.nbytes,alias=True,changed=float(v[2,1]),export_s=dt,snapshot_s=snapshot,sha=hashlib.sha256(v.tobytes()).hexdigest(),cycles_consumer='NOT_RUN')
Path('interop.json').write_text(json.dumps(result,indent=2))
Path('maps').write_text(Path('/proc/self/maps').read_text())
del b,c
torch.cuda.synchronize()
qd.sync()
del a
qd.reset()
