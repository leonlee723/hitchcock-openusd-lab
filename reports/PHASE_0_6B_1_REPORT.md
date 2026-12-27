# Phase 0.6B.1 · 受管编辑候选

**REVIEW_READY · LIMITED**。正式基线 phase-0.6B（9e4be21），本地分支 feature/phase-0.6b1-opendcc-world-sdk。核心 3c559c2，最终交互 9a308d4，文档和合同 9392d4c。工作区为主仓库 .lab/phase06b1.pGgbHcUc/worktree。其父目录保存本机证据和最终 exit-receipt.json。未合并、打正式标签或推送候选。

[关卡与实际命令](phase-0-6b-1/gates.json) · [身份](phase-0-6b-1/bridge-and-runtime-identity.json) · [保护](phase-0-6b-1/baseline-and-protection.json) · [测试](phase-0-6b-1/tests.json) · [复验](../experiments/world06b1/README.md) · [限制](phase-0-6b-1/known-limitations.md)

U01–U10 在限定范围通过。UX1、UX2 未运行。正式旧套件 236 + 31 + 29 + 22 + 15，新增 12 项，共 345 项通过，跳过、错误、失败均为零。UI 实验单列。未改变正式原生构建，复用 Qt 6.8.3、PySide6、OpenUSD 26.11.1、Python 3.12.16、NVIDIA OpenGL 和已加载 hdStorm。主线 ordinary.cpu，Cycles 沿用 Part A 四个受控任务，OpenExec 沿用独立 18 项比较。均未扩大支持范围。

## 同窗结果

[原生路径](../docs/architecture/OPENDCC_WORLD_COMMAND_BRIDGE_0_6B_1.md)以真实 Cube QAction、C++ Move 工具和 USD Details 的 Metadata 字段 displayState 进入受管 Python 适配层。后者通过原 VariantComboBox 改变标准 visibility。UI 和 direct 共用 Session，经 v3 Gateway 执行计划、审查、显式批准及发布。没有修改上游。场景 Y 为米和 24 fps，Z 为厘米和 30 fps。每组单一 PID 与窗口完成 r0 到 r13，另起进程验证重开。尺寸及 X 位移单位为米，心跳、attach、确认单位为毫秒。

|组|目标|边长|主 PID|重开 PID|X|最大心跳间隔|attach p95|确认 p50|CPU 秒采样|RSS MiB|成功 worker PID 数|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|repeat1Y|/Assembly/Rack/Box_Rack|0.8|418248|424948|0.699012|440.4|99.3|1705.6|80.3|592|67|
|final1Z|/Item/Container/Box_Container|0.72|393362|402741|0.699012|492.5|126.1|1877.0|86.67|590|67|
|final2Y|/Assembly/Rack/Box_Rack|0.64|410936|417586|0.699012|488.8|94.4|1713.7|82.21|600|67|
|round2Z|/Item/Container/Box_Container|0.88|380056|386098|0.699012|414.3|78.0|1690.8|79.25|585|67|

![按组排列的真实窗口帧](phase-0-6b-1/sheet.png)

[审批面板](phase-0-6b-1/review.png) · [项目、命令和独立 USD 读回](phase-0-6b-1/ui-e2e-cases.json) · [性能及像素](phase-0-6b-1/latency-and-resources.json)

每组取消与有效拖动各 105 次更新，拖动期间无 SDK 请求。释放后只有一个移动提案和一次发布。直接 SDK 在另一个新项目重放前三个意图，逐步比对实际几何、位置、可见性及属性来源摘要。独立打开所有历史层验证单位、未知值、质量来源、导演意见及时间样本。在第 68 次指针更新截帧，按上表组序的预览左边缘分别为 461、468、476、453 px，位于初始与发布位置之间。取前表面扫描线，投影边界误差小于 5 像素。隐藏后允许工具轴留在画面。每组原始图在组名目录，命令在 logs，工件和 trace 在 worktree/.lab/world-lab。

撤销三次、重做三次、分叉、外部更新及未保存内容处理全部保留单调历史。提交后测试客户端退出 92，按回执恢复一次。外部写入领先旧 Undo，拒绝覆盖。注入加载失败后 Sync 只读重试。仅显式清除测试注入的匿名意见。独立 denials 覆盖撤销与重做各五种拒绝。legacy 原生撤销和重做单独验证。容量从 3 层增到 39 层，18 次提交后拒绝第 19 次，回退及重做后 r20 仍可打开。

## 失败与计量

[早期失败](../docs/learning_notes/phase-0-6b-1-ui-world.md)包括 Qt 重载与对象生命周期、拾取时序及元数据脏层判断（E02、E12）。round1Z 心跳 2069.978 ms 超限（E11），改用窗口内审核，四组均按原门槛复验。final1Y 虽到达 r13，外层进程收到 SIGTERM，缺少退出回执，另用 repeat1Y 完整复跑。保留失败日志及原图。[作业索引](phase-0-6b-1/jobs.json)仅列有退出码的作业。

整卡显存采样峰值 848 MiB，剩余磁盘 90.8 GiB。每组第一笔 inspect 与随后请求分开记录。每个请求均启动新进程，worker 计数包含预检、外部写入和重开。计量口径及未覆盖项见限制。归档路径与摘要见[本机索引](phase-0-6b-1/local-artifacts-manifest.json)。
