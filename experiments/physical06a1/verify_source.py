"""Check the selected path list, squash metadata, executable modes and patch history."""
import sys,subprocess
from pathlib import Path
from source_identity import LOCK,load,check,sha
from select_source import PINS,exclude
IMPORT={'quadrants':'8d57bc550c50aabf230d97b514381b9428e3170f','genesis-world':'1816ff6e11d1ae09da854d452439160d150baab6'}
PATCH={'quadrants':'50d198e44b0ffe4c5ffe7950da0a05e77b7a60e4','genesis-world':'c2fb93fca5234540373baba56e34421079a42c79'}
def git(repo,*args):
    return subprocess.check_output(['git','-C',repo,*args],text=True).strip()
def verify(repo,name,version='custom'):
    prefix='third_party/'+name
    lock=load(LOCK/(name+'.json'))
    check(PINS[name]==(lock['version'],lock['commit']),'WRONG_SOURCE')
    base=IMPORT[name]
    tree=lock['selected_tree']
    check(git(repo,'rev-parse',base+':'+prefix)==tree,'WRONG_SOURCE')
    msg=git(repo,'log','-1','--format=%B',base+'^2')
    check('git-subtree-dir: '+prefix in msg and 'git-subtree-split: '+lock['split'] in msg,'WRONG_SOURCE')
    selected={}
    for row in lock['paths']:
        p=row['path']
        check(row['excluded']==exclude(p,row['mode']),'WRONG_SOURCE')
        if not row['excluded']:selected[p]=(row['mode'],row['oid'])
    actual={}
    for line in git(repo,'-c','core.quotepath=false','ls-tree','-r',tree).splitlines():
        info,p=line.split('\t',1)
        mode,kind,oid=info.split()
        check(kind=='blob','WRONG_SOURCE')
        actual[p]=(mode,oid)
    check(selected==actual and 'LICENSE' in actual,'WRONG_SOURCE')
    rev=base if version=='pristine' else PATCH[name]
    want=git(repo,'rev-parse',rev+':'+prefix)
    check(git(repo,'rev-parse','HEAD:'+prefix)==want and
          not git(repo,'status','--porcelain','--untracked-files=all','--',prefix),'WRONG_SOURCE')
    print(name,len(actual),lock['commit'],lock['split'],tree,want,sha(repo/prefix/'LICENSE'))
def native(lab):
    for line in (LOCK/'native.trees').read_text().splitlines():
        name,commit,tree=line.split()
        dep=lab/'deps'/name
        check(git(dep,'write-tree')==tree and git(dep,'cat-file','-t',commit)=='commit' and any(p['path']=='external/'+name and p['oid']==commit for p in load(LOCK/'quadrants.json')['paths']),'DEPENDENCY_MISMATCH')
        print(name,commit,tree)
if __name__=='__main__':
    for name in PINS:verify(Path(sys.argv[1]),name,sys.argv[2])
    if len(sys.argv)>3:native(Path(sys.argv[3]))
