"""Read-only 0.5 binaries. No memoization in this coordinator."""
import os,sys,subprocess,time
from contract import *
import numpy as np
from sim import load

root=Path(sys.argv[1])
repo=Path(__file__).resolve().parents[2]
sdk=repo/'.lab/compute05'
exe=sdk/'install/bin'
e=read(repo/'reports/phase-0-5/id3.log')
for p,h in e['parts'].items():require(sha(repo/p)==h,p)
source=load(root,'A')
box=source['model']['objects'][1]
path=root/'params.usda'
template=(repo/'reports/phase-0-5/r1.usda').read_text()
with path.open('x') as out:
    out.write(template.replace('width = 2.0','width = '+str(float(box['size'][0]))).replace(
        'height = 1.0','height = '+str(float(box['size'][2])),1))
path.chmod(0o444)
runs={}
for name,kind,mode in [('ordinary','plain','steps'),('exec','graph','steps'),('time','graph','time'),('reopen','graph','cold')]:
    folder=root/name
    folder.mkdir()
    cmd=[exe/kind,mode,path,sdk/'install/lib/schema']
    start=time.monotonic()
    proc=subprocess.run(cmd,cwd=folder,env=dict(HOME=str(folder),PATH='/usr/bin:/bin',PXR_WORK_THREAD_LIMIT='4',
        LD_LIBRARY_PATH=f"{sdk}/sdk/lib:{sdk}/install/lib:{repo}/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib"),
        timeout=60,capture_output=True)
    (folder/'stdout').write_bytes(proc.stdout)
    (folder/'stderr').write_bytes(proc.stderr)
    print(name,list(map(str,cmd)),proc.returncode,time.monotonic()-start,flush=True)
    require(proc.returncode==0 and b'Error:' not in proc.stderr,'exec')
    runs[name]=list(map(json.loads,proc.stdout.splitlines()))
results={}
for i,(kind,index,active) in enumerate([('exec',0,list(range(9))),('exec',1,[]),('exec',2,[0,1,2,3]),
        ('exec',4,[8]),('time',1,[0,1,2,3]),('reopen',0,list(range(9)))]):
    row=runs[kind][index]
    delta=[a-b for a,b in zip(row['after'],row['before'])]
    require([k for k,v in enumerate(delta[:9]) if v]==active and not delta[9],'callback')
    dims=[row['A']['local'][1][k]-row['A']['local'][0][k] for k in (0,1)]
    require(dims==[[2,1],[2,1],[3,1],[3,1],[2.5,1],[2,1]][i],'bounds')
    if kind=='exec':
        ordinary=runs['ordinary'][index]['A']
        require(ordinary==row['A'],'plain')
        filename=f'S{index}-A.bin'
        require(sha(root/kind/filename)==sha(root/'ordinary'/filename),'Far')
    else:
        x,y=dims
        ordinary=dict(points=[[j*x/2,k*y/2,0] for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))])
    item=dict(revision=source['revision'],input_version=f'{kind}-{index}',source=sha(path),
              dims=dims,delta=delta,keys=row['notices'],stage=row['pid'],request=row['request'],
              semantic=key([dims,'local XY','m','<f4']),runtime=e['runtime'],plugin=e['backend'])
    for k,v in [('ordinary',ordinary),('exec',row['A'])]:
        f=root/f'{k}{i}.bin'
        with f.open('xb') as dst:dst.write(np.array(v['points'],dtype='<f4').tobytes())
        item[k]=ref(f,'xy-4x3-f32le-m/v1')
    require(item['ordinary']['sha256']==item['exec']['sha256'],'controls')
    results[str(i)]=item
write(root/'exec.json',results)
