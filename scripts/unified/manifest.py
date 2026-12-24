"""Record the installed SDK and verify the build cache against the native lock."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.sdk_identity import BUILD_ID, IDENTITY, ROOT, SDK, LOCK, check, digest

cache = (SDK.parent / "build-usd/CMakeCache.txt").read_text().splitlines()
values = {line.split(":")[0]: line.split("=",1)[1] for line in cache
          if "=" in line and not line.startswith(("#", "/"))}
for key in ("on", "off"):
    for flag in LOCK[key]:
        check(values["PXR_" + flag] == key.upper(), flag)
for name, value in dict(CMAKE_INSTALL_PREFIX=str(SDK), CMAKE_CXX_FLAGS_RELEASE=LOCK["flags"],
                        PXR_PYTHON_INSTALL_DIR=LOCK["python_path"], TBB_ROOT=str(SDK),
                        Python3_EXECUTABLE=str(ROOT / LOCK["interpreter"])).items():
    check(values[name] == value, name)
for patch, expected in LOCK["patches"].items():
    check(digest(ROOT / patch) == expected, "changed SDK overlay")
files = {str(f.relative_to(SDK)): digest(f) for f in sorted(SDK.rglob("*"))
         if f.is_file() and f.name != "usd-sdk-manifest.json"}
essential = {}
for pattern in ("lib/libusd_usd.so", "lib/libusd_hd.so", "lib/libtbb.so.12",
                "lib/usd/plugInfo.json", "plugin/usd/plugInfo.json", "plugin/usd/*hdStorm*.so",
                "plugin/usd/hdStorm/resources/plugInfo.json", "lib/usd/usdGeom/resources/plugInfo.json",
                LOCK["python_path"] + "/pxr/Usd/_usd*.so"):
    matches = list(SDK.glob(pattern))
    check(len(matches) == 1, pattern)
    path = str(matches[0].relative_to(SDK))
    essential[path] = files[path]
manifest = dict(build_id=BUILD_ID, configuration=LOCK, config_sha256=IDENTITY,
                sources=(ROOT / LOCK["source_lock"]).read_text().splitlines(),
                cache_sha256=digest(SDK.parent / "build-usd/CMakeCache.txt"),
                files=files, essential=essential)
(SDK / "usd-sdk-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(BUILD_ID, len(files), "SDK files")
