"""Explicit offline job. Never take tool, cache, interpreter or output paths from callers."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "src"))
from hitchcock.geometry.installation import SPEC, contract, checked, installed, ensure, libraries
from hitchcock.sdk_identity import LOCK, SDK, validate, digest
from hitchcock.geometry.runtime import package_hash, NUMPY_SHA256


def output(*args, env=None):
    return subprocess.check_output(args, cwd=root, text=True, timeout=30, env=env).strip()


def verify_inputs(pins):
    cache = Path(output("/usr/bin/git", "rev-parse", "--path-format=absolute", "--git-common-dir")).parent
    ensure(cache.resolve() == cache and (root == cache or root.is_relative_to(cache / ".lab")))
    for name, sha in pins["cache"].items():
        checked(cache / name, sha)
    for name, sha in pins["tools"].items():
        path = root / name
        checked(path.resolve() if name.startswith("/usr/bin/") else path, sha)
    for name, sha in pins["local"].items():
        path = root / name
        if name.endswith("/bin/python"):
            path = path.resolve()
            ensure(path == cache / ".lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/hitchcock-python")
        elif name.endswith("/libtbb.so.12"):
            path = path.with_name("libtbb.so.12.12")
        checked(path, sha)
    for name, sha in pins["trees"].items():
        folder = (cache if name.startswith(".lab/studio-deps/") else root) / name
        h = hashlib.sha256()
        for p in sorted(folder.rglob("*")):
            ensure(p.resolve() == p)
            if p.is_file():
                h.update(str(p.relative_to(folder)).encode() + bytes.fromhex(digest(p)))
        ensure(h.hexdigest() == sha, name)
    ensure(package_hash() == NUMPY_SHA256, "NUMPY_IDENTITY")
    return cache


def build(cache, record, binary):
    paths = libraries(record)
    target = binary.parent
    ensure(target.resolve() == target)
    target.mkdir(parents=True, mode=0o700)
    cmake = root / ".venv/lib/python3.12/site-packages/cmake/data/bin/cmake"
    ninja = root / ".venv/bin/ninja"
    h = root / ".lab/h"
    env = dict(os.environ, HOME=str(target), TMPDIR=str(target))
    for args in ([cmake, "--version"], [ninja, "--version"], ["/usr/bin/c++", "--version"],
                 [cmake, "-G", "Ninja", "-S", "src/hitchcock/geometry/native", "-B", target,
                  f"-DCMAKE_MAKE_PROGRAM={ninja}", f"-DH={h}", f"-DD={cache}/.lab/studio-deps",
                  "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_EXE_LINKER_FLAGS=-Wl,-rpath-link,{h}/sdk/lib",
                  "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON"],
                 [cmake, "--build", target, "-j", "2", "--verbose"]):
        subprocess.run(args, check=True, timeout=240, env=env, stdout=sys.stderr)
    checked(binary, record["executable"])
    lib = target / "lib"
    lib.mkdir()
    for name, path in paths.items():
        (lib / name).symlink_to(path)
    with (target / "identity.json").open("x") as f:
        json.dump(record, f, indent=2)


def probe(record):
    binary, paths, env = installed()
    linked = output("/usr/bin/ldd", binary, env=env)
    ensure(all(str(binary.parent / "lib" / k) in linked for k in paths))
    from hitchcock.geometry.arrays import np
    from hitchcock.geometry.model import MeshData
    from hitchcock.geometry.shapes import loft, outline
    from hitchcock.geometry.kernels import igl, far, trace, SpatialQuery

    ensure(not {"pxr", "PySide6", "bpy"} & sys.modules.keys())
    m = loft(outline(1, 1), [[0, 0, 0, 1], [0, 0, 1, 1]])
    grid = [far(m, i, [(0, 1, .5)]) for i in range(3)]
    sizes = [(len(x.points), len(x.faces)) for x in grid]
    ensure(sizes == [(8, 6), (26, 24), (98, 96)])
    open_mesh = MeshData(
        [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [[0, 1, 2, 3]])
    view = igl(open_mesh)
    ensure(len(view["loops"]) == 1 and sorted(view["loops"][0]) == list(range(4))
           and np.allclose(view["normals"], [0, 0, 1]))
    r = trace([m], SpatialQuery("probe", (m.digest,), [[0, 0, 2], [3, 3, 2]], [[0, 0, -1]]*2), "probe")
    ensure(abs(r["hits"][0]["distance"] - 1) < 1e-5 and r["hits"][1] is None)
    return dict(status="READY", identity=record, path=str(binary), sha256=digest(binary),
                maps=r["maps"], ldd=linked, dynamic=output("/usr/bin/readelf", "-d", binary),
                cube=m.digest, far=sizes, igl=view["loops"], hits=r["hits"], numpy=np.__file__,
                limits=dict(timeout=30, inputOutputBytes=33554432), compiler=output("/usr/bin/c++", "--version"))


def main(mode):
    ensure(mode in ("prepare", "probe"))
    pins, record = contract()
    binary = root / SPEC["executable"]
    if mode == "probe" and not binary.exists():
        installed()
    cache = verify_inputs(pins)
    py = root / ".lab/h/py/cpython-3.12.16-linux-x86_64-gnu"
    worker = output(py / "bin/python3.12", "-IBS", __file__, "abi",
                    env=dict(os.environ, LD_LIBRARY_PATH=f"{SDK}/lib:{py}/lib"))
    if mode == "prepare" and not binary.parent.exists():
        build(cache, record, binary)
    print(json.dumps(probe(record) | dict(worker=json.loads(worker)), indent=2))


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["abi"]:
            validate(SDK)
            from hitchcock.geometry.arrays import np
            print(json.dumps(dict(python=sys.version, soabi=LOCK["soabi"], numpy=np.__version__,
                                  path=np.__file__, maps=Path("/proc/self/maps").read_text())))
        else:
            main(*sys.argv[1:])
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(status="UNAVAILABLE", error=str(exc))))
        raise
