"""Trusted launcher-side pins. Input ID and output digest are separate."""
import base64,csv,hashlib,io,json,platform,subprocess,sys,sysconfig,zipfile
from pathlib import Path
from email.parser import BytesParser

HERE=Path(__file__).resolve().parent
LOCK=HERE/'locks'
CORE={'quadrants':'quadrants','genesis-world':'genesis'}
def sha(path:Path)->str:
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def key(data)->str:return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(path:Path):return json.loads(path.read_bytes())
def save(path:Path,data):
    with path.open('x') as f:json.dump(data,f,indent=1,allow_nan=False)
def check(ok:bool,code:str):
    if not ok:raise ValueError(code)
def tree_digest(folder:Path)->str:
    return key({str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and '.git' not in p.parts})
def members(text:str,package:str)->dict:
    result={}
    for path,h,size in csv.reader(io.StringIO(text)):
        if not path.startswith(package+'/') or not h:continue
        check(h.startswith('sha256=') and '..' not in Path(path).parts,'INVALID_ARTIFACT')
        result[path]=base64.urlsafe_b64decode(h[7:]+'===').hex()
    return result
def pin(root:Path,lab:Path,variant:str,out:Path,dirs:list[str])->None:
    official=variant=='WHEEL_REF'
    inputs={'schema':1,'variant':variant,'arch':platform.machine(),'abi':sysconfig.get_config_var('SOABI'),
         'python':platform.python_version(),'runtime_lock':sha(LOCK/'runtime.lock'),
         'cuda':'12.8.1','features':['cpu','cuda'],'sources':{}}
    if not official:
        inputs.update(platform='Linux x86_64 Ubuntu 22.04',cuda_driver='580.196.07',flags=['Release','-O2','C++17','LLVM','CUDA driver JIT','no Vulkan, AMDGPU, Metal, CUDA_TOOLKIT'],z3=sha(lab/'sdk/usr/lib/x86_64-linux-gnu/libz3.so.4'),build_lock=sha(LOCK/'build.lock'),llvm=sha(LOCK/'llvm.json'),native=sha(LOCK/'native.trees'),
            recipe=sha(HERE/'build.sh'),compiler='clang++ 22.1.8 / libstdc++',stdlib_abi=1,
            tools={p.name:sha(p) for p in [lab/'sdk/usr/lib/llvm-22/bin/clang',lab/'glsl/bin/glslangValidator',
                    root/'.venv/lib/python3.12/site-packages/cmake/data/bin/cmake',root/'.venv/bin/ninja']})
    artifacts={}
    for idx,(name,package) in enumerate(CORE.items()):
        pin=load(LOCK/(name+'.json'))
        version=pin['version']
        source={k:pin[k] for k in ['version','url','commit','upstream_tree','selected_tree','split']}
        inputs['sources'][name]=source
        if official:
            dist=root/'.lab/physical06a/gen/lib/python3.12/site-packages'/(name.replace('-','_')+'-'+version+'.dist-info')
            record=(dist/'RECORD').read_text()
            meta=(dist/'METADATA').read_bytes()
            info=next(u for u in load(root/'.lab/physical06a'/(name+'.json'))['urls'] if
                 'cp312-cp312-manylinux' in u['filename'] and 'x86_64' in u['filename'] or u['filename'].endswith('py3-none-any.whl'))
            check(info['digests']['sha256'] in (root/'experiments/physical06a/gen.lock').read_text(),'WRONG_SOURCE')
            a=dict(file=info['filename'],bytes=info['size'],sha256=info['digests']['sha256'],origin='reviewed installed wheel + PyPI lock')
            source['native_commit']=pin['commit']
        else:
            folder=lab/dirs[idx]
            rev,component,tree,native=(folder/'source').read_text().split()
            check(component==name,'WRONG_SOURCE')
            check(subprocess.check_output(['git','-C',str(HERE),'rev-parse',rev+':third_party/'+name],text=True).strip()==tree,'WRONG_SOURCE')
            patch=subprocess.check_output(['git','-C',str(HERE),'diff','--binary',pin['selected_tree'],tree])
            check(bool(patch)==(variant!='SOURCE_PRISTINE'),'WRONG_SOURCE')
            source.update(local_commit=rev,tree=tree,native_commit=native,patch_sha256=hashlib.sha256(patch).hexdigest())
            wheel,=(folder/'dist').glob('*.whl')
            log=lab/(dirs[idx]+'.log')
            a=dict(file=wheel.name,bytes=wheel.stat().st_size,sha256=sha(wheel),
                origin=str(wheel.relative_to(lab)),log=log.name,log_sha256=sha(log))
            with zipfile.ZipFile(wheel) as z:
                prefix=name.replace('-','_')+'-'+version+'.dist-info/'
                record=z.read(prefix+'RECORD').decode()
                meta=z.read(prefix+'METADATA')
                a['wheel']=z.read(prefix+'WHEEL').decode()
                for path,h in members(record,package).items():
                    check(hashlib.sha256(z.read(path)).hexdigest()==h,'INVALID_ARTIFACT')
        parsed=BytesParser().parsebytes(meta)
        check(parsed['Version']==version,'WRONG_BUILD')
        a.update(metadata=hashlib.sha256(meta).hexdigest(),requires=parsed.get_all('Requires-Dist'),
                 files=members(record,package),record=hashlib.sha256(record.encode()).hexdigest())
        artifacts[name]=a
    data=dict(inputs=inputs,build_id=key(inputs),artifacts=artifacts)
    save(out,data)
    if not official:
        with out.with_suffix('.requirements').open('x') as f:
            for a in artifacts.values():print((lab/a['origin']).as_uri(),'--hash=sha256:'+a['sha256'],file=f)
    print(variant,data['build_id'],sha(out))
if __name__=='__main__':pin(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]),sys.argv[5:])
