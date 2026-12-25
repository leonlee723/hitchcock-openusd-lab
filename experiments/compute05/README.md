# Phase 0.5 本机重放

Ubuntu 22.04 x86_64，仓库根，可信本机研究数据。先准备与 [0.4](../compute04/README.md) 相同的锁定工作区，包括 .lab/src、.lab/build 下的 OSD 和 TBB、.lab/studio-deps、.lab/h、.lab/compute04 的独立 MaterialX 候选、.venv 和 .lab/p1。依赖历史项目 job.snZrT0B7 R0/R1、author.2okgbZBY R2 和发行副本 .lab/h/release.T2sEL9k6。无这些本地证据不能声称还原旧发布。不要创建同名替代索引。脚本不需要全局 pip、网络或模型。用独立干净的 .lab/compute05 构建，保留旧证据目录供核验，不要删除项目。不要用 Python -O 或注入用户 pxr。

## 构建及验证

```bash
set -euo pipefail
x=experiments/compute05
w=.lab/compute05
p=.lab/p1/envs/core/bin/python
mkdir -p "$w"
sha256sum -c reports/phase-0-4/{checksums.sha256,native.sha256} environments/sources.sha256
sha256sum -c reports/phase-0-5/source.sha256
bash scripts/unified/worker.sh probe
JOBS=14 bash "$x/build.sh"
bash "$x/probes.sh"
bash "$x/link.sh"
"$p" -B "$x/identity.py"
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider tests/test_compute05.py
```

build.sh 复用 0.2 的两项 overlay、clang-14、C++17 和原生依赖，安装到独立前缀。另有 [候选兼容修复](cache-view.cmake)。保留官方 PXR_BUILD_TESTS=OFF，probes.sh 在独立 CMake 工程直接编译官方七份测试，拷贝各自 testenv 并比较重编译的规范图。未执行全套上游测试。build/compile_commands.json、lab/compile_commands.json 和 ninja -C 对应目录 -t commands 可查构建命令。按 [锁](candidate.lock.json) 校验原始头和修复后的头，sdk-files.json 第一次生成，后续只读核对。变化时需用独立工作区复查。

## 运行与读图

```bash
log=$(mktemp "$w/vertical.XXXXXXXX")
"$p" -B "$x/run.py" | tee "$log"
job=$(head -1 "$log")
"$p" -B "$x/trace_report.py" "$job"
"$p" -B "$x/bench.py" "$job"
bash "$x/viewport.sh" "${job##*/}"
for i in 1 2 3; do "$p" -B "$x/coexist.py" "$job" 0 "$i"; done
for n in 1 2; do "$p" -B "$x/coexist.py" "$job" "$n" 1; done
bash "$x/recheck.sh"
```

- run.py 每次创建新的 run.XXXXXXXX。正式 worker 只读历史输入，普通 C++ 同核、候选插件和官方数据源各在独立子进程。原 SDK 写 S0/S2/S3.usdc。检查 manifest.json、checked.jsonl、negative.json、graph-*/call.out、graph-trace/trace.json 和 network.dot。异常保留任务目录，无最终清单不得交付。进程退出非零表示验收未完成，负测内部校验预期失败。
- bench.py 仅运行一次于该目录。三个独立 trial 轮换次序。Python 用受限本地 ctypes 调用复制两个 Far 结果，同时保留独立解析 oracle。timing.jsonl 和 bench.json 分开冷启动与热样本。追踪不在计时进程，原子诊断仍在。结果不可外推到多帧 Solver。
- GUI 需要真实 NVIDIA 图形会话，关闭编译和其他实验。viewport.sh 对固定发布副本临时装配隔离 app 目录，仅向任务下的 view.* 写图。coexist.py 使用旧 GUI 自动验证，另建托管项目，采样期间保留原 Gateway 和 Qt 超时。新 trial 参数只用数字。recheck.sh 汇总独立回归，发现失败仍跑其余项。不会更改正式 native lock 或旧任务。
- 先按 [交付清单](../../reports/phase-0-5/delivery) 和 checksums.sha256 验源码与证据，再在原机按 local-files.json 核大文件。pid、路径、计时、包内绝对路径、原生二进制和匿名层标识可能跨运行变化，比较语义和独立输入来源。不要复用历史任务 ID 写入结果。
