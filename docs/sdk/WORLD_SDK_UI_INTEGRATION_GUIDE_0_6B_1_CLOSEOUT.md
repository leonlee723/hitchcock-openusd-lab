# Managed World · 开发与复验

已准备正式 Linux SDK、Host、.venv、NVIDIA X11 的仓库根下，以唯一新目录启动。运行名不可复用。先创建隔离 HOME 和 TMP，保留 XAUTHORITY。不要向命令提供已有项目。

```bash
set -eu
space=demo$(date +%s)
base="$PWD/.lab/$space"
mkdir -m 700 "$base" "$base/home" "$base/tmp"
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
export HOME="$base/home" TMPDIR="$base/tmp" PYTHONDONTWRITEBYTECODE=1
entry=scripts/opendcc/managed_world.py
task=$(bash experiments/render06r/sdk.sh "$base" "$entry" provision "$space" Y)
.venv/bin/python -B "$entry" open "$space" "$task" window1
```

重开用同一 task 与新运行名 window2，过期或 identity 变化后另建空间。在 Managed 工具栏输入 Leg_A、0.6 0.8 0.9、-1.25 0 0，再点 Create 的 Cube，审核后 Apply 或 Cancel。用另一个名称和中心创建第二个对象。通过下拉框单选，原生 Move 拖动，USD Details 的 displayState 控制可见性。Undo、Redo 都需审批。失同步时检查错误，再按 Sync。只有被批准的结果进入 World 历史。适用限制见[架构](../architecture/OPENDCC_WORLD_UI_INTEGRATION_CLOSEOUT_0_6B_1.md)。

## 按已有 box 路径接入

1. 在 src/hitchcock/world.py 的 MANAGED 与 validate 定义有版本的输入和权限，保持旧 wire 兼容。数值和算法放在 SDK 内。以 box(size, unit) 为例，界面输入米，按 Stage 单位生成几何。
2. 在 dcc/managed.py 的 derive 和 verify 验证真实来源、组合结果、变更范围。通过 WorldProject 复用 plan、review、approval、CAS、closure、publish、rollback。direct 客户端用 Session(task, store=location(space))，先 review，再由操作者核对 detail 并单独 confirm。禁止界面代写持久 USD。
3. 在 command_bridge.py 的 ACTIONS 添加有限字段与标签，绑定 native adapter、选择与预览约束，再调用 submit。未迁移动作保持禁用。新增能力应先独立验证算法和 patch，再做直调与真实 UI 等价、拒绝、丢回复、重开及撤销回归。
4. 单次完整部件优先在一个有界提案内完成。保留 40 层、256 KiB 及 UI 64 KiB 限额，触顶停止，不自动 flatten。

## 测试入口

[新重放](../../experiments/world06b1_closeout/replay.py)调用同一 launch，额外加载真实 Qt 驱动，固定相机、窗口、拾取和故障只在此 profiles 使用。旧 experiments/world06b1 保持历史复跑。以下仅用于刚 provision 的独立测试 task，full、alt、fault、limit、reopen 各用独立运行名。fault 在真实 Open、额外依赖、原生切换之后注入异常，消费确认输出模拟丢回复。limit 使用已达上限的项目。镜像另 provision 同轴项目 direct。

```bash
e=experiments/world06b1_closeout
.venv/bin/python -B "$e/replay.py" "$space" "$task" run1 full
.venv/bin/python -B "$e/replay.py" "$space" "$task" run1-reopen reopen
direct=$(bash experiments/render06r/sdk.sh "$base" "$entry" provision "$space" Y)
.venv/bin/python -B "$e/replay.py" "$space" "$task" mirror "$direct"
bash experiments/render06r/sdk.sh "$base" "$e/verify.py" "$base" "$task" "$direct" run1
.lab/phase06r1.shVCGEgq/envs/SOURCE_PRISTINE/bin/python -B "$e/metrics.py" "$base/run1"
```
