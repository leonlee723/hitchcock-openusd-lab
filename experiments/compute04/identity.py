"""Separate research identity. Never used by the product launcher."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
X = Path(__file__).parent
W = ROOT/".lab/compute04"
B = W/"feature"
SDK = B/"sdk"


def digest(path: Path) -> str:
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def configuration() -> dict:
    spec = json.loads((ROOT/"runtimes/native-deps.lock.yaml").read_text())["sdk"]
    feature = "ENABLE_MATERIALX_SUPPORT"
    spec["off"].remove(feature)
    spec["on"].append(feature)
    spec.update(prefix=str(SDK.relative_to(ROOT)), materialx="1.39.5",
                dependencies=digest(X/"materialx.lock"),recipe=digest(X/"candidate.sh"))
    return spec


def identity(spec: dict) -> str:
    return "research-"+spec["tag"]+"-"+hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()[:16]


if __name__=="__main__":
    spec = configuration()
    cache = (B/"usd/CMakeCache.txt").read_text().splitlines()
    for state in ("on","off"):
        for name in spec[state]:
            assert f"PXR_{name}:BOOL={state.upper()}" in cache, name
    assert f"CMAKE_INSTALL_PREFIX:PATH={SDK}" in cache
    assert all(digest(ROOT/p)==h for p,h in spec["patches"].items())
    commands = json.loads((B/"usd/compile_commands.json").read_text())
    for source,vfs in [("sdf/identity.cpp","sdf-identity"),("hd/sceneIndexPluginRegistry.cpp","clang14")]:
        cmd, = [c["command"] for c in commands if c["file"].endswith(source)]
        assert "-ivfsoverlay" in cmd and vfs+".json" in cmd
    for c in commands:
        assert ".lab/h/sdk" not in c["command"]
    assert (SDK/"lib/libusd_usdMtlx.so").is_file()
    assert (SDK/"lib/libMaterialXCore.so.1.39.5").is_file()
    for lib in ["libosdCPU.so","libtbb.so"]:
        assert digest(SDK/"lib"/lib)==digest(ROOT/".lab/h/sdk/lib"/lib)
    files = {str(f.relative_to(SDK)):digest(f) for f in sorted(SDK.rglob("*")) if f.is_file()}
    (B/"files.json").write_text(json.dumps(files,indent=2))
    print(json.dumps(dict(build_id=identity(spec),configuration=spec, files=len(files),
                          inventory=digest(B/"files.json"),evidence={name:digest(B/name) for name in
                          ["usd/identity.cpp","usd/sceneIndexPluginRegistry.cpp","usd/compile_commands.json",
                           "usd/CMakeCache.txt","mx/CMakeCache.txt","mx/compile_commands.json","deps"]}),indent=2))
