"""Collect license and ABI evidence, without importing either physical backend."""
import sys,subprocess,os
from pathlib import Path
from source_identity import HERE,LOCK,sha,save,load,check
from email.parser import BytesParser
from launch import runtime
from verify_source import PINS,IMPORT,PATCH
def notices(folder):
    return {str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and
        '.git' not in p.parts and p.name.upper().startswith(('COPYING','NOTICE','COPYRIGHT','LICENSE'))}
def metadata(site):
    entries={}
    for info in sorted(site.glob('*.dist-info')):
        msg=BytesParser().parsebytes((info/'METADATA').read_bytes())
        lic=msg.get('License-Expression') or msg.get('License') or ';'.join(c for c in msg.get_all('Classifier',[]) if c.startswith('License'))
        entries[msg['Name']]={'version':msg['Version'],'license_hint':(lic or 'unknown')[:120],
                'notices':notices(info),'record':sha(info/'RECORD'),'metadata':sha(info/'METADATA')}
    return entries
def sources(root,lab):
    result={}
    for n in PINS:
        doc=load(LOCK/(n+'.json'))
        rows=doc.pop('paths')
        result[n]=dict(doc,tag='v'+doc['version'],import_commit=IMPORT[n],patch=PATCH[n],license='Apache-2.0',
            selected=sum(not r['excluded'] for r in rows),total=len(rows),lock=sha(LOCK/(n+'.json')),
            notices=notices(HERE.parents[1]/'third_party'/n),gitlinks=[r for r in rows if r['mode']=='160000'],
            lfs_pointers_selected=0)
    result['native']={}
    for line in (LOCK/'native.trees').read_text().splitlines():
        n,commit,tree=line.split()
        repo=lab/'deps'/n
        result['native'][n]=dict(commit=commit,tree=tree,url=subprocess.check_output(['git','-C',repo,'remote','get-url','origin'],text=True).strip(),
            notices=notices(repo))
    site='lib/python3.12/site-packages'
    result['builder']=metadata(lab/'builder'/site)
    result['reference']=metadata(runtime(root,lab,'WHEEL_REF')/site)
    result['toolchain']=dict(llvm_lock=sha(LOCK/'llvm.json'),glslang=notices(lab/'glsl'),z3=sha(lab/'z3.deb'),
        deb_copyright={p.parent.name:sha(p) for p in (lab/'sdk/usr/share/doc').glob('*/copyright')})
    result['distribution']='NOT_RUN; license metadata is descriptive, not redistribution approval'
    save(lab/'source-inventory.json',result)
def abi(root,lab,v):
    site=runtime(root,lab,v)/'lib/python3.12/site-packages'
    so,=(site/'quadrants').rglob('quadrants_python*.so')
    maps=load(lab/'jobs'/v/'gs4/verified.json')
    check(so==Path(maps['native']) and sha(so)==maps['sha256'],'WRONG_BUILD')
    data={'site':str(site),'metadata':metadata(site),'native':{},'so':str(so)}
    for p in map(Path,maps['maps']):
        if p!=so and not p.name.startswith(('libz3.','libstdc++.','libcuda.','libcudart.','libnvrtc.','libnvJitLink.','libcublasLt.','libcublas.','libcufft.','libcurand.','libcusparse.','libcusolver.','libcudnn.','libtorch_cuda.')):continue
        lines=subprocess.check_output(['readelf','-dn',p],env={'PATH':'/usr/bin:/bin','LC_ALL':'C'},text=True)
        data['native'][str(p)]=dict(sha256=sha(p),elf=[l.strip() for l in lines.splitlines()
            if any(s in l for s in ('SONAME','Build ID','RUNPATH','RPATH','NEEDED'))])
    env=load(lab/'jobs'/v/'gs4/result.json')['env']
    data['ldd']=subprocess.check_output(['ldd',so],env=env,text=True).splitlines()
    check(not any('not found' in s for s in data['ldd']),'ABI_MISMATCH')
    save(lab/(v+'.abi.json'),data)
if __name__=='__main__':
    root,lab=map(Path,sys.argv[1:3])
    if len(sys.argv)==3:sources(root,lab)
    else:abi(root,lab,sys.argv[3])
