"""CPU-only contract tests, no simulator import or hidden fixture."""
import pytest
from experiments.physical06a import contract as c

@pytest.mark.parametrize('name,value',[('revision','old'),('frame','local'),('unit','kg'),
    ('step',1),('expires',-1),('target','Ground'),('fx',-13),('fx',float('nan')),('fx',float('inf'))])
def test_control(name,value):
    cmd=dict(revision='new',frame='world-Z',unit='N',step=0,expires=0,target='LightBox',fx=12)
    assert c.action(cmd,'new',0)==12
    with pytest.raises(ValueError):c.action(cmd|{name:value},'new',0)

@pytest.mark.parametrize('field,value',[('mass',-1),('mass',0),('inertia',[0]*3),
    ('pos',[0,0,-1]),('id','wrong'),('size',[0,1,1]),('collider',''),('mu',float('nan')),
    ('frame','cm'),('dt',0),('dt',-1),('dt',.1),('duration',1e9)])
def test_contract(field,value):
    objects=[dict(id=name,mass=m,com=[0]*3,size=[2,1,1],pos=[i*3,0,1],dynamic=bool(i),
        path='/World/Props/'+name,inertia=c.moment([2,1,1],m),collider='box',mu=.5,bounce=0)
        for i,(name,m) in enumerate(zip(('Ground','LightBox','HeavyBox'),(0,2,6)))]
    model=dict(objects=objects,gravity=[0,0,-9.81],dt=1/240,duration=2,frame='Z-up SI')
    c.valid(model)
    (model if field in model else objects[1])[field]=value
    with pytest.raises(ValueError):c.valid(model)

def test_links(tmp_path):
    p=tmp_path/'partial'
    p.write_bytes(b'half')
    r=c.ref(p,'schema')
    link=tmp_path/'other'
    link.symlink_to(p)
    for name in ('other','../'+tmp_path.name+'/partial'):
        with pytest.raises(ValueError):c.check_ref(tmp_path,r,name,'schema')
    for k in r:
        with pytest.raises(ValueError):c.check_ref(tmp_path,r|{k:'wrong'},p.name,'schema')
    p.write_bytes(b'full')
    with pytest.raises(ValueError):c.check_ref(tmp_path,r,p.name,'schema')

def test_review():
    yes=dict(scope='synthetic-test-only',source='s',patch='p',accept=True)
    c.review(yes,'s','p',True)
    for delta in [dict(accept=False),dict(source='old'),dict(scope='project'),dict(patch='changed')]:
        with pytest.raises(ValueError):c.review(yes|delta,'s','p',True)
    with pytest.raises(ValueError):c.review(yes,'s','p',False)
    p=dict(field='mass',origin='measured',revision='s',proof=['test'],unit='kg',value=2,prim='LightBox')
    c.projection_field(p,p,{'mass'})
    for change in [dict(value=3),dict(proof=[]),dict(unit='g'),dict(origin='unknown')]:
        with pytest.raises(ValueError):c.projection_field(p|change,p,{'mass'})
