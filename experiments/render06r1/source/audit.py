"""Check the actual Git LFS pointer objects against all consumed local libraries."""
import sys,json,subprocess,hashlib,re
from pathlib import Path
x=Path(__file__).resolve().parents[1]
repo=x.parents[1]
d=repo/'reports/phase-0-6r-1'
libs=Path(sys.argv[1])
def git(path,*args):return subprocess.check_output(['git','-C',path,*args],text=True).strip()
pin,tree=git(libs,'rev-parse','HEAD','HEAD^{tree}').splitlines()
assert pin=='bd0e2baa6748315282b8b95749d421c4b2ed8b4c' and tree=='aa4c626c176beaf9a4cdba6ed4d308bf30b5e155'
rows={}
for line in (x.parent/'render06r/locks/libs.sha256').read_text().splitlines():
    sha,name=line.split()
    pointer=git(libs,'show','HEAD:'+name)
    p=libs/name
    assert 'oid sha256:'+sha in pointer and int(pointer.split()[-1])==p.stat().st_size and hashlib.sha256(p.read_bytes()).hexdigest()==sha
    rows[name]=dict(sha256=sha,bytes=p.stat().st_size,pointer=pointer,linkage='archive input' if p.suffix=='.a' else 'shared input; see actual process maps',license='redistribution not cleared; see header and package notice audit')
src=repo/'third_party/cycles'
manifest=json.loads((d/'filter-manifest.json').read_text())
assert git(repo,'rev-parse','HEAD:third_party/cycles')==manifest['filtered']
assert git(repo,'ls-tree','-r','HEAD:third_party/cycles')==git(repo,'ls-tree','-r',manifest['ref'])
licenses={}
for path in manifest['files']:
    if path.startswith('third_party/') or '/license/' in path or path in ['LICENSE','AUTHORS']:
        data=(src/path).read_text(errors='replace')
        licenses[path]=re.findall('SPDX-License-Identifier: ([^*\n]+)',data) or ['retain entire file and embedded notices']
def save(name,v):(d/name).write_text(json.dumps(v,indent=2)+'\n')
save('dependency-license-inventory.json',dict(upstream='https://projects.blender.org/blender/lib-linux_x64.git',pin=pin,tree=tree,artifacts=rows,sourceNotices=licenses,redistribution='BLOCKED pending individual notice and runtime review',use='isolated Linux x86_64 research only',optix=dict(url='https://github.com/NVIDIA/optix-dev',tag='v9.0.0',commit='fff65c2a7c592f1ea5f1661ad7d2381cf965f9bd',license=['LICENSE.txt','license_info.txt','per-header'],scope='user accepted local use; no packaging')))
save('source-lock.json',dict({k:v for k,v in manifest.items() if k not in ('files','excluded')},count=len(manifest['files']),bytes=sum(v[-1] for v in manifest['files'].values()),source='https://projects.blender.org/blender/cycles.git',mirror='https://github.com/blender/cycles.git',verification='offline at historical pin, previous source.log recorded matching remote HEADs',pristine=git(repo,'rev-parse','HEAD:third_party/cycles'),custom=None,sourceCommit=git(repo,'log','-1','--format=%H','--','third_party/cycles')))
save('patch-ledger.json',dict(upstreamPatches=[],adapter='experiments/render06r1/adapter.py',build='experiments/render06r1/compat.cmake',simulation='update-rollback/drill.log'))
headers={
 'fmt':('12.1.0','fmt/format.h','permissive with embedded-code exception'),
 'imath':('3.2.2','Imath/ImathBox.h','BSD-3-Clause'),
 'openexr':('3.4.10','OpenEXR/ImfFramesPerSecond.h','BSD-3-Clause'),
 'openimageio':('3.1.16','OpenImageIO/version.h','Apache-2.0'),
 'opencolorio':('2.5.0','OpenColorIO/OpenColorIO.h','BSD-3-Clause'),
 'openjph':('0.25.2','openjph/ojph_message.h','BSD-2-Clause'),
 'pugixml':('1.10','pugixml.hpp','MIT'),
 'zstd':('1.5.7','zstd.h','dual BSD/GPL, confirm exact distribution terms'),
}
inventory=json.loads((d/'dependency-license-inventory.json').read_text())
for path,entry in inventory['artifacts'].items():
    name=path.split('/')[0]
    version,header,license_name=headers[name]
    rel=name+'/include/'+header
    entry.update(version=version,notice=rel,noticeSHA=hashlib.sha256((libs/rel).read_bytes()).hexdigest(),headerLicense=license_name)
inventory['platform']='Linux x86_64, upstream precompiled. Vendor compiler options unknown. Consumer native ISA, GCC 12.3 / Clang 14, ABI 1.'
inventory['restore']='experiments/render06r/deps.sh in a fresh, separately authorized root; offline preferred'
save('dependency-license-inventory.json',inventory)
