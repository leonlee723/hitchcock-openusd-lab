"""Measure Python to Far and an owned output copy separately from the oracle."""
import ctypes as c
import time
import struct
from common import BIN, check


def caller():
    far=c.CDLL(str(BIN.parent/"lib/libkernel05.so")).far05
    far.argtypes=[c.c_double,c.c_double,c.c_int,c.POINTER(c.c_float),c.POINTER(c.c_int),c.c_int,c.c_int]
    far.restype=c.c_int
    buffers=[((c.c_float*(3*(2**l+1)**2))(),(c.c_int*(4*4**l))()) for l in (6,1)]

    def run(a,b):
        start=time.perf_counter_ns()
        for (w,h,_,l),(p,q) in zip((a,b),buffers):
            check(far(w,h,l,p,q,len(p),len(q))==0,"Far bridge")
        middle=time.perf_counter_ns()
        data=[struct.pack("<II",len(p)//3,len(q))+bytes(p)+bytes(q) for p,q in buffers]
        end=time.perf_counter_ns()
        return data,dict(far_us=(middle-start)/1000,copy_us=(end-middle)/1000)
    return run
