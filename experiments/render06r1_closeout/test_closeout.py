import pytest
from capability_guard import accept, facts, LAB, JOB, pinned, load, REPORT
from verify_registry import verify, cycles


def test_sources():
    assert len(verify())==7


@pytest.mark.parametrize('field,value',[('path','../cycles'),('lock','third_party/upstreams.json')])
def test_registry_drift(field,value):
    index=load('third_party/SOURCE_REGISTRY.json')
    index['entries']['cycles'][field]=value
    with pytest.raises((ValueError,KeyError)):
        verify(index)


def test_pin():
    row=load('third_party/SOURCE_REGISTRY.json')['entries']['cycles']
    with pytest.raises(ValueError):
        cycles(row,load(row['lock'])|{'upstream':'0'*40})


@pytest.mark.parametrize('name,features',[
    ('CPU_adapt_0',['Mesh','beauty','cameraZ','worldNormal','primId']),
    ('lit-red',['PreviewSurface']),('lit-blue',['beauty']),('CPU_physics_0',['USD-bake'])])
def test_research(name,features):
    result=accept(facts(name),features)
    assert result['raw'] and result['semantic'] and not result['publish']


@pytest.mark.parametrize('change',[{'profile':'unknown'},{'revision':'stale'},{'receipt':'wrong'},
    {'mapping':None},{'adapter':'EXACT_NATIVE'},{'device':'CUDA'},{'publish':True}])
def test_wrong(change):
    with pytest.raises(ValueError):
        accept(facts('CPU_adapt_0')|change,['beauty'])


def test_source():
    with pytest.raises(ValueError):
        accept(facts('CPU_physics_0')|{'source':'other'},['beauty'])


def test_diagnostic():
    req=facts('CPU_base_0')
    assert not accept(req,[])['semantic']
    with pytest.raises(ValueError):
        accept(req,['beauty'])


@pytest.mark.parametrize('feature',['metricSensor','sRGB','MaterialX','instanceId','motionBlur',
    'unknownPass','Albedo','MotionVector','Cryptomatte','CyclesDLPack','concurrentHeavy'])
def test_denied(feature):
    with pytest.raises(ValueError,match='UNSUPPORTED|UNVERIFIED'):
        accept(facts('CPU_adapt_0'),[feature])


def test_failure_evidence():
    for a,b in [('base','blur'),('tex','texsrgb')]:
        assert pinned(JOB/'runs'/a/'color.bin')==pinned(JOB/'runs'/b/'color.bin')
    assert len({pinned(LAB/'mx2'/('lit-candidate-'+color)/'color.bin')
                for color in ('red','blue','flat')})==1
    assert sum(v['badDepth'] for v in load(REPORT+'sensor-pair.json')['dynamic3'].values())==16441
