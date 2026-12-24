"""Linux native SDK contract. No Qt import or runtime registry side effects."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import sysconfig

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = json.loads((ROOT / "runtimes/runtime_manifest.yaml").read_text())
LOCK = json.loads((ROOT / REGISTRY["sdk_lock"]).read_text())["sdk"]
SDK = ROOT / ("sdk" if (ROOT / "runtimes/python").is_dir() else LOCK["prefix"])
IDENTITY = hashlib.sha256(json.dumps(LOCK, sort_keys=True).encode()).hexdigest()
BUILD_ID = f"usd-{LOCK['tag']}-{IDENTITY[:16]}"


def runtime(name: str) -> dict:
    spec = REGISTRY["runtimes"][name]
    if spec.get("sdk") != "sdk" or not spec["requires_usd"]:
        raise ValueError(f"{name} is not an SDK process")
    key = "package_executable" if (ROOT / "runtimes/python").is_dir() else "executable"
    return dict(id=name, build_id=BUILD_ID, launcher=str(ROOT / spec["launcher"]),
                executable=str(ROOT / spec[key]), sdk=str(SDK), soabi=LOCK["soabi"])


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            sha.update(chunk)
    return sha.hexdigest()


def check(ok, reason: str) -> None:
    if not ok:
        raise RuntimeError(f"USD SDK: {reason}")


def validate(prefix: Path, expected: str = BUILD_ID) -> dict:
    manifest = json.loads((prefix / "usd-sdk-manifest.json").read_text())
    check(manifest["build_id"] == expected == BUILD_ID, "wrong build ID")
    check(manifest["configuration"] == LOCK, "version/configuration mismatch")
    check(sysconfig.get_config_var("SOABI") == LOCK["soabi"] and
          sys.version.split()[0] == LOCK["python"], "wrong Python ABI")
    check({"plugin/usd/hdStorm.so", "plugin/usd/hdStorm/resources/plugInfo.json",
           "lib/libusd_usd.so", "lib/libtbb.so.12", LOCK["python_path"] + "/pxr/Usd/_usd.so"}
          <= manifest["essential"].keys(), "incomplete manifest")
    for path, sha in manifest["essential"].items():
        file = prefix / path
        check(file.is_file() and file.resolve().is_relative_to(prefix.resolve()), f"missing or foreign {path}")
        check(digest(file) == sha, f"wrong binary or plugin {path}")
    return manifest


def probe() -> dict:
    validate(SDK)
    check(not any((d.metadata.get("Name") or "").lower().replace("_", "-") == "usd-core"
                  for d in importlib.metadata.distributions()), "external usd-core wheel")
    from pxr import Usd, Sdf, Tf, Plug, UsdGeom, UsdImagingGL
    import pxr
    from pxr.Usd import _usd
    check(list(Usd.GetVersion()) == LOCK["api"], "wrong USD version")
    paths = [Path(p).resolve() for p in [*pxr.__path__, Usd.__file__, _usd.__file__]]
    check(all(p.is_relative_to(SDK) for p in paths), "foreign pxr")
    plugins = {}
    for name in ("ar", "sdf", "usd", "usdGeom", "hdStorm"):
        plug = Plug.Registry().GetPluginWithName(name)
        check(plug and Path(plug.path).resolve().is_relative_to(SDK), f"missing/foreign {name}")
        plugins[name] = plug.path
    check(LOCK["delegate"] in UsdImagingGL.Engine.GetRendererPlugins(), "Storm unavailable")
    maps = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines()
                   if "/" in line and Path(line.split()[-1]).name.startswith(
                       ("libusd_", "libtbb.", "libosd", "libpython", "libQt", "libpyside", "libshiboken", "libembree", "libOpenImageIO", "PySide", "Shiboken", "libopendcc_core", "hdStorm.so", "libGLX_nvidia", "libnvidia-glcore", "libqxcb.so"))})
    usd = [p for p in maps if Path(p).name.startswith(("libusd_", "libtbb.", "libosd"))
           and Path(p).name not in ("libusd_ipc_serialization.so", "libusd_live_share.so",
                                    "libusd_fallback_proxy.so", "libusd_fallback_proxy_utils.so")]
    check(any(Path(p).name == "libusd_usd.so" for p in usd) and
          any(Path(p).name.startswith("libtbb.so.12") for p in usd) and
          all(Path(p).resolve().is_relative_to(SDK) for p in usd), f"foreign dependency {usd}")
    check_native(maps, False)
    import ctypes
    tbb = ctypes.CDLL("libtbb.so.12")
    tbb.TBB_runtime_version.restype = ctypes.c_char_p
    return dict(tbb=tbb.TBB_runtime_version().decode(), interface=tbb.TBB_runtime_interface_version(),
                executable=str(Path("/proc/self/exe").resolve()), build_id=BUILD_ID, python=sys.executable, python_version=sys.version, soabi=LOCK["soabi"],
                version=Usd.GetVersion(), paths=list(map(str, paths)), plugins=plugins, maps=maps)


def check_native(maps: list[str], studio: bool) -> None:
    packaged = SDK == ROOT / "sdk"
    base = SDK.parent
    qt = base / "qt/6.8.3/gcc_64"
    modules = base / ("packages" if packaged else "runtime")
    required = {
        "libtbb.so.12": SDK / "lib",
        "libpython3.12.so": base / ("lib" if packaged else "py/cpython-3.12.16-linux-x86_64-gnu/lib"),
    }
    if studio:
        required.update({
            "libembree3.so": base / ("lib" if packaged else "extra/lib"),
            "libOpenImageIO.so.2.2": base / ("lib" if packaged else "image/lib"),
            "libpyside6.": modules / "PySide6",
            "libshiboken6.": modules / "shiboken6",
            "libqxcb.so": (base / "plugins/qt" if packaged else qt / "plugins") / "platforms",
            **{"libQt6" + name + ".so": (base if packaged else qt) / "lib"
               for name in ("Core", "Gui", "Widgets", "OpenGL", "OpenGLWidgets")},
        })
    files = {Path(p).resolve() for p in maps}
    for file in files:
        name = file.name
        for family, abi in (("libtbb.so", "libtbb.so.12"), ("libpython", "libpython3.12."),
                            ("libQt", "libQt6"), ("libpyside", "libpyside6."),
                            ("libshiboken", "libshiboken6."), ("libembree", "libembree3.so")):
            if name.startswith(family):
                check(name.startswith(abi), f"wrong ABI {file}")
        if name.startswith("libQt6"):
            check(file.parent == (base if packaged else qt) / "lib", f"foreign Qt {file}")
    for library, directory in required.items():
        matches = [p for p in files if p.name.startswith(library)]
        check(len(matches) == 1 and matches[0].parent == directory, f"missing or foreign {library}: {matches}")
