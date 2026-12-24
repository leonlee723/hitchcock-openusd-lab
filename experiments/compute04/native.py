"""Summarize actual mappings, toolchain inputs and component paths after experiments."""
import json
from pathlib import Path
import re
import subprocess
import sys
from identity import ROOT, W, SDK, digest

H = ROOT/".lab/h"
D = ROOT/".lab/studio-deps"
BASE = H/"sdk"
NINJA = ROOT/".venv/bin/ninja"


def short(path: Path) -> str:
    return str(path).removeprefix(str(ROOT)+"/")


def paths(log: Path) -> list[Path]:
    result = set()
    for row in log.read_text().splitlines():
        parts = row.split(maxsplit=5)
        if len(parts)==6 and parts[5].startswith("/") and ".so" in parts[5]:
            result.add(Path(parts[5]).resolve())
    return sorted(result)


def inspect(log: Path, mode: str) -> list[str]:
    sdk = SDK if mode in ("candidate","feature") else BASE
    libraries = paths(log)
    names = [p.name for p in libraries]
    assert len(names)==len(set(names)), log
    for p in libraries:
        if mode=="host" and p in {H/"host/lib/libusd_ipc_serialization.so", H/"host/lib/libusd_live_share.so",
                                  H/"host/plugin/usd/libusd_fallback_proxy.so"}:
            continue
        if p.name.startswith(("libusd_", "libosd","libtbb","libMaterialX")) or "/pxr/" in str(p) or p.name=="hdStorm.so":
            assert p.is_relative_to(sdk),p
        if mode not in ("candidate","feature"):
            assert not p.is_relative_to(SDK),p
        else:
            assert not p.is_relative_to(BASE) and not p.is_relative_to(H/"host"),p
    if mode in ("preview","candidate","host"):
        assert {"libtbb.so.12.12","libusd_usd.so","libosdCPU.so.3.6.1"}<=set(names)
    if mode in ("preview","candidate"):
        assert "hdStorm.so" in names and "_usd.so" in names
        assert ("libMaterialXCore.so.1.39.5" in names)==(mode=="candidate")
        if mode=="candidate":
            assert {"libusd_usdMtlx.so","libusd_hdMtlx.so","libMaterialXGenGlsl.so.1.39.5"}<=set(names)
    if mode=="host":
        assert {"libopendcc_core.so","libembree3.so.3.13.5","libQt6Core.so.6.8.3"}<=set(names)
    if mode=="geometry":
        assert "libosdCPU.so.3.6.1" in names
        assert not any(n.startswith(("libQt","libusd","libopendcc","libtbb","libpython")) for n in names)
    if mode=="mx":
        assert len([n for n in names if n.startswith("PyMaterialX")])==2
        assert not any(n.startswith(("libusd","libopendcc","libQt")) for n in names)
    return [short(p) for p in libraries]


def elf(path: Path) -> dict:
    text = subprocess.check_output(["readelf","-d","-n",path],env={"PATH":"/usr/bin:/bin"},text=True)
    return dict(sha256=digest(path), build_id=re.findall(r"Build ID: (\w+)",text),
                needed=re.findall(r"Shared library: \[(.*?)\]",text))


def host() -> dict:
    build = H/"build-host"
    src = [r["file"] for r in json.loads((build/"compile_commands.json").read_text())]
    counts = {k:sum("/"+k+"/" in s or s.endswith("/"+k+".cpp") for s in src) for k in
              ("topology_cache","half_edge_cache","point_cloud_bvh","mesh_bvh","selection_list",
               "common_cmds","common_tools","sculpt_tool","bezier_tool","paint_primvar_tool",
               "texture_paint","point_instancer_tool","uv_editor","material_editor")}
    return dict(counts=counts,packages=sorted(p.name for p in (H/"host/packages").iterdir()),
                cache=[s for s in (build/"CMakeCache.txt").read_text().splitlines()
                       if s.startswith("DCC_") and ":BOOL=" in s],
                compile_sha256=digest(build/"compile_commands.json"))


def audit(folder: Path, feature: bool) -> dict:
    modes = {"geometry":W/"geometry.maps","host":W/"host.maps","mx":folder/"mx.maps"}
    for kind in (["preview","candidate"] if feature else ["preview"]):
        for color in (("red","blue","flat") if kind=="candidate" else ("red","blue")):
            modes[kind+"-"+color] = folder/(kind+"-"+color+".maps")
    mapped = {k:inspect(p,k.split("-")[0]) for k,p in modes.items()}
    build = W/"build"
    deps = subprocess.check_output([NINJA,"-C",build,"-t","deps"],text=True)
    headers = [D/"src/igl/include/igl"/n for n in ("boundary_loop.h","per_face_normals.h")]
    headers += [D/"root/usr/include/eigen3/Eigen/Core",BASE/"include/opensubdiv/far/topologyDescriptor.h"]
    assert all(str(p) in deps for p in headers)
    assert not re.search(r"/igl/(copyleft|restricted)/",deps)
    licenses = [D/"src/igl/LICENSE.MPL2", D/"root/usr/share/doc/libeigen3-dev/copyright",
                H/"embree/LICENSE.txt", H/"embree/third-party-programs.txt",H/"embree/third-party-programs-TBB.txt",
                ROOT/".lab/src/osd/LICENSE.txt", ROOT/".lab/src/osd/NOTICE.txt",W/"materialx-1.39.5/LICENSE",
                ROOT/".lab/src/tbb/LICENSE.txt", W/"xt/usr/share/doc/libxt-dev/copyright",
                W/"materialx-1.39.5/THIRD-PARTY.md",W/"mxpython/materialx-1.39.5.dist-info/licenses/LICENSE"]
    archives = [H/"embree.tar.gz",D/"archives/libeigen3-dev_3.4.0-2ubuntu2_all.deb",
                D/"archives/igl.tar.gz",ROOT/".lab/osd.tar.gz",W/"xt.deb"]
    for p,l in zip(archives,["runtimes/qt6.sha256","runtimes/studio-jammy.sha256","runtimes/studio-sources.lock",
                            "environments/sources.sha256","experiments/compute04/candidate.sh"]):
        assert digest(p) in (ROOT/l).read_text(),p
    binaries = {W/"install/bin/geometry", W/"install/bin/host-query"}
    for group in mapped.values():
        binaries.update(ROOT/n for n in group if Path(n).name.startswith(
            ("libusd_usd.","libusd_sdf.","libusd_usdMtlx.","libosdCPU","libembree","libtbb.",
             "libopendcc_core","libMaterialX","PyMaterialX","hdStorm.","_usd.")))
    return dict(host=host(), inputs={short(p):digest(p) for p in headers+archives+licenses},
                compile=json.loads((build/"compile_commands.json").read_text()),
                link=subprocess.check_output([NINJA,"-C",build,"-t","commands"],text=True).splitlines(),
                elf={short(p):elf(p) for p in sorted(binaries)},maps=mapped)


if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),"--feature" in sys.argv),indent=2))
