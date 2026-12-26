"""Cross-process negatives, calibration and identity checks, CPU only."""
from contract import *
from sim import load
from kernels import validate
import numpy as np,sys,copy
root=Path(sys.argv[1])
def reject(label,fn,*args):
    try:fn(*args)
    except (ValueError,FileNotFoundError) as e:print('INVALID',label,e)
    else:raise AssertionError(label)
for obj in [[],[1,2],[[0,1]],[[math.nan]*3],[[math.inf]*3],[[11]*3]]:
    reject('array',validate,np.array(obj,dtype='f'))
reject('dtype',validate,np.zeros((1,3),'d'))
reject('strided',validate,np.zeros((6,3),'f')[::2])
snap=read(root/'snap.json')
verify_snapshot(root,snap)
for scope,keyname,value in [('','project','wrong'),('session','backend','gen'),('session','dtype','<d'),
        ('session','shape',[1]),('session','complete',False),('session','revision','old'),
        ('frames','step',2),('frames','state',[[float('inf')],[]])]:
    data=copy.deepcopy(snap)
    (data['frames'][0] if scope=='frames' else data[scope] if scope else data)[keyname]=value
    reject(keyname,verify_snapshot,root,data)
for prefix in ['A','B']:
    src=load(root,prefix)
    report=read(root/src['evidence']['file'])
    for f in report['fields']:
        if f['field']=='proxy':
            old=f|dict(origin='unknown',extent=f['value'])
            reject('undersize',projection_field,f|dict(value=[a/2 for a in f['value']]),old,{'proxy'})
            projection_field(f,old,{'proxy'})
        if f['current'] is not None:
            reject('mass',projection_field,f|dict(value=3),f,{'mass'})
rows=list(map(json.loads,(root/'exec/stdout').read_text().splitlines()))
require(rows[5]['before']==rows[5]['after'] and rows[4]['A']==rows[5]['A'],'unrelated')
print('S5 lab:unused',rows[5]['notices'],'no callback')
runs=[read(root/f/'session.json') for f in ('ga0','ge0','ge2','ge3')]
require(runs[0]['model']==runs[1]['model']!=runs[2]['model']==runs[3]['model'] and
        len({r['edits']['edit_revision'] for r in runs})==3,'projection')
for r in runs:
    lo,hi=r['settings']['aabb'][0]
    dims=r['projection']['objects'][1]['size']
    require(np.allclose(np.subtract(hi,lo),dims) and np.allclose(np.diag(r['settings']['inertia'][0][0]),
        moment(dims,2)),'geometry')
    print(r['run_id'],r['model'],dims,r['settings']['body_mass'])
for run in ('gs4','gs5'):
    names={s.split()[-1] for s in (root/run/'loaded.maps').read_text().splitlines() if '/' in s}
    for lib in ('cudart','nvJitLink','nvrtc','cublasLt','cublas','cufft','curand','cusparse','cusolver'):
        paths=[p for p in names if Path(p).name.startswith('lib'+lib+'.so.')]
        print(run,lib,paths)
        require(len(paths)==1 and paths[0].startswith('/usr/local/cuda-12.8/'),'library')
