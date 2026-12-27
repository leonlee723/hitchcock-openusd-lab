# Phase 0.6B.1 · 合并树收尾复验

**MERGE_REVIEW_PASS · LIMITED**。CB101–107 的已测双亲提交为 fa96af16e011ed87ed352a0674c09de0cdf82aaa，父提交 9e4be21397f81be22adc1b903f01dc65e95fb59c 与 116252cdebeb75e298c25e894902840ae340a446，树 11f85943c0695f54ead4f169f15bf97f0d819e7b。保留原候选 de6bc639bcaad8fe187132a6384d07e2bbf7ce61。冻结时 CB108 和 CB109 为 NOT_RUN。正式落地与远端结论只认本机 `.lab/phase06b1-closeout.p8gVK8pW/git-exit/remote-receipt.json`。未启动 0.7。

[门槛与命令](phase-0-6b-1-closeout/gates.json) · [身份](phase-0-6b-1-closeout/git-and-identity.json) · [增量](phase-0-6b-1-closeout/hardening-delta.json) · [保护](phase-0-6b-1-closeout/protection.json) · [接入](../docs/sdk/WORLD_SDK_UI_INTEGRATION_GUIDE_0_6B_1_CLOSEOUT.md) · [限制](phase-0-6b-1-closeout/known-limitations.md)

## 主线

合并树实际回归 236 + 31 + 29 + 22 + 15 + 12 = 345，新增 4 通过，未跳过、无失败或错误。12 项原受管合同在本轮 .lab/phase06b1.merge/worktree 精确同提交隔离执行。渲染合同以原仓库为 cwd 使用历史受保护证据，测试脚本来自合并树。加固树首轮测试与合并树分别列示，次数不叠加。[JUnit 与退出记录](phase-0-6b-1-closeout/test-results.json)。入口从专用实验改为 scripts/opendcc/managed_world.py，实际执行 studio/packages/hitchcock/python/world/command_bridge.py。通过新 grant 和当前身份合成项目，不接受现有 USD。原实验与 SDK、上游和 ABI 未改。详见[架构](../docs/architecture/OPENDCC_WORLD_UI_INTEGRATION_CLOSEOUT_0_6B_1.md)。

每组 r0–9 在同一个窗口执行，另一个项目逐条通过 typed SDK 镜像全部九次提交。重开使用新进程。前两组运行于加固提交 0eb6d39，后两组为合并树。两者正式入口、bridge 与服务源码完全相同。保留 105 次移动更新的取消、A 和 B 各 105 次有效更新，拖动期间无 SDK 请求。每组 27 次窗口客户端请求，额外外部直调单列。时间单位 ms。

|组|窗口 PID / 重开 PID|最大心跳|确认 p50|切换 p95|最大投影误差 px|
|---|---|---:|---:|---:|---:|
|hbY|673909 / 683761|489.9|1959.9|84.3|1.258|
|hbZ|685373 / 696918|524.0|2057.4|92.0|2.527|
|mergeY|705935 / 717672|550.5|2279.6|105.2|1.473|
|mergeZ|719917 / 730376|498.6|2088.3|101.0|2.410|

![从左到右为创建两对象、移动 A、移动 B、隐藏 A、隐藏 B、外部显示 B](phase-0-6b-1-closeout/contact.png)

[入口与身份](phase-0-6b-1-closeout/native-entry-and-command-evidence.json) · [原生事件和多对象](phase-0-6b-1-closeout/multi-object-cases.json) · [延迟与资源](phase-0-6b-1-closeout/latency-and-resources.json)。Y 米 24 fps 和 Z 厘米 30 fps 的对象名分别按轮次为 Leg_A / Brace_B 和 Rail_X / Post_Y。撤销 B 创建后只有 A，重做恢复 B，外部提交清空旧 Undo。比对实际 USD 路径、单位、来源、几何、质量、时间样本及未知意见。闭包从 3 层增长到 39 层，第 19 次触发 RESOURCE_LIMIT，撤销和重做后 r20 重开，UI 再提交仍拒绝。

## 失败与恢复

[真实恢复](phase-0-6b-1-closeout/stage-and-preview-recovery.json)覆盖丢失确认输出、缺失文件、额外依赖、实际 set_current_stage 后异常与同 PID Sync。失败时旧显示 r0，已提交 r1 保持，重试只读。单独竞争实验中拖动期间外部发布，保留其他 Session metadata；第二次丢回复后从历史找到 r3，加载领先的 r4。预览改为独立匿名子层。手动入口到达 ready 后按限时终止，非通过计数。早期重复初始化、PID 字段冲突、同名脚本收集失败与厘米换算详见[笔记](../docs/learning_notes/phase-0-6b-1-closeout.md)。失败原件未删。

## Cycles

仅实际 CPU adapt smoke，RGB MAE、深度最大差、ID 差异均为零，未发布。CUDA、OptiX 及 Genesis snapshot 沿用前次历史，不提升状态。

## OpenExec

保留独立历史对照，本次未重跑。正式 SDK 仍禁用。原始证据根为 `.lab/phase06b1-closeout.p8gVK8pW/`。[本地索引](phase-0-6b-1-closeout/local-artifacts-manifest.json) · [交付清单](phase-0-6b-1-closeout/delivery-manifest.json) · [校验](phase-0-6b-1-closeout/tracked-checksums.sha256)。
