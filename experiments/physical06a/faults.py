"""Kill only a private worker after the first preview event; no system-wide signal."""
from contract import *
import subprocess,sys,time
root=Path(sys.argv[1])
out=root/'lost'
out.mkdir()
cmd=['bash',str(Path(__file__).with_name('run.sh')),'nw','sim.py',str(root),'nw','cpu','A','240',str(out),'live']
print(cmd,flush=True)
with (out/'log').open('xb') as log:
    proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT)
    try:
        end=time.monotonic()+100
        while not (out/'latest').exists():
            require(time.monotonic()<end and proc.poll() is None,'watchdog')
            time.sleep(.01)
    finally:
        if proc.poll() is None:proc.kill()
        result=proc.wait()
print(result,read(out/'latest'))
require(result==-9 and not (out/'session.json').exists(),'unexpected output')
try:read(out/'session.json')
except FileNotFoundError:print('EOF: invalid run; no publish')
else:raise AssertionError('unsafe')

