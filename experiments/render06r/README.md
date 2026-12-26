# Phase 0.6R 实验入口

本次工作目录为 `.lab/phase06r.rVv6mGQU`，仅供复查。先看 [报告](../../reports/PHASE_0_6R_REPORT.md) 和 [限制](limits.json)。依赖为本机已有的 managed CPython、uv、Ninja、正式 SDK、release、源码树、四期历史工件、NVIDIA GL 桌面和 CUDA 12.8。主运行时没有注册候选。原始输入不可重命名或覆写。

## 离线核对

从仓库根执行。后两项需要保留本机实验目录。锁定 Python 为 3.12.16。

```bash
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
x=$PWD/experiments/render06r
w=$PWD/.lab/phase06r.rVv6mGQU
sha256sum --quiet -c reports/phase-0-6r/checksums.sha256
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider tests/test_render06r.py
"$p" -B "$x/history.py"
"$p" -B "$x/check.py"
```

## 新目录重放

[replay.sh](replay.sh) 汇总本轮分步成功命令，限已有对应资源和网络授权的本机。只接受空目录。不要在本次目录再跑。新一轮会联网下载代码依赖、构建、占用前台图形窗口和 GPU。保留 40 GiB，启动前要求至少 120 GiB 可用，实验限 80 GiB、20 GiB RAM、8 GiB VRAM、编译并发 4，GPU 串行。独立预算监控仍需操作者留意系统 RAM 和磁盘，未使用 cgroup 硬限额。

```bash
w=$(mktemp -d "$PWD/.lab/phase06r.XXXXXXXX")
bash experiments/render06r/replay.sh "$w"
```

- 实测过程包含配置失败、诊断和修复。重放直接选修复后参数，不再故意重现长时间冷编译超时。按 commit 稀疏获取，排除 examples、web 和自动子模块。依赖选取见 [deps.sh](deps.sh)，LFS 实体核对 [13 项摘要](locks/libs.sha256)。
- [build.sh](build.sh) 使用 SDK 只读前缀。主机程序按 C++17 构建，Cycles 为 C++20。Refine 主机仅增加 complexity 1.3。编译产物随绝对目录、工具链变化，必须重新登记实际摘要。CUDA 本地缓存键来自上游日志的源和 flags，若键有变化须重新核对，不能重命名旧 cubin。OptiX 不在成功路径。
- [restore.sh](restore.sh) 采用源码版 wheel 和离线哈希锁，继承 0.6A.1 launch.run 的独占锁、600 秒与显存检查。guard.py 从已审守卫移植，增加任务级缓存、动态相机入口和路径复核。旧环境只作输入。forced single sample 只用于 noMSAA 的诊断对照。
- [imports.py](imports.py) 在真实项目上下文核验后复制，validate.py 对实时轨迹独立 bake。fixtures.py 的 S0/S2 使用六级细分公式。light.py 只添加光照意见。矩阵使用同一组 source closure，未向原始资产写回。
- [worker.py](worker.py) 启动独立 C++ host。[trace.py](trace.py) 对真实完成标记和内容复核，[metrics.py](metrics.py) 读取原始数组并重建对照图。请逐项查看 trace、analysis、回归 commands、GUI 日志，批处理会保留失败，脚本结束本身不能证明验收通过。index.py 为本次交付收录工具，不能用于更新冻结证据。
- 首次实验分步执行。最终串联脚本通过 bash 语法检查，未在第二个目录完整再建。报告中绝对路径、编译日志、原生映射用于本机审计，场景引用采用相对路径。
