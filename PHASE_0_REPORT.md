# OpenDCC Phase 0 验收 · 2026-12-24

**主线 G1–G7 PASS，G8 PASS，G0 资料 PARTIAL。** 本轮止于 Phase 0。**Cycles NOT_RUN，OpenExec NOT_RUN**。RTX 渲染器、MoonRay、HGR 和生产 AOV 未验证。

按 prompts/OPENUSD_PHASE_0_PROMPT.md 执行。保留既有 v0.3 Phase 4、5 工作区和三棵 Python 子树。主工作树已切换到 integration/opendcc-phase0，[OpenDCC 源码](third_party/opendcc/src)直接可见，旧 .lab/opendcc-tree 保留在 645167d detached，未合并 master。当前工作区内 SDK、脚本、面板、报告和对 CLI、Adapter 类型、README、VERSIONS 的增量未提交。AGENTS.md 已指定 OpenHands，沿用不改。未安装系统包、下载模型、调用 LLM、推送或制作沙发。

## 验收表

|Gate|状态|证据及边界|
|---|---|---|
|G0|PARTIAL|[基线与八份资料](docs/architecture/BASELINE_AUDIT.md)。C1v2 候选可读，缺独立批准记录和历史开发计划。冻结归档 75/75，当前副本六处差异|
|G1|PASS|[上游锁](upstream.lock.yaml)、[远程及整树核对](reports/opendcc-phase0/platform/source.log)、[升级重放](reports/opendcc-phase0/platform/replay.log)。opendccplatform/OpenDCC dev 的 270d2f6，合并 7526c92，2,550 个文件。上游原树未修改|
|G2|PASS|[构建及安装摘录](reports/opendcc-phase0/platform/build-excerpts.log)、[输入核验](reports/opendcc-phase0/platform/verify.log)、[ABI 与图形探针](reports/opendcc-phase0/platform/probe.log)、[加载库](reports/opendcc-phase0/platform/bridge/libs.log)。Linux 最小桌面配置，非全功能发行包|
|G3|PASS|[真实 CLI、不同 PID、Artifact 和校验](reports/opendcc-phase0/replay.log)。两次 usdchecker 退出 0，检查变换来源、层路径、点、索引、尺度、单位、绑定和 primvar|
|G4|PASS|[无 Hitchcock 包的宿主](reports/opendcc-phase0/platform/host/before.png)和[包加载日志](reports/opendcc-phase0/platform/bridge/application.log)。Storm 顶视打开 work.usda、读取 10 个 Prim、选择 Tile、创建[真实面板](reports/opendcc-phase0/platform/bridge/after-panel.png)|
|G5|PASS|[GUI 与独立重开](reports/opendcc-phase0/platform/gui.log)、[事件与版本](reports/opendcc-phase0/platform/bridge/events.jsonl)。Ping、Inspect、受控修改、Reload 均成功。原层哈希不变。并发、过期版本、坏路径和禁止覆盖另由 CLI 回归覆盖|
|G6|PASS|[能力地图](docs/sdk/CAPABILITY_MAP.md)和[逐项矩阵](docs/sdk/OPENUSD_MIGRATION_MATRIX.md)。97 个 ID，无重复，61 条 Gap 双向核对。历史状态与 USD NOT_RUN 分开|
|G7|PASS|[19 项测试](reports/opendcc-phase0/pytest-final.log)、[CLI 示例复验](reports/opendcc-phase0/doc-cli.log)。六个白名单入口、同步结果、路径和数值检查、版本冲突、损坏层、拒绝覆盖及超时。仅本地无模型契约|
|G8|PASS|[全仓离线 124 项通过](reports/opendcc-phase0/regression-final.log)，[复现步骤](docs/sdk/SDK_TESTING_GUIDE.md)、[学习笔记](docs/learning_notes/opendcc-phase0.md)、[下一阶段清单](PHASE_1_BACKLOG.md)。仅文档、回归与独立渲染探针计分|

## 可见结果与限制

|原位置|X 方向平移 0.55 m|
|---|---|
|![原始位置](reports/opendcc-phase0/smoke/before.png)|![平移后](reports/opendcc-phase0/smoke/after.png)|

已查看两张 640 宽的 Storm PNG。蓝色 2 × 1 m 矩形完整右移，固定顶视相机下大小不变。首次相机距离 5 m，第二张裁切，[原始执行记录](reports/opendcc-phase0/clipped.log)保留，生成器已改为 9 m。[fixture](reports/opendcc-phase0/smoke/before/fixture.usda)、[manifest](reports/opendcc-phase0/smoke/before/manifest.json)、[工作层](reports/opendcc-phase0/smoke/after/work.usda)均可复核。仅本样例沿用 Blender Z-up，原主线保持 Y-up。独立 usdrecord 不等价于 OpenDCC Hydra 视口或 RenderView。

## opendccplatform/dev 迁移

初次接入为 shapefx/main 的 ce03ebc，旧证据保留在 [native](reports/opendcc-phase0/native)。本次前进 43 个提交，按 [迁移记录](docs/architecture/ADR/0003-opendcc-platform.md)重新构建及实测。首次桥接因 Python 路径声明变化导入失败，已改用 [[python.path]]。两次宿主启动均在进程内检查新版 ViewportMoveManipulator 的锁定状态往返，动态库路径与锁定 SHA 一致。额外包已加载，未对全部新增功能逐项验收。

## 原生 Studio 复验

|顶视初值|显式 Reload 后|
|---|---|
|![初值](reports/opendcc-phase0/platform/bridge/before-viewport.png)|![重载](reports/opendcc-phase0/platform/bridge/after-viewport.png)|

已查看真实视口、[主窗口](reports/opendcc-phase0/platform/bridge/after.png)与浮动面板。选中高亮的矩形在固定网格上向右移动约 100 像素，完整可见。宿主为 Python 3.10.12、USD 24.05、Qt 5.15.3。面板请求经过 CLI 到 Python 3.12.12、USD 26.11 后台。测试钩子另起 QProcess 携旧 revision 只写工作层，面板重新检查并打开工作层，宿主读回组合变换 x=0.55 m。两次宿主均正常退出。[全仓复验](reports/opendcc-phase0/platform/regression-final.log)通过 124 项。

## 实现与失败记录

- [运行时、升级和现场步骤](docs/architecture/RUNTIME_ARCHITECTURE.md)与[源码清点](docs/architecture/OPENDCC_UPSTREAM_INVENTORY.md)。首轮[缺 doctest](reports/opendcc-phase0/configure-final.log)，本轮按[依赖锁](runtimes/native-deps.lock.yaml)和[Linux 构建决策](docs/architecture/ADR/0002-studio-linux.md)完成。依赖准备脚本根据分步执行整理，未在全新机器从零重放。
- [CLI 说明](docs/sdk/API_REFERENCE.md) → [Gateway](src/hitchcock/gateway.py) → [pxr 进程](src/hitchcock/dcc/smoke.py)。[初次失败](reports/opendcc-phase0/first-sdk.log)由内存层生命周期引起，已修复。单写者按哈希比较、预验后原子替换。仅接受本生成器的样例，拒绝外来编辑，不能充当通用不可信文件沙箱。仅可在合作写入约束下使用。
- [Adapter](src/hitchcock/agents.py) 和 [架构决定](docs/architecture/ADR/0001-opendcc.md)保留既有 Strands 和 OpenHands 接口。[导入与依赖](reports/opendcc-phase0/abi.log)真实通过，未创建真实模型会话。现有离线 adapter 测试和注入超时只算合同证据。[发现草案](docs/sdk/skills/discovery.md)、[工作层草案](docs/sdk/skills/work-layer.md)未自动注入。
- [面板](studio/packages/hitchcock/python/hitchcock_panel.py)使用 QProcess 异步请求，验收钩子检查 Qt 主线程。Cancel 和强制超时未做 GUI 故障注入。没有跨进程 Undo、实时同步或任意场景兼容性结论。新 HOME 首启提示缺设置文件，Qt 未找到音频和媒体服务，本轮无播放测试。

## 需要确认


提供历史 HITCHCOCK_OPENUSD_DCC_DEVELOPMENT_PLAN.md 和 C1v2 获批版本的路径或评审记录。当前只使用登记表和哈希证据。下一阶段优先按历史接口做可移植数值对照，再做 USD 适配和单垫复验。
