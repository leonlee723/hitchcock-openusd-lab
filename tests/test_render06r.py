"""Offline contract and captured data tests. No renderer or GPU launches."""
import json
from pathlib import Path
import importlib.util
import pytest

ROOT=Path(__file__).resolve().parents[1]
X=ROOT/'experiments/render06r'
E=ROOT/'reports/phase-0-6r'
spec=importlib.util.spec_from_file_location('consume06r',X/'consume.py')
api=importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)

def test_timing():
    cfg=json.loads((X/'limits.json').read_text())
    assert [10*t for t in cfg['frames']]==[0,80,240,480]
    assert cfg['sensorStrictMismatch']==0

@pytest.mark.parametrize('variant',['WHEEL_REF','SOURCE_PRISTINE','SOURCE_CUSTOM'])
def test_manifest(variant):
    lock=ROOT/'experiments/physical06a1/locks'/(variant+'.sha256')
    path=ROOT/'reports/phase-0-6a-1/build-manifests'/(variant+'.json')
    assert api.file_hash(path)==lock.read_text().strip()
    assert json.loads(path.read_bytes())['inputs']['variant']==variant

def test_actual_results():
    result=json.loads((E/'analysis.json').read_bytes())
    assert len(result['maxBoxEdgeErrorPx'])==18
    assert max(result['maxBoxEdgeErrorPx'].values())<=2
    assert all(o['zErr']<.02 and o['normalErr']<.02 for o in result['planes'].values())
    assert all(d['interiorWrongID']==0 for d in result['dynamic'].values())
    assert result['difference']['q-exec2-q-ordinary2']==[0,0]
    assert result['difference']['S0-S2'][1]>0

@pytest.mark.parametrize('case',['good','stale','backend','shape','truncate','link','incomplete','escape','dark'])
def test_consumer(tmp_path,case):
    import shutil
    src=E/'renders/base'
    dst=tmp_path/'base'
    shutil.copytree(src,dst)
    file=dst/'complete.json'
    rec=json.loads(file.read_bytes())
    request=api.file_hash(dst/'request.json')
    backend=json.loads((dst/'request.json').read_bytes())['library']
    if case=='good':
        assert api.consume(dst,request,backend)['rc']==0
        return
    if case=='stale':request='0'*64
    if case=='backend':backend='0'*64
    if case=='shape':rec['files']['color.bin'][0]-=1
    if case=='dark':rec['stats']['rgb'][0]=0
    if case=='escape':rec['files']['../outside']=[0,'']
    if case=='truncate':(dst/'color.bin').write_bytes(b'x')
    if case=='link':
        (dst/'color.bin').rename(tmp_path/'outside')
        (dst/'color.bin').symlink_to(tmp_path/'outside')
    file.write_text(json.dumps(rec))
    if case=='incomplete':file.rename(dst/'pending')
    with pytest.raises(ValueError):
        api.consume(dst,request,backend)
