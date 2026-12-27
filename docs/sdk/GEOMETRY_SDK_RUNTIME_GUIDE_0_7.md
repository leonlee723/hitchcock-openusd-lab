# Geometry 0.7 正式研发路径

在已有受控依赖的主仓库运行。需要本机 .venv、Git 主工作区的 .lab/studio-deps、SDK、许可、归档和已登记的 Python。没有网络安装步骤。缺件时核对 runtimes/geometry-native.lock.json 与缓存来源，保留错误并停止。不要修改锁或复制其他树的 ELF。

```bash
set -eu
R=$(git rev-parse --show-toplevel)
cd "$R"
bash scripts/geometry/prepare.sh
bash scripts/geometry/probe.sh
bash scripts/unified/worker.sh probe
PYTHONPATH="$PWD/src:$PWD/.lab/h/runtime" OPENBLAS_NUM_THREADS=1 \
  .venv/bin/python -B experiments/geometry07/native.py
```

准备命令只在全新目录编译。第二次运行会检查已有安装并再次探测。probe 输出 READY、SDK、编译器、ELF、实际库映射及三个计算结果。NOT_PREPARED 表示应显式准备，NATIVE_IDENTITY 或不完整输出应先隔离排查，在新的工作树重建。单独使用的运行时无需任何历史试验目录。

## 新工作树与完整 QA

以下命令在主工作区执行，要求本地桌面、0.6R.1 的 CPU 主机、Genesis 环境和旧的只读对照数据。GOLDEN 应指向归档中的 golden.npz，测试只取该数据并核验 SHA。主工作树和独立工作树的源码应来自同一个已审核提交。

```bash
cd "$R"
C=$(mktemp -d "$R/.lab/phase07-closeout.XXXXXXXX")
W=$C/hardening
git worktree add --detach "$W" HEAD
D=$W/experiments/geometry07_closeout
bash "$D/prepare" "$W"
(cd "$W" && bash scripts/geometry/prepare.sh && bash scripts/geometry/probe.sh)
cp "$GOLDEN" "$C/golden.npz"
bash "$D/replay.sh" "$C" hard
```

replay.sh 会生成全新数据并记录每条命令。hard2 是保留初次编排失败后使用的独立标签。merge 使用同一 lab 下全新的 merge-review，main 使用主工作树。该脚本不管理分支合并、标签或推送。原 managed 测试需要特定目录名，因此脚本另建同一提交的 detached 树。原始 Blender Lab 9 项只读核对，不计入 409+16。

## 单独运行直接调用与桌面

在上面的新工作树完成准备后使用新的名称。直接调用重放两个 profile、取消、拒绝、撤销与重做。UI 驱动调用正式 managed_world 入口，使用真实 Qt 桌面。另建同轴项目做独立镜像并检查 USD。

```bash
cd "$W"
mkdir "$C"/{home,tmp,logs}
cp "$D"/{run,window,direct} "$C/"
export CACHE="$R" CLOSEOUT="$C" PYTHONDONTWRITEBYTECODE=1
name=soloY
task=$(bash experiments/render06r/sdk.sh "$C" scripts/opendcc/managed_world.py provision "$name" Y)
.venv/bin/python -B experiments/geometry07/session.py "$name" "$task"
bash experiments/render06r/sdk.sh "$C" experiments/geometry07/verify.py "$W/.lab/$name" "$task"
bash "$C/window" "$W" soloUI Y full
bash "$C/direct" "$W" soloUI Y
bash experiments/render06r/sdk.sh "$C" experiments/geometry07/verify.py "$W/.lab/soloUI" \
  "$(cat "$C/logs/soloUI.task")" "$(cat "$C/logs/soloUI.direct")"
```

仅允许 synthetic profile。不要复用旧审批。切换 Z 时同时更换实验名和 axis。详见[运行时结构](../architecture/GEOMETRY_RUNTIME_CLOSEOUT_0_7.md)。
