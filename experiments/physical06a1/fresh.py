"""Archive only this run's screening caches. Retain their original evidence."""
from matrix import *
def archive(lab:Path,variants:list[str],label:str):
    dest=lab/label
    check(label in ('screen-cache','before-rollback'),'WRONG_SOURCE')
    with (lab/'worker.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        dest.mkdir()
        for v in variants:
            manifest=lab/'manifests'/(v+'.json')
            check(sha(manifest)==(LOCK/(v+'.sha256')).read_text().strip(),'WRONG_BUILD')
            build=load(manifest)['build_id']
            folder=lab/'home'/build
            check(folder.resolve()==folder and folder.parent==lab/'home','WRONG_SOURCE')
            if folder.exists():
                print(v,build,flush=True)
                folder.rename(dest/build)
if __name__=='__main__':archive(Path(sys.argv[1]),sys.argv[3:] or list(V),sys.argv[2])
