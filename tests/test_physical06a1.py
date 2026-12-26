"""Offline tests. Runtime negatives execute independently with the actual installations."""
import json
import sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1]
X=ROOT/'experiments/physical06a1'
sys.path.insert(0,str(X))
from source_identity import key,members,sha,load,LOCK
from verify_source import verify,PINS,IMPORT,git
from select_source import exclude
from launch import command

@pytest.mark.parametrize('name',list(PINS))
def test_filtered_tree(name):
    verify(ROOT,name)
    assert git(ROOT,'rev-parse',IMPORT[name]+':third_party/'+name)==load(LOCK/(name+'.json'))['selected_tree']

@pytest.mark.parametrize('path,mode',[('genesis/assets/x','100644'),('external/lib','160000'),
                                      ('x.obj','100644'),('examples/test.py','100644'),('.gitmodules','100644')])
def test_exclusions(path,mode):
    assert exclude(path,mode)

def test_no_resolver_core():
    rows=(LOCK/'runtime.lock').read_text().splitlines()
    names={r.split('==')[0].lower().replace('_','-') for r in rows}
    assert len(rows)==len(names)==90 and not names & {'genesis-world','quadrants'}
    assert all(len(row.split(' --hash=sha256:')[1])==64 for row in rows)
    assert sha(X/'limits.json')==sha(X.parent/'physical06a/limits.json')

def test_manifest_rejection(tmp_path):
    (tmp_path/'manifests').mkdir()
    (tmp_path/'manifests/WHEEL_REF.json').write_text('{}')
    with pytest.raises(ValueError,match='WRONG_BUILD'):
        command(ROOT,tmp_path,'WHEEL_REF','cpu','qtest',[])

@pytest.mark.parametrize('field',['abi','patch','source','compiler','cuda','recipe','variant'])
def test_content_id(field):
    row={'source':'abc','abi':'cp312'}
    assert key(row)==key(dict(reversed(list(row.items()))))
    assert key(row)!=key(row|{field:'changed'})

def test_record_traversal():
    with pytest.raises(ValueError,match='INVALID_ARTIFACT'):
        members('quadrants/../x,sha256=AAAA,1','quadrants')

@pytest.mark.parametrize('name',list(PINS))
def test_patch_is_disjoint(name):
    from verify_source import PATCH
    paths=git(ROOT,'diff','--name-only',PATCH[name]+'^',PATCH[name]).splitlines()
    assert paths==['third_party/'+name+'/'+('quadrants/python/export_lang.cpp' if name=='quadrants' else 'genesis/engine/scene.py')]

def test_manifest_catalog():
    files=list((ROOT/'reports/phase-0-6a-1/build-manifests').glob('*.json'))
    assert {p.stem for p in files}=={'SOURCE_CUSTOM','SOURCE_PRISTINE','UPDATE','WHEEL_REF'}
    assert len({load(p)['build_id'] for p in files})==4
    for fn in files:
        row=load(fn)
        assert key(row['inputs'])==row['build_id']
        assert sha(fn)==(LOCK/(fn.stem+'.sha256')).read_text().strip()
        assert row['inputs']['runtime_lock']==sha(LOCK/'runtime.lock')
