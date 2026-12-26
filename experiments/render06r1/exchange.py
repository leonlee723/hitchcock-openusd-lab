"""Research only. A live process-local view is never a cross-worker artifact."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Exchange:
    revision:str
    frame:int
    producer:str
    gpu:str
    context:str
    pid:int
    shape:tuple[int,int]
    dtype:str
    strides:tuple[int,int]
    lease:str
    ready:bool

def require_live(request:Exchange,expected:Exchange,active:set[str],consumer:str)->None:
    if not request.ready:raise ValueError('PRODUCER_INCOMPLETE')
    if request.lease not in active:raise ValueError('STALE_HANDLE')
    if request.pid!=expected.pid:raise ValueError('PROCESS_MISMATCH')
    if request.gpu!=expected.gpu or request.context!=expected.context:raise ValueError('DEVICE_MISMATCH')
    if request!=expected:raise ValueError('STALE_REVISION')
    if consumer!='torch.dlpack':raise ValueError('REQUIRES_USD_BAKE')
