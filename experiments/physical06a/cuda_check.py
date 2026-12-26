"""Validate actual device, library resolution and local toolkit reuse."""
from genesis_adapter import toolkit
from pathlib import Path
import json
toolkit()
import torch
import torch.nn.functional as f
import importlib.metadata as md
import os

print('cuda',torch.__version__,torch.version.cuda,torch.cuda.get_device_name(),torch.cuda.get_device_capability())
assert torch.version.cuda=='12.8'
x=torch.ones(128,128,device="cuda")
assert torch.all(x@x==128)
assert torch.all(f.conv2d(x[None,None],torch.ones(1,1,3,3,device="cuda"))==9)
torch.cuda.synchronize()
paths=sorted({s.split()[-1] for s in Path('/proc/self/maps').read_text().splitlines() if '/' in s and '.so' in s})
print("cuDNN",torch.backends.cudnn.version(),"matmul and conv2d PASS")
for name in ('cudart','nvJitLink','nvrtc','cublasLt','cublas','cufft','curand','cusparse','cusolver'):
    items=[p for p in paths if Path(p).name.startswith('lib'+name+'.so.')]
    print(name,items)
    assert len(items)==1 and items[0].startswith('/usr/local/cuda-12.8/')
print(json.dumps([p for p in paths if any(k in p for k in ['libcuda.so','libcudnn.so','libnccl','libcusparseLt'])]))
