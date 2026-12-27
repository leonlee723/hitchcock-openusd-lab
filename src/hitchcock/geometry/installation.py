"""Fixed Linux CPU job registered alongside the SDK worker. No implicit build."""

import json
from pathlib import Path
import sys
import sysconfig

from ..sdk_identity import ROOT, BUILD_ID, LOCK, digest
from .runtime import NUMPY_SHA256

NAME = "geometry-native-cpu"
SPEC = dict(kind="native_job", requires_usd=False, launcher="scripts/geometry/probe.sh",
            prepare="scripts/geometry/prepare.sh", lock="runtimes/geometry-native.lock.json",
            executable=".lab/geometry-runtime/v1/geometry07", timeout_ms=30000)
REGISTRY = "runtimes/runtime_manifest.yaml"
LINKS = {"libosdCPU.so.3.6.1": "sdk/lib/libosdCPU.so.3.6.1",
         "libembree3.so.3": "extra/lib/libembree3.so.3.13.5",
         "libtbb.so.12": "sdk/lib/libtbb.so.12.12"}


def ensure(ok, reason="NATIVE_IDENTITY"):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    ensure(len(dict(pairs)) == len(pairs), "DUPLICATE_PROVIDER")
    return dict(pairs)


def registry(data):
    obj = json.loads(data, object_pairs_hook=unique)
    ensure(obj["schema_version"] == 2 and obj["sdk_lock"] == "runtimes/native-deps.lock.yaml")
    runtimes = obj["runtimes"]
    ensure(all(k == NAME or v.get("kind") != "native_job" for k, v in runtimes.items()))
    if NAME not in runtimes:
        return None
    ensure(runtimes[NAME] == SPEC)
    return runtimes[NAME]


def checked(path, expected):
    ensure(path.resolve() == path and path.is_file() and digest(path) == expected,
           f"NATIVE_IDENTITY {path.name}")


def contract():
    ensure(registry((ROOT / REGISTRY).read_bytes()), "NOT_PREPARED")
    path = ROOT / SPEC["lock"]
    ensure(path.resolve() == path)
    pins = json.loads(path.read_bytes(), object_pairs_hook=unique)
    ensure(pins["version"] == 1 and pins["sdk"] == BUILD_ID)
    for name, want in pins["local"].items():
        if name.startswith(("src/", "runtimes/")) or name.endswith("usd-sdk-manifest.json"):
            checked(ROOT / name, want)
    history = json.loads((ROOT / "src/hitchcock/geometry/native/lock.json").read_bytes())
    return pins, dict(version=1, provider=NAME, sdk=BUILD_ID, abi=LOCK["soabi"],
                      lock=digest(path), registry=digest(ROOT / REGISTRY), numpy=NUMPY_SHA256,
                      executable=history[".lab/geometry07/geometry07"],
                      libraries={k: history[".lab/h/" + v.removesuffix(".12")
                                  if k == "libtbb.so.12" else ".lab/h/" + v]
                                 for k, v in LINKS.items()})


def libraries(record):
    paths = {k: ROOT / ".lab/h" / v for k, v in LINKS.items()}
    for k, file in paths.items():
        checked(file, record["libraries"][k])
        ensure((file.parent / k).resolve() == file)
    for alias, key in (("libembree3.so", "libembree3.so.3"), ("libosdCPU.so", "libosdCPU.so.3.6.1")):
        ensure((paths[key].parent / alias).resolve() == paths[key])
    return paths


def installed():
    binary = ROOT / SPEC["executable"]
    ensure(binary.is_file(), "NOT_PREPARED: bash scripts/geometry/prepare.sh")
    pins, record = contract()
    checked(binary, record["executable"])
    ensure(sysconfig.get_config_var("SOABI") == record["abi"])
    ensure(sys.version.split()[0] in ("3.12.12", LOCK["python"]))
    manifest = binary.with_name("identity.json")
    ensure(manifest.is_file() and manifest.resolve() == manifest
           and json.loads(manifest.read_bytes(), object_pairs_hook=unique) == record)
    lib = binary.with_name("lib")
    paths = libraries(record)
    ensure(lib.resolve() == lib and set(lib.iterdir()) == {lib / k for k in paths})
    for k, target in paths.items():
        ensure((lib / k).resolve() == target)
    return binary, paths, dict(LD_LIBRARY_PATH=str(lib), LC_ALL="C")
