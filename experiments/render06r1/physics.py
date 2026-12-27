"""Narrow launch adapter for a new copy-mode installation only."""
from pathlib import Path
import sys, os, shutil, subprocess
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'physical06a1'))
import launch
from source_identity import check,sha,load

base=launch.command
def command(root,lab,v,device,task,args):
    cmd,env=base(root,lab,v,device,task,args)
    cmd[2]=str(here/'guard.py')
    home=Path(env['HOME'])/name
    home.mkdir()
    env.update(HOME=str(home),TMPDIR=str(home),XDG_CACHE_HOME=str(home/'xdg'),NUMBA_CACHE_DIR=str(home/'numba'),
               CUDA_CACHE_PATH=str(home/'cuda'),TORCH_HOME=str(home/'torch'),PYTHONPYCACHEPREFIX=str(home/'pycache'),
               __GL_SHADER_DISK_CACHE_PATH=str(home/'gl'))
    if (name,task) in [('noMSAA','camera'),('dynamicSingle','sim')]:env['PYTEST_VERSION']='06R-explicit-single-sample-control'
    return cmd,env
launch.command=command
root=Path.cwd()
lab=Path(sys.argv[1]).resolve()
check(lab.parent==root/'.lab' and lab.name.startswith('phase06r1.') and (lab/'approved').is_file(),'SCOPE')
name,task=sys.argv[2:]
check(name.isalnum() and task in ('camera','bridge','sim'),'TASK')
free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).splitlines()[0])
check(free>=10240,'BUDGET')
v='SOURCE_PRISTINE'
src=root/'.lab/physical061/jobs'/v
job=lab/'jobs'/name
job.mkdir(parents=True)
for pat in ('A*.usda','A*.json','params.usda','exec.json','exec*.bin','ordinary*.bin'):
    for p in src.glob(pat):
        check(p.is_file() and p.resolve()==p,'PATH')
        shutil.copyfile(p,job/p.name)
        check(sha(job/p.name)==sha(p),'COPY')
args={'camera':[],'bridge':['warm'],'sim':['A','240','run']}[task]
launch.run(root,lab,v,'cpu' if task=='camera' else 'cuda',job,name,task,*args)
out=job/name
info=load(out/'result.json')
if task=='camera':
    caches=list(Path(info['env']['NUMBA_CACHE_DIR']).rglob('jit_render*.nbc'))
    check(caches and all(p.resolve().is_relative_to(lab) for p in caches),'CACHE')
    print(len(caches),sha(out/'sensor.png'))
elif task=='bridge':
    for p in job.glob('q-*.bin'):check(sha(p)==sha(src/p.name),'TYPED')
    check(len(list(job.glob('q-*.bin')))==10,'COUNT')
else:print(sha(out/'states.npy'),sha(src/'gs4/states.npy'))
print(name,info['rc'],info['gpu_mib'],info['elapsed'])
