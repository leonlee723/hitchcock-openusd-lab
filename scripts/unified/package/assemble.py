"""Assemble only the tested Jammy runtime. Never copy a workstation venv."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from hitchcock.sdk_identity import SDK, BUILD_ID, digest, check

B = SDK.parent
cmake = next((ROOT/".venv/lib").glob("python*/site-packages/cmake/data/bin/cmake"))
H = B / "host"
D = ROOT / ".lab/studio-deps"
U = D / "root/usr"
L = U / "lib/x86_64-linux-gnu"
stage = Path(sys.argv[1]).resolve()
rewritten = {}
stage.mkdir()
sources = {}
elfs = deque()


def copy(file, dest, origin):
    target = stage / dest
    if file.is_dir():
        for child in sorted(file.iterdir()):
            if child.name not in ("__pycache__", "cmake", "include", "sitecustomize.py") and child.suffix not in (".a", ".pyc", ".pyo", ".h", ".la", ".prl", ".pyi"):
                copy(child, Path(dest) / child.name, origin)
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(file, target)
    sources[str(dest)] = origin
    with target.open("rb") as stream:
        if stream.read(4) == b"\x7fELF":
            elfs.append(target)


def output(cmd):
    return subprocess.check_output(cmd, text=True, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})


studio = json.loads((ROOT/"runtimes/native-deps.lock.yaml").read_text())["studio"]
check(digest(ROOT/studio["overlay"]) == studio["overlay_sha256"], "Studio overlay mismatch")
for pkg, version in studio["system_inputs"].items():
    check(output(["dpkg-query","-W","-f=${Version}",pkg]) == version, f"unapproved {pkg}")

for rel in ("lib/usd", "lib/python3.10", "plugin/usd", "LICENSE.txt", "NOTICE.txt"):
    copy(SDK/rel, "sdk/"+rel, "OpenUSD")
for path in (SDK/"lib").glob("lib*.so*"):
    if path.name.startswith("libusd_") or path.name in ("libtbb.so.12", "libtbbmalloc.so.2", "libosdCPU.so.3.6.1", "libosdGPU.so.3.6.1"):
        copy(path, "sdk/lib/"+path.name, "SDK")
manifest = json.loads((SDK/"usd-sdk-manifest.json").read_text())
check(manifest["build_id"] == BUILD_ID, "stale SDK")
manifest["files"] = {k:v for k,v in manifest["files"].items() if (stage/"sdk"/k).is_file()}
(stage/"sdk/usd-sdk-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
sources["sdk/usd-sdk-manifest.json"] = "SDK"
copy(B/"bin/usd-probe", "bin/usd-probe", "Hitchcock")
for rel in ("bin/dcc_base.bin", "configs", "packages", "plugin", "i18n", "lib/python3.10"):
    copy(H/rel, "host/"+rel, "OpenDCC")
built = {p.name for p in (B/"build-host").rglob("*.so")}
for p in (H/"lib").glob("*.so"):
    if p.name in built:
        copy(p, "host/lib/"+p.name, "OpenDCC")
for rel in ("platforms/libqxcb.so","xcbglintegrations","imageformats","iconengines"):
    copy(L/"qt5/plugins"/rel, "plugins/qt/"+rel, "Qt")
copy(Path("/usr/bin/python3.10"), "runtimes/python/bin/python3.10", "python3.10-minimal")
for pkg in ("libpython3.10-minimal", "libpython3.10-stdlib"):
    for line in output(["dpkg-query","-L",pkg]).splitlines():
        p = Path(line)
        if p.is_file() and line.startswith("/usr/lib/python3.10/") and p.name!="sitecustomize.py":
            copy(p,"runtimes/python/"+line[5:],pkg)
for module in ("PySide2", "shiboken2", "pygments", "six.py", "numpy", "OpenGL"):
    copy(U/"lib/python3/dist-packages"/module, "packages/"+module, "studio-jammy")
copy(D/"modules/Qt.py", "packages/Qt.py", "studio-python")
for rel in ("src/hitchcock/dcc", "src/hitchcock/sdk_identity.py", "src/hitchcock/gateway.py",
            "src/hitchcock/protocol.py", "src/hitchcock/usd_host.py", "scripts/unified/boot.py",
            "scripts/unified/worker.sh", "scripts/unified/slice.sh", "scripts/unified/gui",
            "scripts/opendcc/gui", "scripts/opendcc/studio.sh", "scripts/opendcc/studio.ocio",
            "studio/packages/hitchcock", "runtimes/native-deps.lock.yaml", "runtimes/runtime_manifest.yaml", "upstream.lock.yaml",
            "runtimes/studio-sources.lock", "runtimes/studio-python.lock", "runtimes/studio-jammy.sha256", "runtimes/usd-python/uv.lock",
            "docs/sdk/CAPABILITY_REGISTRY.yaml"):
    copy(ROOT/rel, rel, "Hitchcock")
copy(ROOT/"scripts/unified/launcher", "hitchcock", "Hitchcock")
for dep in ("ads","sentry","openmesh"):
    copy(D/"src"/dep/"LICENSE", "licenses/"+dep, dep)
for p in (ROOT/"third_party/opendcc").glob("*.txt"):
    if "LICENSE" in p.name or "NOTICE" in p.name:
        copy(p,"licenses/opendcc/"+p.name,"OpenDCC")
for dep in ("osd", "tbb"):
    for f in (ROOT/".lab/src"/dep).glob("*.txt"):
        if f.name in ("LICENSE.txt","NOTICE.txt"):
            copy(f, "licenses/"+dep+"/"+f.name, dep)
copy(next((D/"modules").glob("qt_py*.dist-info/licenses/LICENSE")), "licenses/qt-py", "Qt.py")
for pkg in ("libpython3.10-minimal","libpython3.10-stdlib","python3.10-minimal","libtbb2"):
    copy(Path("/usr/share/doc")/pkg/"copyright", "licenses/ubuntu/"+pkg, pkg)
for p in (U/"share/doc").glob("*/copyright"):
    if p.is_file():
        copy(p,"licenses/jammy/"+p.parent.name,"studio-jammy")

# Avoid workstation-specific CUDA toolkit search paths for the OpenCL loader.
copy(Path("/usr/lib/x86_64-linux-gnu/libOpenCL.so.1"),"lib/libOpenCL.so.1","ocl-icd-libopencl1")
copy(Path("/usr/share/doc/ocl-icd-libopencl1/copyright"),"licenses/ubuntu/ocl-icd-libopencl1","ocl-icd-libopencl1")
# Resolve dependencies against the approved inputs. Leave distro/platform libraries to dpkg.
search = [stage/d for d in ("sdk/lib","host/lib","host/plugin/opendcc","host/plugin/usd","lib")]
search.extend(sorted((stage/"host/packages").glob("*/lib")))
seen = set()
system = set()
while elfs:
    f = elfs.popleft()
    dynamic = output(["readelf","-d",f])
    for rpath in re.findall(r'\((?:RPATH|RUNPATH)\).*?\[(.*?)\]', dynamic):
        relative = ":".join(x for x in rpath.split(":") if x.startswith("$ORIGIN"))
        if relative != rpath:
            rewritten[str(f.relative_to(stage))] = digest(f)
            output([cmake, f"-Dbinary={f}", f"-Dold={rpath}",
                    f"-Dnew={relative}", "-P", ROOT/"scripts/unified/package/rpath.cmake"])
            verified = output(["readelf","-d",f])
            check(not any(x and not x.startswith("$ORIGIN") for path in
                          re.findall(r'\((?:RPATH|RUNPATH)\).*?\[(.*?)\]',verified)
                          for x in path.split(":")), f"absolute RUNPATH {f}")
    for soname in re.findall(r'\(NEEDED\).*?\[(.*?)\]', dynamic):
        if soname in seen:
            continue
        seen.add(soname)
        if any((d/soname).exists() for d in search):
            continue
        for folder in (B/"extra/lib", L, U/"lib"):
            if (folder/soname).is_file():
                copy(folder/soname, "lib/"+soname, "studio-deps")
                break
        else:
            if soname == "libtbb.so.2":
                copy(Path("/usr/lib/x86_64-linux-gnu/libtbb.so.2"),"lib/"+soname,"libtbb2 (Embree)")
            else:
                system.add(soname)
if not (stage/"lib/libpython3.10.so.1.0").exists():
    copy(L/"libpython3.10.so.1.0","lib/libpython3.10.so.1.0","studio-jammy")

env = {"PATH":"/usr/bin:/bin","LC_ALL":"C","LD_LIBRARY_PATH":":".join(map(str,search))}
def audit(rel):
    f = stage/rel
    with f.open("rb") as stream:
        if stream.read(4) != b"\x7fELF":
            return set()
    data = subprocess.check_output(["ldd",f],env=env,text=True,stderr=subprocess.STDOUT)
    check("not found" not in data and str(ROOT/".lab") not in data.replace(str(stage),""), f"{rel}: {data}")
    return {p for p in re.findall(r'=> (/[^ ]+)',data) if not p.startswith(str(stage)+"/")}

with ThreadPoolExecutor(6) as pool:
    paths = sorted(set().union(*pool.map(audit,sources)))
check(not any(re.search(r"/lib(usd_|tbb|python3|Qt5|osd)", p) for p in paths), f"external SDK {paths}")
owners = {}
for listing in Path("/var/lib/dpkg/info").glob("*.list"):
    for line in listing.read_text(errors="ignore").splitlines():
        if line.startswith(("/usr/lib/","/lib/")):
            owners[line.removeprefix("/usr")] = listing.name.split(".list")[0].split(":")[0]
deps = sorted({"bash","coreutils","libgl1","libglx0"} | {owners[str(Path(p).resolve()).removeprefix("/usr")] for p in paths})
for key in rewritten:
    if key.startswith("sdk/"):
        rel = key[4:]
        check(manifest["files"][rel] == rewritten[key], f"SDK input changed: {rel}")
        manifest["files"][rel] = digest(stage/key)
        if rel in manifest["essential"]:
            manifest["essential"][rel] = manifest["files"][rel]
(stage/"sdk/usd-sdk-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
files = {k:dict(origin=v,sha256=digest(stage/k)) for k,v in sorted(sources.items())}
data = dict(build_id=BUILD_ID,platform="Ubuntu 22.04 amd64",commercial_release=False,
            before_rpath_change=rewritten,
            entrypoints=["hitchcock probe","hitchcock dcc","hitchcock studio TASK","hitchcock cpp DIR"],
            deb_depends=", ".join(deps), system=paths,files=files)
(stage/"manifest.json").write_text(json.dumps(data,indent=2)+"\n")
print(BUILD_ID,len(files),"files",len(paths),"system libraries",deps)
