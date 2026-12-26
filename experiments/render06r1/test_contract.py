"""Run with PHASE_JOB pointing at a completed staging area."""
from copy import deepcopy
import pytest
from worker import *
w=Path(os.environ['PHASE_JOB'])
@pytest.mark.parametrize('name,reason',[
    ('instances','UNSUPPORTED_PRIM'),('patchbadshader','UNSUPPORTED_MATERIAL'),
    ('patchbadport','UNSUPPORTED_PORT'),('patchabsent','MISSING_TEXTURE')])
def test_refuse(name,reason):
    q=packet(w,w/f'fixtures2/{name}.usda',0)
    assert q['profile']=='DIAGNOSTIC_ONLY'
    q['profile']='EXACT_NATIVE'
    with pytest.raises(ValueError,match=reason):validate(w,q,deepcopy(q))
@pytest.mark.parametrize('change,reason',[
    ({'device':'HIP'},'UNAVAILABLE_DEVICE'),({'size':(0,0)},'UNSUPPORTED_SHAPE'),
    ({'passes':['albedo']},'UNSUPPORTED_PASS'),({'profile':'unknown'},'UNSUPPORTED_ADAPTER'),
    ({'preflight':'old'},'STALE_PROFILE'),({'publish':True},'INVALID_SETTINGS'),
    ({'library':'wrong'},'WRONG_BUILD'),({'host':'wrong'},'WRONG_BUILD'),
    ({'closure':{}},'INVALID_ARTIFACT'),({'step':50},'WRONG_STEP')])
def test_identity(change,reason):
    q=packet(w,w/'scenes0/SOURCE_PRISTINE/lit.usda',8)|change
    with pytest.raises(ValueError,match=reason):validate(w,q,deepcopy(q))
@pytest.mark.parametrize('pin,reason',[
    ({},'MISSING_KERNEL'),({'sm_80.cubin.zst':'wrong'},'ARCH_MISMATCH'),
    ({'sm_86.cubin.zst':'wrong'},'WRONG_KERNEL')])
def test_kernel(pin,reason):
    with pytest.raises(ValueError,match=reason):verify_kernel(w,'CUDA',pin)
def test_optix():
    with pytest.raises(ValueError,match='MISSING_KERNEL'):verify_kernel(w,'OPTIX',{})
    with pytest.raises(ValueError,match='WRONG_KERNEL'):verify_kernel(w,'OPTIX',{'kernel.ptx.zst':'bad'})
def test_source():
    repo=Path(__file__).resolve().parents[2]
    assert subprocess.check_output(['git','-C',repo,'rev-parse','HEAD:third_party/cycles'],text=True).strip()==(Path(__file__).parent/'locks/tree').read_text().strip()
def test_oracle():
    index=read(w/'preflight.json')
    assert index['fixtures2/adapt.usda']['status']=='EXPLICIT_ADAPTER'
    assert index['fixtures2/instances.usda']['paths']['/World/Props/Ball']=='Sphere'
    assert index['fixtures2/adapt.usda']['paths']['/World/Props/Ball']=='Mesh'
    assert index['fixtures2/unnorm.usda']['lights']['/World/Lights/Key']['normalize']==[False,True]
    assert index['fixtures2/double.usda']['lights']['/World/Lights/Key']['intensity']==[6,True]

from dataclasses import replace
from exchange import Exchange,require_live
@pytest.mark.parametrize('changes,reason',[
    ({'gpu':'other'},'DEVICE_MISMATCH'),({'context':'old'},'DEVICE_MISMATCH'),
    ({'revision':'old'},'STALE_REVISION'),({'frame':8},'STALE_REVISION'),
    ({'pid':-1},'PROCESS_MISMATCH'),({'ready':False},'PRODUCER_INCOMPLETE'),
    ({'lease':'closed'},'STALE_HANDLE')])
def test_lifetime(changes,reason):
    item=Exchange('live',0,'qd','local','primary',os.getpid(),(4096,3),'f32',(3,1),'one',True)
    require_live(item,item,{'one'},'torch.dlpack')
    with pytest.raises(ValueError,match=reason):require_live(replace(item,**changes),item,{'one'},'torch.dlpack')
    with pytest.raises(ValueError,match='REQUIRES_USD_BAKE'):require_live(item,item,{'one'},'HdCyclesPlugin')
