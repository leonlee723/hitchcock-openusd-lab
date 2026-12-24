# Phase 0.4 可复现实验

在仓库根、已构建的 0.3 研发环境执行。实验依赖 .lab/h、.lab/studio-deps、.lab/src、.lab/build、.venv、.lab/p1 及固定发行副本。未提供系统安装器。脚本仅接收可信本机实验数据，不接受 Agent 请求。保留断言，不要启用 Python -O。关闭并行重编后再测原 GUI 的固定时限。

## 只读复查

```bash
x=experiments/compute04
w=.lab/compute04
py=.lab/p1/envs/core/bin/python
r=.lab/h/release.T2sEL9k6
"$py" -B scripts/opendcc/catalog.py ../hitchcock-blender-lab --check
"$py" -B "$x/audit.py" --check
sha256sum -c reports/phase-0-4/native.sha256 reports/phase-0-3/{source.sha256,packages.sha256,hashes}
bash scripts/unified/worker.sh probe
.venv/bin/python -B scripts/opendcc/verify-native.py
.venv/bin/python -B scripts/unified/native_audit.py "$r/stage"
.venv/bin/python -B scripts/unified/audit.py "$r"
bash "$x/python.sh" author.2okgbZBY 2
printf '%s' '{"request_id":"check","workspace":"author.2okgbZBY","version":"2","capability_id":"author.history","parameters":{"revision":2}}' |
  env -i HOME="$(mktemp -d)" PATH=/usr/bin:/bin HITCHCOCK_DATA="$PWD/.lab" "$r/stage/hitchcock" dcc
env -i PATH=/usr/bin:/bin HOME="$(mktemp -d)" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 bash -c 'cd ../hitchcock-blender-lab && .venv/bin/python -B -m pytest -vv -p no:cacheprovider tests/test_sdk.py::test_{sections,properties,seam,fields,material,compare}'
```

最后一条只重放已审查的数值样例。没有同级仓库时跳过源复查，不能据此更新索引。release audit 依赖原重定位目录仍存在。source.sha256 对两份混合文档核本机工作树版本，单独检出标签时用 [freeze.json](../../reports/phase-0-4/freeze.json) 的 tag 内容摘要。

## CPU、真实项目和 Workbench

```bash
set -eo pipefail
bash "$x/build.sh"
bash "$x/prepare.sh"
bash "$x/timing.sh"
bash scripts/unified/stress.sh 0
log=$(mktemp "$w/pilot.XXXXXXXX")
bash "$x/run.sh" | tee "$log"
job=$(awk '/^Job / {print $2; exit}' "$log")
"$py" -B "$x/repeat.py" "${job##*/}"
bash "$x/viewport.sh" "${job##*/}"
```

build.sh 在独立 build/install 下构建两个 CMake target，更新本机 host.maps、geometry.maps、sdk.json。prepare.sh 如缺本地缓存才从 materialx.lock 所列地址取代码，SHA 一致才解包。每次 run 新建 `.lab/dcc/job.*` 和同名 `.lab/compute04/job.*`，只有新建测试项目的 R1 通过旧 API 发布。几何和材质产物均留在实验目录。控制输入与数值见 [计算草案](../../docs/architecture/COMPUTE_CANDIDATE.md)。viewport.sh 要求同一用户的 X11、GPU 和固定 stage 发行目录。截图位置由 Viewport 行给出。

## 材质及隔离候选

```bash
mat=$(mktemp -d "$w/mat.XXXXXXXX")
bash "$x/material.sh" "$mat"
bash "$x/shade.sh" preview "$mat"
if bash "$x/shade.sh" discovery "$mat"; then exit 1; else test "$?" = 2; fi
"$py" -B "$x/native.py" "$mat"
bash "$x/candidate.sh"
"$py" -B "$x/identity.py"
"$py" -B "$x/compat.py" "${job##*/}"
bash "$x/shade.sh" candidate "$mat"
"$py" -B "$x/native.py" "$mat" --feature
```

先检查 discovery 日志确为格式和定义缺失。candidate.sh 是完整的大型隔离编译，复用冻结 TBB 和 OSD 构建树，缺 Xt 开发头时仅解包指定 Ubuntu 归档。不要与旧主机混合设置 LD_LIBRARY_PATH 或 PYTHONPATH。只有全程通过才可评价实际图消费，查看 red、blue、flat 截图。重试用新 mat 目录并重放生成与基线步骤，避免覆盖失败证据。

## 旧协议与回归

```bash
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
replay=$(mktemp -d "$w/replay.XXXXXXXX")
.venv/bin/python -B scripts/opendcc/replay.py "$replay/records"
bash scripts/unified/slice.sh headless
bash scripts/unified/slice.sh
bash scripts/unified/authoring-slice.sh headless
bash scripts/unified/authoring-slice.sh gui
```

[命令执行记录](../../reports/phase-0-4/gates)按名称、退出码和参数记录本机运行，非可执行 shell。首次失败与修复见[阶段报告](../../reports/PHASE_0_4_REPORT.md)。
