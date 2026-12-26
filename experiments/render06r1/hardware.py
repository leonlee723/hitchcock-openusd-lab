"""Independent device and loader receipt. Run from the baseline repository."""
import json, subprocess, hashlib, sys, platform, os
from pathlib import Path
from worker import environment, digest, save, SDK, check
from lease import gpu
w=Path(sys.argv[1])
x=Path(__file__).resolve().parent
def run(*args,**kw):return subprocess.check_output(args,text=True,**kw).strip()
def elf(p):
    return dict(sha256=digest(p),id=run('readelf','-n',p).split('Build ID: ')[-1].split()[0],
        dynamic=[s for s in run('readelf','-d',p).splitlines() if any(k in s for k in ['RPATH','RUNPATH','NEEDED'])],
        ldd=run('ldd',p,env=environment(w,w/'tmp','CPU')).splitlines())
src=x.parents[1]/'third_party/cycles'
cache=(w/'build/CMakeCache.txt').read_text()
cfg=[l for l in cache.splitlines() if l.startswith(('WITH_CYCLES_','OPTIX_','PXR_','CMAKE_CXX','CYCLES_CUDA','CMAKE_HOME_DIRECTORY'))]
commands=json.loads((w/'build/compile_commands.json').read_bytes())
hydra=[c for c in commands if '/src/hydra/' in c['file']]
assert hydra and all(Path(c['file']).is_relative_to(src) for c in hydra)
lib=w/'install/hydra/hdCycles.so'
tree=run('git','-C',src,'rev-parse','HEAD:third_party/cycles')
assert tree==(x/'locks/tree').read_text().strip()
assert not run('git','-C',src,'status','--porcelain','-uall','--','.')
identity=dict(arch=platform.machine(),platform=platform.platform(),source=str(src),tree=tree,config=cfg,
    gpu=gpu(),driver=run('nvidia-smi','--query-gpu=name,driver_version,compute_cap','--format=csv'),
    nvcc=run('/usr/local/cuda-12.8/bin/nvcc','--version'),gxx=run('g++','--version').splitlines()[0],
    host=elf(w/'host'),plugin=elf(lib),sample=hydra[0],translation_units=len(hydra),
    artifacts={str(p):digest(p) for p in [SDK/'usd-sdk-manifest.json',w/'build/CMakeCache.txt',w/'build/compile_commands.json',w/'hostRefine',*lib.parent.rglob('plugInfo.json'),*(w/'install').rglob('*.zst')]})
save(w/'identity.json',identity)
