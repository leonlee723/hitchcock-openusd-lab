"""Create an audited split from an official blobless clone. No checkout of excluded paths."""
from pathlib import Path
import os,subprocess,json,sys,hashlib
from fnmatch import fnmatch

PINS={'quadrants':('1.6.0','fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc'),
      'genesis-world':('1.7.0','1b0fa6340ec76f0b711b880cb9fc2cf4925807a6')}
def exclude(path:str,mode:str)->str:
    if mode=='160000':return 'gitlink: separately locked'
    if path.startswith(('genesis/assets/','imgs/','examples/','external/amdgpu')):return 'external content or non-target backend'
    if path.endswith(('.ttf','.png','.ipynb','.pt','.obj','.stl','.xml','.urdf','.jpg')):return 'media or fixture'
    if path=='.gitmodules':return 'stored separately to avoid nested gitlinks'
    if mode not in ('100644','100755'):raise ValueError(path)
    return ''

def main(repo:Path,name:str,out:Path):
    env=dict(os.environ,GIT_INDEX_FILE=str(repo.resolve()/'.git/selected-index'),
             GIT_AUTHOR_DATE='2001-01-01T00:00:00Z',GIT_COMMITTER_DATE='2001-01-01T00:00:00Z')
    for who in ('AUTHOR','COMMITTER'):
        env['GIT_'+who+'_NAME']='Hitchcock source filter'
        env['GIT_'+who+'_EMAIL']='filter@hitchcock.invalid'
    def git(*args,data=None):
        return subprocess.check_output(['git',*args],cwd=repo,input=data,env=env)
    version,commit=PINS[name]
    url=f'https://github.com/Genesis-Embodied-AI/{name}.git'
    assert git('remote','get-url','origin').decode().strip()==url
    assert git('rev-parse','v'+version+'^{commit}').decode().strip()==commit
    raw=git('ls-tree','-rz',commit)
    rows=[];keep=[]
    for line in raw.split(b'\0')[:-1]:
        info,path=line.decode().split('\t',1)
        mode,kind,oid=info.split()
        reason=exclude(path,mode)
        rows.append(dict(path=path,mode=mode,oid=oid,excluded=reason))
        if not reason:keep.append(line+b'\0')
    git('read-tree','--empty')
    git('update-index','-z','--index-info',data=b''.join(keep))
    # checkout-index requests only audited objects, never recursive submodules
    git('-c','fetch.negotiationAlgorithm=noop','fetch','--no-tags','--no-write-fetch-head','--no-recurse-submodules','--filter=blob:none','origin','--stdin',data=''.join(r['oid']+'\n' for r in rows if not r['excluded']).encode())
    git('checkout-index','-a')
    for row in rows:
        if row['excluded']:continue
        p=repo/row['path']
        data=p.read_bytes()
        assert not data.startswith(b'version https://git-lfs') and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==row['oid'],p
    tree=git('write-tree').decode().strip()
    split=git('commit-tree',tree,'-m',f'{name} {commit} filtered core v1').decode().strip()
    git('update-ref','refs/heads/filtered',split)
    meta=dict(url=url,version=version,commit=commit,upstream_tree=git('rev-parse',commit+'^{tree}').decode().strip(),
        selected_tree=tree,split=split,paths=rows)
    (out/(name+'.json')).write_text(json.dumps(meta,indent=1))
    print(name,commit,tree,split,len(keep),len(rows))

if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
