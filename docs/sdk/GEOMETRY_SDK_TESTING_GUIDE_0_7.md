# 0.7 重放指南

已测实现为 53ec8cb66a7208d021d3a72bec2bc936b210d946。以下是本机、离线、已有锁定依赖的路径。不要重写已冻结 lab，尤其不要在原主线或旧项目的 .lab 中签发新任务。重放需另设全新工作树。原始实验目录在仓库根 .lab/phase07.eMbC4Rkh，下文称为 A。保留的脚本均按该目录的 local-artifacts-manifest 校验。所有 launcher 从原有核心环境复制到新的只写实验根，直接使用共享凭据或网络均不需要。

```bash
set -eu
R=$(git rev-parse --show-toplevel)  # 从原仓库根执行
A=$R/.lab/phase07.eMbC4Rkh
B=$(mktemp -d "$R/.lab/phase07.XXXXXXXX")
W=$B/worktree
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
mkdir "$B"/{logs,home,tmp}
cp "$A"/{run,prepare,all,regression,legacy,new,session,window,gui,direct,verify,render,solver,value-suite,display-suite,legacy-readonly,last,race_test,race_run.py,golden.npz} "$B/"
cp -r "$A/race" "$B/"
git worktree add --detach "$W" 53ec8cb66a7208d021d3a72bec2bc936b210d946
bash "$B/prepare" "$W"
(cd "$W" && bash scripts/unified/worker.sh probe)
bash "$B/value-suite"
bash "$B/all" "$W" final
bash "$B/legacy" "$W" final
bash "$B/new" "$W" final
bash "$B/display-suite"
echo 0 > "$B/display.rc"
bash "$B/last"
```

保持磁盘新增 ≤12 GiB、空闲 ≥55 GiB、RSS 预算 12 GiB、编译并发 ≤4。显示测试需要获准的 X11、Qt6 和 NVIDIA Storm。窗口、渲染及 solver 串行，禁止在后台并跑。使用独立 HOME/TMP，超限保留日志停止。真实运行记录在 logs 下的 .cmd、.time、.rc、.err 和同名 stdout。窗口关闭后核 done.json、原图、events.jsonl、worker.err、Session trace 和 history。legacy-readonly 只将旧 smoke 输出断言收窄到本次实验目录下的 legacy-final，原脚本和生产权限未改。

## 分项

- value-suite 调用 experiments/geometry07/run.sh。build.sh 在 .lab/geometry07 启动 CMake + Ninja -j 2。传 R/.lab/studio-deps 作为唯一外部头文件根。锁不一致直接失败，切勿自动更新。单独入口和逐方法例子见 [API](GEOMETRY_SDK_API_REFERENCE_0_7.md)。建议先运行 test_values.py，再跑 probe.py、native.py。pytest 独立收集，不与历史 test_contract.py 混用。
- 独立参考用同级旧环境、PYTHONPATH 指向旧 src、禁用 pytest 缓存及插件自动发现。按 logs/old.cmd 和 logs/golden.cmd 将输出改为全新文件。原测试 9 项单列，golden.npz 不能由新算法重建。复核输入使用旧项目根下 sha256sum -c A/old.sha。没有可靠历史 HEAD，沿用原始摘要。
- physical.py 在 SDK 进程以新的只读基础层执行 world_usd.derive/compose/verify_patch，并验证 Y/Z、crease、st、BasisCurves、碰撞和质量边界。assets.py 生成独立小样。performance.py 三个独立首批和十个同进程热批，RTC 每批仍然新建。session.py 做单对象创建与编辑、拒绝和恢复。verify.py 不导入被测算法，逐层对照。negative.py 仅修改独立 session 层。
- display-suite 先用旧 preflight 检查新 fixtures2，再使用 storm.sh 和 cycles.py。对旧 smoke 的兼容边界为 identity、environment、observe、raw 和冻结 CPU host，旧 request 只作构建 pin，不沿用其场景身份。新源必须符合独立研究合同，不能写回旧 profile。metrics.py 验证投影。UI 通过 scripts/opendcc/managed_world.py 的 launch 注入测试事件，保留正式 bridge。两个项目逐提交对照，原故障、race、旧 UI、legacy 和容量满额测试独立执行。
- solver.py 用旧 Genesis CPU 包及 0.6A valid 的 box-v1，输入来自读回几何包围盒，重力、阻尼等沿用合成模型，明确赋予 2 kg。只算一步，不消费未批准的 World 物理提案。CPU 成功不代表 GPU 验证。
- 详细命令、用例数和 XML 摘要见 [test-results](../../reports/phase-0-7/test-results.json)。原始证据摆放以 [local-artifacts-manifest](../../reports/phase-0-7/local-artifacts-manifest.json) 为准。仓库跟踪文件校验使用 sha256sum -c reports/phase-0-7/tracked-checksums.sha256。

正式研发运行时和复验命令见 [0.7 Runtime Guide](GEOMETRY_SDK_RUNTIME_GUIDE_0_7.md)。
