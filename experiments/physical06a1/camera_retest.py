"""Rerun with Numba's dedicated cache locator, detect writes under the reference."""
from matrix import *
def stamp(folder):
    return {str(p.relative_to(folder)):(p.lstat().st_size,p.lstat().st_mtime_ns)
            for p in folder.rglob('*')}
def main(root,lab,name):
    original=root/'.lab/physical06a'
    before=stamp(original)
    evidence={}
    for v in V:
        job=lab/'jobs'/v
        run(root,lab,v,'cpu',job,name,'camera')
        d=job/name
        folder=Path(load(d/'result.json')['env']['NUMBA_CACHE_DIR'])
        caches=list(folder.rglob('jit_render*.nbc'))
        check(len(caches)>0 and all(p.resolve().is_relative_to(folder) for p in caches),'WRONG_SOURCE')
        evidence[v]=dict(cache=str(folder),files=len(caches),rgb=sha(d/'sensor.png'),npz=sha(d/'sensor.npz'))
        check(sha(d/'sensor.png')==sha(job/'sensor/sensor.png') and
              sha(d/'sensor.npz')==sha(job/'sensor/sensor.npz'),'SENSOR')
    after=stamp(original)
    delta=[k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)]
    save(lab/(name+'.json'),dict(variants=evidence,checked_paths=len(before),changes=delta))
    check(not delta,'UNEXPECTED_WRITE')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
