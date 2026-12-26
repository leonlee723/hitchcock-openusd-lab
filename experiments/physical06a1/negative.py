"""Each adversarial case is a new isolated process. Alter only disposable rollback copies."""
from launch import *
from source_identity import key
import copy

def exercise(root:Path,lab:Path,folder:Path):
    folder.mkdir()
    official=runtime(root,lab,'WHEEL_REF')
    custom=runtime(root,lab,'SOURCE_CUSTOM')
    target=runtime(root,lab,'ROLLBACK')
    site=target/'lib/python3.12/site-packages'
    check(target.is_dir() and site.resolve()==site and target!=official,'WRONG_SOURCE')
    base,environment=command(root,lab,'ROLLBACK','cpu','qtest',[])
    pristine=load(Path(base[3]))
    custom_cmd,_=command(root,lab,'SOURCE_CUSTOM','cpu','qtest',[])
    cases={}
    def deny(label,code,swap=None,change=None,extra=None):
        d=folder/label
        d.mkdir()
        cmd=base.copy()
        env=environment.copy()
        if swap:cmd[0],cmd[7]=str(swap/'bin/python'),str(swap)
        if change:
            altered=copy.deepcopy(pristine)
            change(altered)
            altered['build_id']=key(altered['inputs'])
            env['HOME']=str(lab/'home'/altered['build_id']/'cpu')
            save(d/'test.json',altered)
            cmd[3:5]=[str(d/'test.json'),sha(d/'test.json')]
        if extra:extra(cmd,env)
        proc=subprocess.run(cmd,cwd=d,env=env,stdout=-1,stderr=-2,timeout=60)
        (d/'log').write_bytes(proc.stdout)
        cases[label]=dict(rc=proc.returncode,reason=proc.stdout.decode(errors='replace').strip().splitlines()[-1],command=cmd)
        save(d/'result.json',cases[label])
        print(label,proc.returncode,cases[label]['reason'],flush=True)
        check(proc.returncode!=0 and cases[label]['reason']=='ValueError: '+code and
              not any((d/n).exists() for n in ('verified.json','startup.json','states.npy')),'FAIL_OPEN')
    deny('wheel-as-local','WRONG_BUILD',official)
    deny('custom-as-pristine','WRONG_BUILD',custom)
    def swap_manifest(cmd,env):cmd[3]=custom_cmd[3]
    deny('swapped-manifest','WRONG_BUILD',extra=swap_manifest)
    deny('wrong-wheel-sha','INVALID_ARTIFACT',change=lambda d:d['artifacts']['quadrants'].update(sha256='0'*64))
    deny('abi','ABI_MISMATCH',change=lambda d:d['inputs'].update(abi='cp311'))
    deny('feature','UNAVAILABLE_DEVICE',change=lambda d:d['inputs'].update(features=['cuda']))
    deny('missing-device','UNAVAILABLE_DEVICE',extra=lambda c,e:c.__setitem__(6,'cuda:99'))
    deny('wrong-interpreter','WRONG_SOURCE',extra=lambda c,e:c.__setitem__(0,str(custom/'bin/python')))
    deny('stale-cache','WRONG_BUILD',extra=lambda c,e:e.update(HOME=str(folder)))
    (folder/'quadrants.py').write_text('raise AssertionError("shadow loaded")')
    deny('shadow','WRONG_SOURCE',extra=lambda c,e:e.update(PYTHONPATH=str(folder)))
    # Swap in official Genesis expectations while retaining actual local Quadrants.
    def genesis_mix(d):
        d['artifacts']['genesis-world']=load(lab/'manifests/WHEEL_REF.json')['artifacts']['genesis-world'] | {
            k:d['artifacts']['genesis-world'][k] for k in ('origin','sha256')}
    deny('genesis-record','WRONG_BUILD',change=genesis_mix)
    art=pristine['artifacts']['quadrants']['files']
    for label,path,code in [('native',site/next(p for p in art if 'quadrants_python.' in p and p.endswith('.so')),'INVALID_ARTIFACT'),
         ('resource',site/next(p for p in art if p.endswith('.bc')),'INVALID_ARTIFACT'),
         ('dependency',next(site.glob('numpy-*.dist-info')),'DEPENDENCY_MISMATCH')]:
        backup=folder/('backup-'+label)
        check(path.resolve()==path and not backup.exists(),'WRONG_SOURCE')
        path.rename(backup)
        try:
            if label=='native':path.write_bytes(b'deliberately truncated')
            deny(label,code)
        finally:
            if label=='native' and path.is_file() and path.read_bytes()==b'deliberately truncated':path.unlink()
            backup.rename(path)
    with (lab/'worker.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:run(root,lab,'ROLLBACK','cpu',folder,'collision','qtest')
        except BlockingIOError:cases['collision']=dict(reason='BUSY')
        else:raise AssertionError('concurrent launch')
    save(folder/'cases.json',cases)
if __name__=='__main__':exercise(*map(Path,sys.argv[1:]))
