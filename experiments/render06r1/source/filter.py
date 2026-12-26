"""Offline replay from the verified upstream object store into the current Git repo."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
src, out = sys.argv[1:]
commit='7c48cb71e997a022595910549ab6c5a8bb6c0e8d'
tree='48714ef36b944c2f5a9cdddf58036c31fc0d798f'
keep='AUTHORS BUILDING.md CMakeLists.txt GNUmakefile LICENSE README.md make.bat src third_party tools'.split()
def git(*args,data=None,here=False):
    return subprocess.check_output(['git',*args],cwd=None if here else src,input=data)
def local(*args,data=None):
    return git(*args,data=data,here=True).decode().strip()
os.environ.update(GIT_NO_LAZY_FETCH='1',GIT_OPTIONAL_LOCKS='0',GIT_ALLOW_PROTOCOL='')
assert git('rev-parse',commit+'^{tree}').decode().strip()==tree
assert local('hash-object','-t','commit','--stdin',data=git('cat-file','commit',commit))==commit
rows=git('ls-tree','-r',commit).decode().splitlines()
files, omitted, index = {}, {}, []
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=src,stdin=-1,stdout=-1)
for row in rows:
    meta,path=row.split('\t')
    mode,kind,h=meta.split()
    if path.split('/')[0] not in keep:
        omitted[path]=meta
        continue
    assert mode in ('100644','100755') and kind=='blob'
    proc.stdin.write((h+'\n').encode())
    proc.stdin.flush()
    data=proc.stdout.read(int(proc.stdout.readline().split()[2]))
    assert proc.stdout.read(1)==b'\n'
    assert b'\0' not in data and not data.startswith(b'version https://git-lfs'),path
    assert local('hash-object','-w','--stdin',data=data)==h
    files[path]=[mode,h,len(data)]
    index.append(row+'\n')
proc.stdin.close()
assert proc.wait()==0
with tempfile.TemporaryDirectory() as t:
    os.environ.update(GIT_INDEX_FILE=t+'/index')
    local('update-index','--index-info',data=''.join(index).encode())
    filtered=local('write-tree')
    for role in ('AUTHOR','COMMITTER'):
        os.environ.update({'GIT_'+role+'_'+k:v for k,v in dict(NAME='Hitchcock Filter',EMAIL='filter@example.invalid',DATE='2026-12-27T00:00:00Z').items()})
    ref=local('commit-tree',filtered,'-m','Filtered Cycles '+commit)
Path(out).write_text(json.dumps(dict(upstream=commit,tree=tree,allow=keep,files=files,excluded=omitted,filtered=filtered,ref=ref),sort_keys=True,indent=1)+'\n')
print(ref)
