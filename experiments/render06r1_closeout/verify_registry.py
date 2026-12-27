"""Offline, version-specific inventory. No checkout, fetch, build or registry edits."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = 'c3b7f5420b8c2a3affc26113f757eec6a2ed7c27'


def require(value, why):
    if not value:
        raise ValueError(why)


def git(*args):
    return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()


def path(name: str) -> Path:
    p = ROOT/name
    require(not Path(name).is_absolute() and p.resolve() == p and p.is_file(), name)
    return p


def load(name):
    return json.loads(path(name).read_bytes())


def cycles(row, pin):
    manifest = load(row['filter'])
    require(all(pin[k] == manifest[k] for k in ('filtered','upstream','tree','ref','allow')), 'filter')
    require(not load(row['patch'])['upstreamPatches'] and pin['custom'] is None, 'patch')
    import_id = pin['sourceCommit']
    git('merge-base','--is-ancestor',import_id,'HEAD')
    parents = git('show','-s','--format=%P',import_id).split()
    require(len(parents)==2 and parents[0]==git('rev-parse','baseline/pre-0.6R.1^{}'), 'parents')
    message = git('show','-s','--format=%B',parents[1]).splitlines()
    require('git-subtree-dir: '+row['path'] in message and
            'git-subtree-split: '+pin['ref'] in message, 'trailers')
    tree = pin['filtered']
    require(tree == pin['pristine'] == git('rev-parse',parents[1]+'^{tree}') ==
            git('rev-parse',import_id+':'+row['path']), 'import')
    items = {}
    for line in git('ls-tree','-rl',tree).splitlines():
        meta, name = line.split('\t',1)
        mode, kind, oid, size = meta.split()
        require(kind=='blob' and mode in ('100644','100755'),name)
        items[name] = [mode,oid,int(size)]
    require(items==manifest['files'] and len(items)==pin['count']==1010 and
            sum(x[2] for x in items.values())==pin['bytes']==9738219, 'blobs')
    require((ROOT/'experiments/render06r1/locks/tree').read_text().strip()==tree,'build pin')
    for prefix in ('second','repeat'):
        require(load('reports/phase-0-6r-1/build-identity.json')[prefix]['tree']==tree,'ABI pin')
    return pin['source'],pin['upstream'],tree,list(load(row['license'])['sourceNotices'])


def verify(registry=None):
    index = registry or load('third_party/SOURCE_REGISTRY.json')
    path(index['rollback'])
    rows = index['entries']
    require(set(rows)==set(git('ls-tree','-d','--name-only','HEAD:third_party').split()),'coverage')
    result = {}
    for name,row in rows.items():
        prefix = row['path']
        require(prefix=='third_party/'+name,'prefix')
        path(row['guide'])
        lock = path(row['lock'])
        require(git('hash-object',str(lock))==git('rev-parse',CANDIDATE+':'+row['lock']), 'frozen pin')
        notices=['LICENSE']
        if name=='opendcc':
            pin=dict(line.split(': ',1) for line in lock.read_text().splitlines() if ': ' in line)
            url,commit,tree = pin['url'],pin['sha'],pin['tree']
            require(pin['prefix']==prefix and git('rev-parse',pin['merge']+':'+prefix)==tree,'OpenDCC')
            notices=pin['notices'].strip('[]').split(', ')
        elif name=='cycles':
            url,commit,tree,notices=cycles(row,load(row['lock']))
        elif 'key' in row:
            pin=load(row['lock'])[row['key']]
            url,commit,tree=pin['repository'],pin['commit'],pin['packages'][name]['tree']
        else:
            pin=load(row['lock'])
            patch=load(row['patch'])[name]
            require(all(patch[k]==pin[k] for k in ('version','url','commit','selected_tree','split')),name)
            url,commit,tree=pin['url'],pin['commit'],git('rev-parse',patch['patch']+':'+prefix)
            notices=list(patch['notices'])
        require(tree==git('rev-parse','HEAD:'+prefix) and
                not git('status','--porcelain','--',prefix),name)
        for file in notices:
            path(prefix+'/'+file)
        result[name]=dict(url=url,commit=commit,installedTree=tree,notices=notices,**row)
    return result


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
