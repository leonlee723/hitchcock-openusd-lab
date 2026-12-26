"""Start only via launcher, using isolated Python and a caller-pinned manifest."""
import sys,os,json,sysconfig,time,importlib.metadata as md,importlib.util,runpy,ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'physical06a1'))
from source_identity import CORE,LOCK,HERE,load,sha,key,save,check,members
driver=HERE.parent/'physical06a'
def preflight(data,variant,device,env,lab,cache):
    spec=data['inputs']
    check(spec['variant']==variant,'WRONG_SOURCE')
    check(spec['abi']==sysconfig.get_config_var('SOABI') and sys.version.split()[0]==spec['python'],'ABI_MISMATCH')
    check(sys.executable==str(env/'bin/python') and Path(sys.prefix)==env and sys.flags.isolated and
          not any(k in os.environ for k in ['PYTHONPATH','PYTHONHOME','LD_PRELOAD']),'WRONG_SOURCE')
    check(device in ('cpu','cuda') and device in spec['features'],'UNAVAILABLE_DEVICE')
    check(spec['cuda']==load(Path('/usr/local/cuda-12.8/version.json'))['cuda']['version'],'ABI_MISMATCH')
    check(key(spec)==data['build_id'] and cache==lab/'home'/data['build_id']/device/Path.cwd().name,'WRONG_BUILD')
    check(sha(LOCK/'runtime.lock')==spec['runtime_lock'],'DEPENDENCY_MISMATCH')
    if variant!='WHEEL_REF':
        check(sha(lab/'abi/libz3.so.4')==spec['z3'],'ABI_MISMATCH')
    site=Path(sysconfig.get_paths()['purelib'])
    check(site.is_relative_to(env),'WRONG_SOURCE')
    for line in (LOCK/'runtime.lock').read_text().splitlines():
        name,v=line.split()[0].split('==')
        try:record=md.distribution(name)
        except md.PackageNotFoundError:raise ValueError('DEPENDENCY_MISMATCH')
        check(record.version==v and record.locate_file('').resolve()==site,'DEPENDENCY_MISMATCH')
    for name,package in CORE.items():
        source=spec['sources'][name]
        expected=data['artifacts'][name]
        check(source['commit']==load(LOCK/(name+'.json'))['commit'],'WRONG_SOURCE')
        if variant!='WHEEL_REF':
            path=lab/expected['origin']
            check(path.is_file() and path.resolve().is_relative_to(lab) and sha(path)==expected['sha256'],'INVALID_ARTIFACT')
        mod=importlib.util.find_spec(package)
        check(mod and Path(mod.origin).resolve()==site/package/'__init__.py','WRONG_SOURCE')
        d=md.distribution(name)
        check(d.locate_file('').resolve()==site and d.version==source['version'],'DEPENDENCY_MISMATCH')
        check(sha(site/(name.replace('-','_')+'-'+source['version']+'.dist-info')/'METADATA')==expected['metadata'],'WRONG_BUILD')
        files=members(d.read_text('RECORD'),package)
        check(files==expected['files'],'WRONG_BUILD')
        if variant!='WHEEL_REF':
            url=d.read_text('direct_url.json')
            check(url and json.loads(url)['url']==(lab/expected['origin']).as_uri(),'WRONG_BUILD')
        for path,h in files.items():
            if Path(path).suffix not in ('.py','.so','.bc','.vert','.frag','.geom'):continue
            p=site/path
            check(p.resolve()==p and p.is_file() and sha(p)==h,'INVALID_ARTIFACT')
    return site

def libraries():
    return sorted({line.split()[-1] for line in Path('/proc/self/maps').read_text().splitlines()
        if '/' in line and ('.so' in line or 'python3.12' in line)})

def upstream(script,func,variables):
    # Execute the exact test body, skipping decorators and networked repository conftest.
    source=script.read_text()
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==func)
    node.decorator_list=[]
    exec(compile(ast.Module([node],type_ignores=[]),str(script),'exec'),variables)
    return variables[func]

def main():
    start=time.monotonic()
    fn,digest,variant,device,expected,lab,task,*args=sys.argv[1:]
    lab=Path(lab)
    cache=Path(os.environ['HOME'])
    check(sha(Path(fn))==digest,'WRONG_BUILD')
    data=load(Path(fn))
    site=preflight(data,variant,device,Path(expected),lab,cache)
    os.environ.update(NUMBA_CACHE_DIR=str(cache/'numba'),NUMBA_CACHE_LOCATOR_CLASSES='UserProvidedCacheLocator')
    first=libraries()
    save(Path('startup.json'),dict(build=data['build_id'],python=sys.executable,device=device,
        cache=str(cache),maps=first,check_s=time.monotonic()-start))
    sys.path.insert(0,str(driver))
    from genesis_adapter import toolkit
    toolkit()
    import quadrants as qd
    from quadrants._lib import core
    native=Path(core.__file__).resolve()
    check(native.is_relative_to(site/'quadrants') and str(native) in libraries(),'WRONG_SOURCE')
    check(core.get_commit_hash()==data['inputs']['sources']['quadrants']['native_commit'] and
          qd.__version__==(1,6,0),'WRONG_BUILD')
    if variant!='WHEEL_REF':
        check([p for p in libraries() if '/libz3.so' in p]==[str(lab/'abi/libz3.so.4')],'ABI_MISMATCH')
    patched=variant in ('SOURCE_CUSTOM','UPDATE')
    marker=core.hitchcock_build_marker() if hasattr(core,'hitchcock_build_marker') else None
    check(marker==('hitchcock-qd-diagnostic-v1' if patched else None),'WRONG_BUILD')
    probe=[]
    if task in ('sim','camera','gtest'):
        import genesis_adapter
        import genesis as gs
        check(hasattr(gs.Scene,'hitchcock_step_count')==patched,'WRONG_BUILD')
        if task=='sim':
            class Observed(genesis_adapter.Genesis):
                def reset(self):
                    probe.append(self.scene.hitchcock_step_count() if patched else self.scene.sim.cur_step_global)
                    super().reset()
            genesis_adapter.Genesis=Observed
    if task in ('sim','camera','kernels','bridge'):
        if task=='sim':check(args[1:3]==['gen',device],'UNAVAILABLE_DEVICE')
        if task=='kernels':check(args[1:3]==['quad',device],'UNAVAILABLE_DEVICE')
        if task=='bridge':check(args[1]==device,'UNAVAILABLE_DEVICE')
        if task=='camera':check(device=='cpu','UNAVAILABLE_DEVICE')
        path=Path(__file__).with_name('dynamic.py') if task=='sim' else driver/(task+'.py')
        sys.argv=[str(path),*args]
        runpy.run_path(str(path),run_name='__main__')
        if task=='sim':check(probe==[480],'WRONG_BUILD')
    elif task=='qtest':
        import numpy as np
        qd.init(arch=qd.cuda if device=='cuda' else qd.cpu,enable_fallback=False,cpu_max_num_threads=4)
        from unittest import TestCase
        from types import SimpleNamespace
        from quadrants.lang.exception import QuadrantsIndexError
        raises=lambda typ,match:TestCase().assertRaisesRegex(typ,match)
        for test in ('test_ndarray_1d','test_mismatched_index_python_scope','test_ndarray_wrong_dtype'):
            upstream(HERE.parents[1]/'third_party/quadrants/tests/python/test_ndarray.py',test,
                dict(qd=qd,np=np,pytest=SimpleNamespace(raises=raises),QuadrantsIndexError=QuadrantsIndexError))()
            print('PASS',test,flush=True)
        qd.sync()
    elif task=='gtest':
        gs,torch=genesis_adapter.boot(device)
        tests=HERE.parents[1]/'third_party/genesis-world/tests'
        helpers=runpy.run_path(str(tests/'utils/assertions.py'))
        upstream(tests/'rigid/test_dynamics.py','test_all_fixed',dict(gs=gs,assert_allclose=helpers['assert_allclose']))(False)
    else:raise ValueError('UNSUPPORTED')
    maps=libraries()
    check(not any('/.lab/physical06' in p for p in maps+sys.path),'OLD_RUNTIME')
    for k,v in sys.modules.copy().items():
        if k.split('.')[0] in CORE.values() and getattr(v,'__file__',None):
            check(Path(v.__file__).resolve().is_relative_to(site/k.split('.')[0]),'WRONG_SOURCE')
    for lib in ('cudart','nvJitLink','nvrtc','cublasLt','cublas','cufft','curand','cusparse','cusolver'):
        hits=[p for p in maps if Path(p).name.startswith('lib'+lib+'.so.')]
        check(len(hits)==1 and hits[0].startswith('/usr/local/cuda-12.8/'),'ABI_MISMATCH')
    if task in ('qtest','bridge','kernels'):
        check(qd.lang.impl.current_cfg().arch==(qd.cuda if device=='cuda' else qd.cpu),'UNAVAILABLE_DEVICE')
    if device=='cuda':check('/usr/lib/x86_64-linux-gnu/libcuda.so.580.196.07' in maps,'UNAVAILABLE_DEVICE')
    check([p for p in maps if 'quadrants_python.' in p]==[str(native)],'WRONG_SOURCE')
    save(Path('verified.json'),dict(build=data['build_id'],variant=variant,device=device,task=task,
        manifest=digest,probe=probe,marker=marker,native=str(native),sha256=sha(native),
        qd=qd.__file__,genesis=gs.__file__ if 'gs' in locals() else None,
        native_commit=core.get_commit_hash(),maps=maps,elapsed=time.monotonic()-start))
if __name__=='__main__':main()
