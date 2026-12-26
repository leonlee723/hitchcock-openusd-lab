"""Fetch only selected headers, SPIRV compiler sources and notices by locked gitlinks."""
import sys,subprocess as sp,json,configparser,concurrent.futures,hashlib
from pathlib import Path
from fnmatch import fnmatch
root=Path(sys.argv[1]).resolve()
lock=Path(__file__).parent/'locks'
def resolve():
 cfg=configparser.ConfigParser()
 cfg.read(lock/'quadrants.modules')
 urls={cfg[k]['path']:cfg[k]['url'] for k in cfg if 'path' in cfg[k]}
 return {r['path'][9:]:(urls[r['path']],r['oid']) for r in json.loads((lock/'quadrants.json').read_text())['paths'] if r['mode']=='160000'}
patterns={'eigen':['Eigen/','unsupported/Eigen/'],'SPIRV-Tools':['CMakeLists.txt','cmake/','source/','utils/','tools/','external/','include/','CHANGES','DEPS','build_overrides/','BUILD.gn','test/CMakeLists.txt','examples/'],'SPIRV-Headers':['include/','CMakeLists.txt','cmake/'],'volk':['volk.h','volk.c'],'PicoSHA2':['picosha2.h']}
for n in ('dlpack','FP16','spdlog','Vulkan-Headers','VulkanMemoryAllocator'):patterns[n]=['include/']
def fetch(item):
 name,(url,sha)=item
 if name not in patterns:return
 repo=root/name;repo.mkdir(parents=True,exist_ok=True)
 def git(*args,data=None):
  return sp.check_output(['git','-c','fetch.negotiationAlgorithm=noop',*args],cwd=repo,input=data)
 if not (repo/'.git').exists():
  git('init','-q');git('remote','add','origin',url)
  git('config','remote.origin.promisor','true')
 git('fetch','--depth=1','--no-tags','--filter=blob:none','origin',sha)
 rows=[];pick=[]
 for line in git('ls-tree','-rz',sha).split(b'\0')[:-1]:
  info,path=line.decode().split('\t')
  mode,kind,h=info.split()
  take=(kind=='blob' and mode in ['100644','100755'] and
        (path.startswith(tuple(patterns[name])) or Path(path).name.upper().startswith(('LICENSE','NOTICE','COPYING','COPYRIGHT'))) and
        not path.endswith(('.png','.jpg','.pdf','.spv','.ttf','.bin','.zip','.gz','.so','.dll','.exe','.obj')))
  rows.append([path,mode,h,take])
  if take:pick.append(line+b'\0')
 (root/(name+'.json')).write_text(json.dumps(rows))
 ids=[h for path,m,h,yes in rows if yes]
 assert ids
 for i in range(0,len(ids),250):
  git('fetch','--no-tags','--no-write-fetch-head','--recurse-submodules=no','--filter=blob:none','origin','--stdin',data=('\n'.join(ids[i:i+250])+'\n').encode())
 git('read-tree','--empty')
 git('update-index','-z','--index-info',data=b''.join(pick))
 git('checkout-index','-fa')
 for path,m,h,yes in rows:
  if yes:assert git('hash-object',path).decode().strip()==h
 print(name,sha,len(ids),git('write-tree').decode().strip(),flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(fetch,resolve().items()))
