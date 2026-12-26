"""Aggregate immutable evidence from one specific supervised run, not a pass generator."""
from pathlib import Path
from worker import read,save,digest,check
import json,sys,shutil,re,subprocess
w=Path(sys.argv[1])
repo=Path(__file__).resolve().parents[2]
d=repo/'reports/phase-0-6r-1'
n=w/'second'
r=d/'renders'
r.mkdir(exist_ok=True)
def copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
def emit(name,data):save(d/(name+'.json'),data)
def sumfile(path):
    return dict(path=str(path.relative_to(Path.cwd())),sha256=digest(path),bytes=path.stat().st_size)
for png in (w/'results').glob('*.png'):copy(png,r/png.name)
for data in (w/'results').glob('*.json'):copy(data,d/data.name)
for name in ['analysis.json','metrics.json','motion.png','features.png','extra.png','storm.png']:
    if (n/name).exists():copy(n/name,(r if name.endswith('.png') else d)/name)
for png in n.glob('storm-*.png'):copy(png,r/png.name)
for name in ['lit-candidate-red','lit-candidate-blue','lit-candidate-flat','lit-preview-blue','lit-preview-red']:
    copy(w/'mx2'/name/'preview.png',r/('mx-'+name+'.png'))
copy(w/'mx2/results.json',d/'mx.json')
copy(n/'preflight.json',d/'preflight.json')
copy(n/'scenes0/Newton/close.json',d/'deformation.json')
copy(n/'fixtures2/mapping.json',d/'mapping.json')
for src in ['pytest.log','exec.log','old.log','serial.log','recovery','first/negative.log','second/contract.log','second/gui.log','second/resources.log','second/launch.log','second/remaining.log','single.log','repeat/launch.log','mx2/translation.log']:
    copy(w/src,d/'regression'/src.replace('/','-'))
for name in ['verified','scan','scan2','protection.log','deps.log','recovered.log','build.log','regression.log','exit.log','history-after','render-after','remote-after']:
    if (w/'audit'/name).is_file():copy(w/'audit'/name,d/'protection'/name)
identity={}
for label in ('first','second','repeat'):
    job=w/label
    data=read(job/'identity.json')
    data['kernel']=read(job/'kernels.json')
    data['loaded']={}
    for dev in ('CPU','CUDA','OPTIX'):
        sample=job/'runs'/(dev+'_adapt_0')
        if not (sample/'complete.json').is_file(): continue
        paths={l.split()[-1] for l in (sample/'maps').read_text().splitlines() if '/' in l}
        libs=sorted(p for p in paths if re.search('/(hdCycles|lib(usd_|osd|tbb|OpenImage|OpenColor|cuda[.]|nvoptix))',p))
        assert all('/.lab/h/sdk/lib/' in p for p in libs if re.search('/lib(usd_|osd|tbb)',p))
        assert all(str(job/'libs') in p for p in libs if re.search('/libOpen(Image|Color)',p))
        data['loaded'][dev]=dict(libraries=libs,receipt=sumfile(sample/'complete.json'),
            settings=[l for l in (sample/'stdout').read_text().splitlines() if l.startswith(('cycles:integrator','device ','samples ','renderer ')) or 'OptiX: Loading module' in l or 'Using precompiled kernel' in l])
    identity[label]=data
mx=w/'mx2'
binary=mx/'install/hydra/hdCycles.so'
identity['mx2']=dict(plugin=sumfile(binary),host=sumfile(mx/'host'),sdk='compute04/feature/sdk',buildID=subprocess.check_output(['readelf','-n',binary],text=True).split('Build ID: ')[-1].split()[0],log=sumfile(mx/'now.log'),maps=sumfile(mx/'lit-candidate-red/maps'))
emit('build-identity',identity)
leases=[json.loads(l) for l in (w/'lease.jsonl').read_text().splitlines()]
emit('gpu-lease-trace',leases)
emit('gpu-resource-inventory',dict(device=identity['second']['gpu'],driver=identity['second']['driver'],budgetMiB=8192,headroomMiB=2048,mode='serial on one UUID, soft polling, same-process Genesis+Quadrants billed once',unexpectedExit=(w/'recovery').read_text()))
gen={}
for k in ("q1","q2","dynamic3","dynamicSingle","camera1","noMSAA"):
    item=read(w/'jobs'/k/k/'result.json')
    gen[k]={f:item[f] for f in ('rc','elapsed','gpu_mib')}
render={p.parent.name:dict(wall=row['wall'],MiB=max((v[2] for v in row['samples']),default=None),rc=row['rc']) for p in sorted((n/'runs').glob('*/process.json')) if (row:=read(p))}
emit('gpu-resource-metrics',dict(simulation=gen,renders=render,monitor='sampled per process group, not an allocation limit',missing=['dynamic2 supervisor tail','overlapping heavy loads','OS hard partition']))
emit('gpu-data-interop',dict(USD=dict(status='CYCLES_RENDER_CONSUMED',payload='4x4 xyzr, f32le, 16-byte row stride, right-handed Y up, metres',rebake=read(w/'rebake/trace.json'),jobs=['q-exec0','q-exec2','q-ordinary0','q-ordinary2'],bridge=read(w/'jobs/q1/bridge-cuda-warm.json'),flow=['Quadrants CUDA','synchronize','CPU binary','USD','Hydra VtVec3fArray','Cycles packed_float3','device allocation','BVH'],uploadSeconds=None),DLPack=dict(status='PROBE_VERIFIED',probe=read(w/'interop2/interop.json'),consumer='PyTorch only',ownership='producer held until aliases released after explicit synchronization'),CUDA_IPC='NOT_RUN',cyclesExternal='UNSUPPORTED by examined Hydra mesh entry',fallback='explicit USD + receipt',reference='docs/architecture/RENDER_SIMULATION_INTEROP_0_6R_1.md'))
copy(n/'calibration/color.json',d/'color-calibration.json')
copy(n/'calibration/bake/bake.json',d/'color-bake.json')
copy(n/'calibration/bake/preview.png',r/'linear-bake.png')
for name in ('sensor-default.json','sensor-single.json','rebuild-check.json'):
    copy(w/name,d/name)
copy(w/'rebake/trace.json',d/'rebake.json')
copy(w/'interop2/interop.json',d/'interop.json')
copy(w/'sensor-pair.json',d/'sensor-pair.json')
