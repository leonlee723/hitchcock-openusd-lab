# Phase 00 学习笔记 · 环境证据的边界

2026-12-17。以下两组在仓库根目录分别以 bash -x 执行，输出见 [本机日志](../../reports/phase00/audit.log)。重新运行时进程、时间、路径和资源占用会变化。

- 混合显卡下，nvidia-smi 能枚举独显，GLX 客户端仍可能选中核显。本次两次 glxinfo -B 分别显示 Intel 和 NVIDIA。PRIME 变量只对该进程生效。后续需记录渲染进程的实际设备并观看输出。
- nvidia-smi 的 CUDA 字段不能确定构建所用工具链。核对 nvcc、软链接和最终动态库。本机默认 12.8，另有 13.0。
- Python 扩展须与解释器 ABI 和依赖库匹配。头文件与共享库存在只能支持选型。find_spec 仅检查模块发现，不能证明导入或插件可用。后续核对解释器、模块路径、CMakeCache、ldd 和实际调用。
- cgroup 根目录文件缺失，改查当前作用域。未测上级资源限制。Git HEAD 缺失源于没有提交。元数据查询的 releases/latest 返回 404，改查 releases 列表确认预发布标识。这些是环境和查询问题，未发生模型任务错误。
- 本轮没有使用 OpenUSD API。正式基线封存后，每个新调用需补充原理、对应版本源码位置、最小可运行示例、预期与实测、失败及回归命令。

## 本机命令

```bash
export LC_ALL=C
date -Is
git status --short --branch --untracked-files=all
git diff --stat
git rev-parse --verify HEAD
sha256sum *.md
cat /etc/os-release
uname -srm
getconf GNU_LIBC_VERSION
lscpu | grep -E 'Architecture|CPU\(s\)|Model name|Thread|Core|Socket'
nproc
free -h
cat /sys/fs/cgroup/{cpu.max,memory.max}
df -h . /tmp
for t in python3 python3.12 uv pytest cmake ninja gcc g++ clang gdb git ffmpeg ffprobe nvcc codex code pkg-config; do
  if command -v "$t"; then "$t" --version 2>&1 | head -n 2; else echo "absent on PATH: $t"; fi
done
ffmpeg -version | head -n 2
ffmpeg -hide_banner -encoders | grep -Ei '264|265|nvenc|aac|av1|prores'
nvidia-smi
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free,compute_cap --format=csv
lspci | grep -Ei 'VGA|3D controller|Display controller'
echo "session=${XDG_SESSION_TYPE-unset} DISPLAY=${DISPLAY-unset} WAYLAND=${WAYLAND_DISPLAY-unset}"
for t in glxinfo vulkaninfo usdcat usdview usdchecker usdrecord ovrtx ovstage cycles; do command -v "$t" || echo "absent on PATH: $t"; done
if command -v glxinfo; then glxinfo -B; __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia glxinfo -B; fi
if command -v vulkaninfo; then vulkaninfo --summary | grep -E 'apiVersion|deviceName|driverInfo'; fi
for v in PATH PYTHONPATH PXR_PLUGINPATH_NAME LD_LIBRARY_PATH CUDA_HOME VIRTUAL_ENV CONDA_PREFIX; do printf '%s=%s\n' "$v" "${!v-unset}"; done
python3 -B - <<'PY'
import sys,sysconfig,importlib.metadata as m,importlib.util as u
print(sys.executable,sysconfig.get_config_var('SOABI'))
for n in 'pxr ovrtx ovstage warp'.split(): print(n,u.find_spec(n))
for n in 'usd-core types-usd ovrtx ovstage pytest numpy scipy trimesh warp-lang PySide6 PySide2 PyOpenGL MaterialX'.split():
 try: print(n,m.version(n))
 except m.PackageNotFoundError: print(n,'no metadata')
PY
dpkg-query -W -f='${Package} ${Version} ${Status}\n' 'libtbb*' 'libboost-dev' 'libgl-dev' 'libegl-dev' 'libx11-dev' 'libvulkan*' 'python3*-dev' '*openusd*' '*opensubdiv*' '*optix*' 'nvidia-cuda-toolkit' 'libosd*' 'libmaterialx*'
ldconfig -p | grep -Ei 'lib(usd|hdStorm|cycles|tbb|vulkan|GLX|EGL|cuda|nvoptix)'
find /usr/local /opt -maxdepth 5 \( -iname '*usd*' -o -iname '*cuda*' -o -iname '*optix*' -o -iname '*cycles*' \) -print | head -n 50
date -Is
export LC_ALL=C
readlink -f /usr/local/cuda
nvcc --version
/usr/local/cuda-13/bin/nvcc --version
/usr/bin/python3 --version
python3 -B -c 'import sysconfig as s,pathlib as p;print([(str(f),f.exists()) for f in (p.Path(s.get_path("include"))/"Python.h",p.Path(s.get_config_var("LIBDIR"))/s.get_config_var("LDLIBRARY"))])'
find /usr/local /opt "$HOME/.local" -maxdepth 6 \( -name usdcat -o -name pxr -o -name optix.h -o -name 'libhdCycles*' -o -name 'libusd*' -o -name ninja \) -print
stat -fc %T /sys/fs/cgroup
grep -E 'Cpus_allowed_list|Mems_allowed_list' /proc/self/status
for f in /sys/fs/cgroup"$(awk -F: '$1=="0"{print $3}' /proc/self/cgroup)"/{cpu.max,memory.max}; do if test -f "$f"; then cat "$f"; fi; done
ls /usr/share/vulkan/icd.d/
date -Is
```

## 公开构建元数据命令

见 [上游日志](../../reports/phase00/upstream.log)。首次查询的失败也保留。动态分支和索引结果会变，以日志内 SHA 和日期为准。

```bash
export LC_ALL=C
date -Is
for p in PixarAnimationStudios/OpenUSD/commits/v26.11.1 blender/cycles/commits/main NVIDIA-Omniverse/ovrtx/releases/latest NVIDIA-Omniverse/ovstage/releases/latest; do
curl --max-time 10 -fsSL "https://api.github.com/repos/$p" | python3 -Bc 'import json,sys;x=json.load(sys.stdin);print(x.get("sha"),x.get("tag_name"),x.get("published_at") or x["commit"]["committer"]["date"])'
done
for p in ovrtx ovstage; do
curl --max-time 10 -fsSL "https://pypi.org/pypi/$p/json" | python3 -Bc 'import json,sys;x=json.load(sys.stdin);print(x["info"]["version"],x["info"]["requires_python"],x["info"]["requires_dist"],[(u["filename"],u["upload_time"]) for u in x["urls"] if "x86_64" in u["filename"] or u["filename"].endswith("tar.gz")][:4])'
done
date -Is
export LC_ALL=C
date -Is
for p in ovrtx ovstage; do
curl -fsSL --max-time 12 "https://api.github.com/repos/NVIDIA-Omniverse/$p/releases?per_page=2" | python3 -Bc 'import sys,json;print([(v["tag_name"],v["prerelease"],v["published_at"]) for v in json.load(sys.stdin)])'
done
for p in PixarAnimationStudios/OpenUSD/96c1989167d2aaab5bd34627f32a321a6b79866b/{CMakeLists.txt,cmake/defaults/Options.cmake} blender/cycles/21981b16bd43ffe5012c689155d9c470d7ab811c/{BUILDING.md,CMakeLists.txt} NVIDIA-Omniverse/ovrtx/main/README.md; do
curl -fsSL --max-time 12 "https://raw.githubusercontent.com/$p" | grep -Ei 'cmake_minimum_required|PXR_BUILD_(EXEC|USD_IMAGING|IMAGING|USDVIEW)|PXR_ENABLE_PYTHON_SUPPORT|USD version|WITH_CYCLES_HYDRA|driver version|linux.*[0-9]{3}\.|glibc|ovstage.*0\.4|Ubuntu|WITH_HYDRA'
done
date -Is
```
