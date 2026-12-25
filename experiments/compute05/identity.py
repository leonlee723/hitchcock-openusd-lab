"""Bind research identity to the actual build, independent of the product registry."""
from pathlib import Path
import json
import subprocess
import sys
from common import ROOT, X, W, SDK, BASE, LOCK, OLD, BIN, RES, key, check, digest, write

spec=json.loads((X/"candidate.lock.json").read_bytes())


def configuration():
    check(spec["baseline_sha256"]==digest(ROOT/"runtimes/native-deps.lock.yaml"),"baseline")
    check({k:v for k,v in spec.items() if k not in ("overlay","patched_header","baseline_sha256","prefix","on","off")}==
          {k:v for k,v in LOCK.items() if k not in ("prefix","on","off")},"configuration")
    check(set(spec["on"])==set(LOCK["on"])|{"BUILD_EXEC"} and
          set(spec["off"])==set(LOCK["off"])-{"BUILD_EXEC"} and
          ROOT/spec["prefix"]==SDK and SDK!=BASE,"features")
    check(digest(X/"cache-view.cmake")==spec["overlay"]["experiments/compute05/cache-view.cmake"],"overlay")
    return "research-exec-"+spec["tag"]+"-"+key(spec)[:16]


def identity():
    files=[BIN/"graph",BIN/"plain",BIN/"direct",BIN.parent/"lib/libpatch05.so",
           BIN.parent/"lib/libkernel05.so",RES/"generatedSchema.usda",RES/"plugInfo.json",
           SDK/"lib/libosdCPU.so",SDK/"lib/libusd_execUsd.so",SDK/"lib/libusd_exec.so",
           X/"plugin.cpp",X/"kernel.cpp",X/"kernel.h",X.parent/"compute04/geometry.cpp",
           W/"lab/compile_commands.json"]
    parts={str(f.relative_to(ROOT)):digest(f) for f in files}
    return dict(runtime=configuration(),backend=key(parts),parts=parts)


def elf(path):
    data=subprocess.check_output(["readelf","-d","-n",path],text=True,env={"PATH":"/usr/bin:/bin"})
    return dict(sha256=digest(path),dynamic=[s.strip() for s in data.splitlines()
                if any(k in s for k in ("NEEDED","RUNPATH","RPATH","SONAME","Build ID"))])


def verify():
    build=W/"build"
    cm=(build/"CMakeCache.txt").read_text().splitlines()
    baseline=(ROOT/".lab/h/build-usd/CMakeCache.txt").read_text().splitlines()
    mx=(ROOT/".lab/compute04/feature/usd/CMakeCache.txt").read_text().splitlines()
    for state in ("on","off"):
        for name in spec[state]:
            check(f"PXR_{name}:BOOL={state.upper()}" in cm,name)
    check("PXR_BUILD_EXEC:BOOL=OFF" in baseline and "PXR_BUILD_EXEC:BOOL=OFF" in mx and
          "PXR_ENABLE_MATERIALX_SUPPORT:BOOL=OFF" in baseline and
          "PXR_ENABLE_MATERIALX_SUPPORT:BOOL=ON" in mx,"isolation")
    check(f"CMAKE_INSTALL_PREFIX:PATH={SDK}" in cm and
          f'CMAKE_CXX_FLAGS_RELEASE:STRING={spec["flags"]}' in cm,"flags")
    for path,h in spec["patches"].items():
        check(digest(ROOT/path)==h,"patch")
    for path,h in spec["overlay"].items():
        check(digest(ROOT/path)==h,"overlay input")
    check(digest(build/"cacheView.h")==spec["patched_header"]==
          digest(SDK/"include/pxr/exec/exec/cacheView.h"),"installed header")
    cmds=json.loads((build/"compile_commands.json").read_bytes())
    for path,name in [("exec/exec/requestImpl.cpp","cache-view.json"),("sdf/identity.cpp","sdf-identity.json"),("hd/sceneIndexPluginRegistry.cpp","clang14.json")]:
        cmd,=[c["command"] for c in cmds if c["file"].endswith(path)]
        check(name in cmd and "-ivfsoverlay" in cmd,name)
    check(all("/.lab/h/sdk" not in c["command"] and "compute04/feature" not in c["command"] for c in cmds),"include")
    for lib in ("libosdCPU.so","libtbb.so"):
        check(digest(SDK/"lib"/lib)==digest(BASE/"lib"/lib),lib)
    mods=[p.name for p in (SDK/"lib").glob("libusd_*.so") if not (BASE/"lib"/p.name).exists()]
    check({"libusd_execUsd.so","libusd_usdExecImaging.so","libusd_exec.so"}<=set(mods),"Exec libs")
    files={str(f.relative_to(SDK)):digest(f) for f in sorted(SDK.rglob("*")) if f.is_file()}
    if (W/"sdk-files.json").exists():
        check(files==json.loads((W/"sdk-files.json").read_bytes()),"SDK changed")
    else:
        write(W/"sdk-files.json",files)
    info=identity()
    info.update(config=spec,official=OLD,additional=sorted(mods),nfiles=len(files),
                hashes={str(p.relative_to(W)):digest(p) for p in (W/"sdk-files.json",build/"CMakeCache.txt",
                        build/"compile_commands.json",W/"usd-deps.log",build/"identity.cpp",build/"sceneIndexPluginRegistry.cpp")},
                cmake=[l for l in cm if l.startswith(("PXR_BUILD_","PXR_ENABLE_","CMAKE_CXX_COMPILER:","CMAKE_CXX_FLAGS_RELEASE:",
                    "CMAKE_INSTALL_PREFIX:","TBB_ROOT:","Python3_","OpenSubdiv_DIR:"))])
    print(json.dumps(info,indent=2))


def loaded(job):
    out={}
    binaries=set(BIN.iterdir())|{BIN.parent/"lib/libpatch05.so",BIN.parent/"lib/libkernel05.so"}
    for tag in ("graph-steps","plain-steps","direct-test","candidate","base"):
        path=job/tag/"loaded.maps" if "-" in tag else job/(tag+".maps")
        libs={Path(row.split()[-1]).resolve() for row in path.read_text().splitlines()
              if "/" in row and ".so" in row}
        sdk=BASE if tag=="base" else SDK
        names={p.name for p in libs}
        check(len(names)==len(libs) and "libusd_usd.so" in names and "libtbb.so.12.12" in names,"unique runtime")
        for p in libs:
            if p.name.startswith(("libusd_","libosd","libtbb")) or "/pxr/" in str(p):
                check(p.is_relative_to(sdk),str(p))
                binaries.add(p)
            check(not p.is_relative_to(ROOT/".lab/compute04") and "opendcc" not in p.name,"mixed libraries")
        if tag=="plain-steps":
            check(not any(n.startswith("libusd_exec") for n in names) and "libpatch05.so" not in names,"plain")
        if tag=="graph-steps":
            check({"libusd_execUsd.so","libpatch05.so","libkernel05.so","libosdCPU.so.3.6.1"}<=names,"graph")
        if tag=="direct-test":
            check({"libusd_usdExecImaging.so","libusd_execGeom.so"}<=names,"scene index")
        out[tag]=sorted(str(p).removeprefix(str(ROOT)+"/") for p in libs)
    write(job/"elf.json",{str(p.relative_to(ROOT)):elf(p) for p in sorted(binaries)})
    write(job/"maps.json",out)


if __name__=="__main__":
    verify()
