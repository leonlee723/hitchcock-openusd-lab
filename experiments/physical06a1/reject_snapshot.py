"""Corrupt copies in memory. Do not edit the published reference or the measured job."""
from copy import deepcopy
from snapshot import *
root=Path(sys.argv[1])
original=read(root/'snap.json')
verify_snapshot(root,original)
for name,mutate in {
    'partial':lambda s:s['frames'].pop(),
    'stale':lambda s:s['session'].update(revision='other'),
    'wrong_step':lambda s:s['frames'][1].update(step=8),
    'incomplete':lambda s:s['session'].update(complete=False),
    'wrong_orientation':lambda s:s['frames'][2]['state'][0].__setitem__(4,.1),
    'digest':lambda s:s['session']['output'].update(sha256='0'*64)
}.items():
    trial=deepcopy(original)
    mutate(trial)
    try:verify_snapshot(root,trial)
    except ValueError as exc:print(name,'rejected',str(exc))
    else:raise AssertionError(name)
verify_snapshot(root,read(root/'snap.json'))
print('restored')
