from worker import *
w=Path(sys.argv[1])
q=packet(w,w/'fixtures2/adapt.usda',0,'OPTIX')
try:execute(w,'unavailableOptix',q,q.copy())
except ValueError as e:check(str(e)=='MISSING_KERNEL','UNEXPECTED')
else:raise AssertionError('wrong build accepted')
assert not (w/'runs/unavailableOptix/complete.json').exists()
print('OptiX request rejected on CPU/CUDA-only build')
