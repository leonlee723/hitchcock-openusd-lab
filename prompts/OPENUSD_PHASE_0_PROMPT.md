# Hitchcock OpenUSD AI-Native DCC — Phase 0
## OpenDCC Native Integration, Runtime Management & Agent-Ready SDK Foundation

版本：v0.2 | 执行者：Codex | 目标平台：当前 Linux 开发机 | 首个正式 Benchmark：Old Sofa

> 本 Prompt 修正此前规划中的 Coding Agent 选型：Hitchcock 正式产品使用 **OpenHands Software Agent SDK**（不是 OpenCode），Harness 使用 **Strands Agents SDK**。本阶段由 Codex 执行工程开发，不要求配置或调用真实 LLM，不要求 OpenHands 制作沙发。

---

# 1. 项目背景与最终目标

你正在现有 Hitchcock OpenUSD 项目中工作。Hitchcock 的目标是建设一套 **基于 OpenUSD 的 AI-Native DCC 影视创作系统**，不是复制 Blender、Houdini 或 Unreal Engine 的编辑器。

最终架构：
- OpenUSD 是三维世界状态和资产/场景/镜头的权威描述。
- OpenDCC（https://github.com/shapefx/OpenDCC）为 Hitchcock Studio 提供原生 C++/Qt 应用框架、USD 编辑、Hydra 视口、命令系统、Python/C++ 插件和可复用的工具。
- Hitchcock DCC SDK 提供面向程序的可测试、可复用计算及 USD authoring 能力。SDK 必须可以脱离 Studio GUI 独立运行。
- Strands Agents SDK 为副导演主 Harness，采用 Agents as Tools 模式。
- OpenHands Software Agent SDK（https://github.com/openhands/software-agent-sdk）为目标 Coding Agent，通过受控工具和 Python SDK 编写影视项目代码。OpenHands 是专业 Agent，不承担整个 Harness 的职责。
- Hitchcock Generative Renderer（HGR）作为并行核心研发方向，以物理渲染、标准 AOV、稳定三维世界状态及相机/时间信息为基础。Phase 0 不训练生成模型，也不选择所有正式渲染器。
- 第一个 Benchmark 为旧沙发，参考已完成的 Blender Gold Standard；之后为赛车、人物及由内置 OpenHands 独立完成的复杂短片。
- 研发目标是持续积累 SDK / Tools / Skills，而不是提交一次性 Benchmark 脚本。

遵循此前约定：几何、材质、骨骼、动画等优先通过程序生成。如果需要引入外部模型、贴图、外部骨骼、扫描等资产，先提出用途、来源、授权及技术替代方案，经用户确认后才可引入。Phase 0 不使用任何外部艺术资产。

# 2. 本阶段的范围与退出条件

Phase 0 是基础集成及真实可运行性验证，而不是完整 DCC 研发，也不是旧沙发建模阶段。

本阶段应完成以下七项工作：
1. 审计当前仓库、已有 Runtime Management、Strands/OpenHands 集成及 Blender SDK 文档，建立基线。
2. 确认 OpenDCC 上游真实源代码及依赖，按 Git Subtree 融入当前项目。
3. 实现可复现的 OpenDCC native build 与运行布局，验证 Qt/Python/OpenUSD ABI。
4. 验证 OpenDCC GUI、Python package/插件机制、Hydra 视口与独立 headless OpenUSD SDK 的最小端到端链路。
5. 建立或完善 Runtime Management、SDK 目录及 Command/Tool Gateway 契约，预留 Strands + OpenHands 接入。
6. 迁移/导入 Blender 能力注册表与 OpenUSD gap 文档，建立证据级迁移地图。
7. 形成 Phase 0 验收报告、限制清单和 Phase 1（SDK Foundation / Old Sofa）可执行 backlog。

**不要在 Phase 0 执行以下任务：**
- 不制作最终旧沙发，不进行布料真实性精修，不移植全部几何、材质和物理算法。
- 不部署完整 OpenHands、Strands、MCP 或完整产品 Agent 工作流；已有集成则保护并进行无 LLM 的基础检查。
- 不生成新的复杂 Studio UI，不复刻 Blender/Houdini/UE。
- 不新增所有可选 native 依赖、渲染器或物理求解器。只引入完成已确认构建与测试所需的依赖。
- 不将 HGR、Cycles、RTX 或 MoonRay 的接入假设写成已验收结论。
- 不以 mock、截图、伪造测试日志或 README 自述代替真正的编译和运行。
- 不使用 Blender 或 bpy 作为 OpenUSD runtime 的隐藏依赖。
- 不删除用户数据、覆盖批准版本、重置用户未提交改动或推送远端。

# 3. Phase 0.0 — Repository & Evidence Audit

首先读取现有 AGENTS.md、README.md、ROADMAP.md、VERSIONS.md、构建配置、锁文件、当前 Git 状态、目录布局和已有 Runtime 管理代码。遵循已有用户指令，先确认项目真实目录和版本，不在错误路径创建一个平行项目。若项目根无明确标识，STOP 并向用户确认。

确认并读取用户提供的原 Blender DCC 文档：
- API_CONVENTIONS.md
- API_REFERENCE.md
- CAPABILITY_MAP.md
- CAPABILITY_REGISTRY.yaml
- CODE_AUDIT.md
- SDK_ARCHITECTURE.md
- SDK_TESTING_GUIDE.md
- OPENUSD_GAP_ANALYSIS(1).md（或源仓库中经确认的最新同名版本）

同时读取已有 HITCHCOCK_OPENUSD_DCC_DEVELOPMENT_PLAN.md；对于其中提及 OpenCode 的内容，以上述开头的 OpenHands 修正为准。不要继续引入 OpenCode。

检查文档、可执行 SDK 源码、Blender 冻结资产、测试数据与 C1v2 已批准画面是否在本地可用。附件文档不等同于可执行源代码。找不到某份输入时不得编造内容：列出缺失项、影响范围和需要的路径，继续不依赖该项的任务。第一阶段不需要复制全部 Blender 项目，更不得改写 Gold Standard。

输出 docs/architecture/BASELINE_AUDIT.md，包括：
- repo 路径、branch、commit、工作树状态（不得清理用户改动）；
- 当前 Python、uv、CMake、C/C++ 编译器、系统、GPU/驱动等真实环境；
- 现有组件、已集成 upstream、native library 与环境边界；
- 8 份资料的路径、版本或哈希、可移植 API 状态；
- 当前是否已有 OpenHands/Strands 子树及是否可独立导入；没有则明确记录，不能强制重建现有架构；
- 已批准 Blender 基线及未来移植所需文件，缺失则待用户补充；
- 对现有项目结构的最小增量改造计划。

默认只在独立开发分支或经确认的干净 worktree 中执行 Subtree 集成；发现用户已有进行中修改时，不 stash、reset 或删除，先保护工作并说明冲突。

# 4. Phase 0.1 — OpenDCC Source Audit & Git Subtree

确认官方上游。以实际 checkout 的 Git commit 为准，不能直接使用一个未经验证的 GitHub README 显示版本作为固定依赖。

上游公开资料声明 OpenDCC 使用 C++/Qt、嵌入式 Python、PySide、Pybind11/Shiboken、OpenUSD、Hydra；提供 Python/C++ package 系统、命令记录、视口、USD 工具和 RenderView 等。但 **不能据此认定界面完全由 Python 编写，也不能认定全部功能可 headlessly 调用**。必须读取 pin 后的源码，找到实际入口与限制。

## 4.1 Subtree 规则

如现有项目采用了 OpenHands / Strands 的 Git Subtree 结构，沿用一致的 vendor root、提交政策和历史策略；不得重复导入已存在的项目。建议新上游放在 third_party/opendcc/，若现有约定不同则适配。

操作示意（按当前仓库情况调整；不要盲目运行）：

```bash
git remote add opendcc-upstream https://github.com/shapefx/OpenDCC.git
git fetch opendcc-upstream main
git rev-parse FETCH_HEAD
# 审核选择并记录真实 commit 后，确认目录不存在且工作树允许修改
git subtree add --prefix=third_party/opendcc FETCH_HEAD --squash
```

如项目原有 subtree 政策不是 squash，不擅自改变。已存在 subtree 时仅核对元数据，禁止重复 add。为后续更新提供实际可运行 scripts 及 docs；更新应在独立升级分支，锁定批准的上游 commit，合并、编译、测试、benchmark 回归后再合并。

创建或更新 upstream.lock.yaml，记录 URL、ref、真实 SHA、导入方式、上游许可/NOTICE、Hitchcock 修改及 ADR、native runtime 兼容信息和测试证据。以干净上游导入和 Hitchcock 修改的独立提交为优先策略。不要把 Hitchcock 业务代码写进 vendor；优先 plugin/bridge，只有必要时才定点修改上游。

如网络不可达或用户权限阻止拉取，保留日志并标记 BLOCKED，不假设已集成，不创建虚构 commit 或以不明来源包冒充源码。

## 4.2 代码级审计

在 docs/architecture/OPENDCC_UPSTREAM_INVENTORY.md 中为功能逐项记录：
- 实际源路径、入口及构建 option（以真实代码为准）；
- 原生 C++、Python、Qt/PySide 绑定及主线程/GUI 依赖；
- 本机依赖、可选/必需、版本及许可；
- 能否从 SDK/CLI 使用（需实测），是只在 GUI 操作还是产生持久 USD；
- 现有单测、集成测试及本阶段执行结果；
- Hitchcock 复用、封装、优化或缺口结论。

至少审计：
1. Root CMakeLists、src、cmake options/packages/install、配置和启动流程。
2. Qt 应用/主窗口、Dock、菜单、Python Script Editor、timeline、UI 扩展。
3. Python/C++ package discovery、package.toml、entry point、绑定和插件注册。
4. Application Context、Stage 所有权、Layer/Prim、Command System、Undo/Redo、Python command recording。
5. Hydra viewport、选择、变换操纵器、soft selection。
6. UV Editor、Bezier、Sculpt、PointInstancer、Primvar、Texture Paint、UsdShade Node Editor。
7. HydraOps（HydraSceneIndex 运行时处理是否持久化）、AnimX、Bullet 实验工具。
8. RenderView/Hydra CLI、OCIO/OIIO 及可能的 renderer integration。
9. USD Delta IPC（是否能作为 future reload/sync 参考；不要假设解决跨进程并发写）。
10. Linux/Windows/macOS 支持；实际编译本机优先。macOS 仍要评估，不作首阶段硬验收承诺。

每项状态使用文档明确证据级别 DECLARED / SOURCE_VERIFIED / BUILT / SMOKE_TESTED / SDK_VERIFIED / PRODUCTION_VERIFIED；可以分别报告 evidence level 与 blocker。README 仅为 DECLARED；看到代码不代表运行成功，上架给 Agent 还需对应 SDK 测试。

# 5. Phase 0.2 — Native Build & Runtime Management

## 5.1 集成结构

OpenDCC 本质上是需要 C++/Qt/native library 构建的应用，不是普通 pip 包；其 Python 扩展是在与 C++ host 兼容的解释器和绑定中运行的。不能将 OpenDCC 直接 uv add 成普通 Python 依赖。优先采用独立的 native 构建/安装目录，统一由 Hitchcock 的脚本与 Runtime Manager 启动。

建议边界（目录名适配现有项目，不强制推倒重来）：

```text
third_party/
  opendcc/            # native C++/Qt 源码 subtree
  strands/            # 保留已融入的 SDK
  openhands/          # 保留已融入的 Software Agent SDK
studio/
  packages/hitchcock/ # OpenDCC plugin（优先 Python 扩展）
  bridge/             # GUI 与服务通信，必要时才 C++ 绑定
src/hitchcock/
  core/
  dcc/                # 独立 SDK；禁止 import GUI
    usd/
  production/
  tools/
  harness/
  coding_agents/      # OpenHands adapter
  renderer/
runtimes/
  runtime_manifest.yaml
  native-deps.lock.yaml
scripts/
  build/
  runtime/
  upstream/
build/                 # 不提交二进制/缓存
install/               # 独立 native runtime，发布时另行打包
docs/architecture/
docs/sdk/
tests/
benchmarks/
```

不要将代码仓库、build tree、用户影视项目和发布产物混在一起。

## 5.2 Runtime 归属

必须区分三种概念：源码组织（subtree）、运行进程（隔离）、依赖环境（ABI/lock）。

- studio-native：OpenDCC C++ 应用 + Qt + OpenUSD/Hydra + 其兼容的嵌入式 Python/PySide；它拥有 GUI 线程/场景编辑会话。
- dcc-worker：可独立启动的 Python + OpenUSD/计算 SDK，不打开 GUI；必要时使用与 OpenDCC 相同的 native 安装及匹配解释器，但在独立进程运行。验证实际加载同一或明确兼容的 USD/插件版本。
- harness：Python/uv 管理的 Strands 后台环境。OpenHands SDK 可在依赖确实兼容时共用该环境；不兼容则使用独立 runtime 及 adapter。不要牺牲锁文件、ABI 和构建稳定性追求强制单一解释器。
- renderer/simulation：预留高资源独立 worker；当前只定义 runtime 类型和作业契约，不部署完整 renderer/solver。

Python 依赖以 uv/锁文件管理；C++/Qt/OpenUSD native 构建和平台依赖以实际 CMake、native dependency lock 和构建脚本管理。对 Qt、PySide/Shiboken、Python、OpenUSD、Hydra、MaterialX、TBB、OCIO/OIIO、C++ 编译器/标准、插件和运行库做版本兼容验证。不能盲目安装最新 Python 或 PySide6；上游如果使用 Qt5/PySide2，要先验证实际依赖，而非自行全量升级。特别禁止在同一进程混用不兼容的 pip usd-core 与 OpenDCC 编译链接的 USD。

先复用官方或已批准的本地依赖，按需选择可重现安装方案。涉及系统级安装、超大下载、许可不清或改变现有系统环境时先汇报并获得用户确认。不要将未经批准的 proprietary renderer 等加入必需构建链。

## 5.3 Native build

从 pin 后的源码真实找到构建说明、选项和依赖。首选在 OpenDCC subtree 作为独立 CMake source root 构建；不要假定它能够无需修改直接 add_subdirectory 到 Hitchcock 根 CMake（上游可能使用 CMAKE_SOURCE_DIR 等根目录变量）。在外层统一构建/启动脚本调用它。

原则示例（参数必须根据真实源码生成，不是已验证命令）：

```bash
cmake -S third_party/opendcc -B build/opendcc [VERIFIED_OPTIONS]
cmake --build build/opendcc --parallel [SAFE_JOBS]
cmake --install build/opendcc --prefix [CONTROLLED_INSTALL_PREFIX]
```

记录真实命令、CMake 配置、依赖发现结果、编译器/ABI、版本、安装目录。按机器内存限制并发；不可绕过错误、不可把 build failed 当作成功。若上游需要必要的本地修复，应先归因并采取最小修改，写 ADR，确保不破坏后续追踪。

设置 Runtime Manifest（基于真实路径，不填虚构版本），例如：

```yaml
schema_version: 1
runtimes:
  studio-native:
    kind: native_application
    executable: "<resolved installed executable>"
    environment: "<resolved per-runtime environment>"
    upstream: opendcc
  dcc-worker:
    kind: python
    executable: "<ABI-compatible python>"
    environment: "<resolved USD/plugin search paths>"
  harness:
    kind: python
    manager: uv
    environment: "<existing locked env or planned>"
    components: [strands, openhands]
```

在真实运行时完成探针：版本、实际加载路径、import pxr、Qt/Python 绑定、可用 Hydra delegate、程序启动/退出、异常日志。建议为 Runtime Manager 新增只读 inventory/check 与 run 子命令或等价现有接口。确保每个 runtime 的环境变量仅对其子进程生效，不污染全局 PATH/PYTHONPATH。

若已有 Strands/OpenHands 源码和可装环境，检查 import 及依赖约束并记录结果，**不调用模型、不开网络模型会话**；若尚无，先记录计划和 adapter contract，此阶段不被它阻塞。后续整合优先 https://github.com/openhands/software-agent-sdk，而非整套 OpenHands Web/Cloud 应用。

# 6. Phase 0.3 — Minimal Native-to-Python Vertical Slice

目的：证明 Hitchcock 可以从无 GUI 的 Python SDK 生成真实 USD，由 OpenDCC 观看和操作；证明未来 Agent 可以通过同一个受控接口调度 SDK，而不需要模拟人类点击界面。

## 6.1 Headless SDK

实现最小 DCC SDK：
- 建立或复用 core/types/errors/units/version；
- 一个真实的 USD authoring adapter，不导入 bpy、OpenDCC GUI 或 Qt；
- 从程序生成一个原创最小 USD 场景：一个或两个基础几何对象、明确单位/轴、稳定 prim path、变换、简单 primvar；若可用再加基础材质、摄影机和灯光用于 smoke；
- 使用适当的 USD layer/reference；保存后关闭并独立 reopen，使用真实 pxr API 校验名称、尺寸、单位、transform、points/indices、primvar 值、layer 和路径；
- 输出 fixture、manifest、结构化诊断、实际 CLI 使用示例。该 fixture 不是沙发项目。

USD 约定：右手系、Z-up、metersPerUnit=1（或由来源显式转换）、scene-linear 色彩；单位和属性域写入明确文档。保持 Blender 原 SDK 的 capability ID 语义。不要为 smoke 引入第二套场景图。

建议 SDK smoke 命令（按实际项目 CLI 实现）：
- create-fixture --output <workspace>
- inspect --stage <path>
- set-transform --stage <path> --prim <path> --translation <x,y,z> --expected-revision <rev>
- reopen-and-validate --stage <path>

禁止直接使用任意字符串 eval、dynamic import 或 shell 作为 Tool。实际执行必须验证路径、类型、有限数值与资源上限。

## 6.2 OpenDCC GUI 与 Hitchcock 插件 smoke

先真实启动未改动或最小改动的 OpenDCC，验证其能打开上述 fixture，使用 Hydra 视口正常显示、选择和读取 USD Stage。

在标准 package 机制（实际 package.toml/entry point 必须经源码验证）下，创建一个最小 Hitchcock package，优先使用 Python/Qt/PySide 扩展。在 UI 中只需要一个开发用面板或命令入口，能展示：
- Hitchcock Runtime / SDK 版本；
- 当前 Stage 路径与 prim 数量（或可验证的选择/属性数据）；
- 从后台 worker 发出 ping/inspect 后的真实返回；
- 打开/刷新 fixture 或工作层的命令（通过真实上游 API）。

如果 OpenDCC 对上述操作没有 Python binding，先确定对应 C++ API，优先增加最小 C++ binding/插件，而不是复制核心 UI。若 GUI 无显示服务，以实际日志和明确人工步骤标记待现场验证；不能生成模拟截图代替 UI 验收。

## 6.3 IPC 与工作层

Phase 0 先采用最简单可测试的本地 IPC，例如受控子进程 JSON 请求/响应或有版本的本地 RPC；不得将 GUI 的 C++ 对象、Usd.Stage 指针、Qt QObject 直接传给后台进程。若已有 IPC 框架则优先复用。

证明以下路径：GUI plugin 或等价本地测试 client → Gateway/worker → SDK → 真实 USD 文件及结构化结果 → GUI 打开/显式 reload。至少做一次由 worker 修改工作层的可见结果验证：例如改变一个测试对象的位置。保留原 fixture 和发布文件不变，工作层由单一 writer 写入。不得让 GUI 和 Agent 同时无协调写同一 layer；Phase 0 不做实时双向同步，显式 reload 即可。OpenDCC 内部 Undo/Redo 与工作层回滚的映射作为设计记录，未来专项实现。

GUI 更新不得在错误线程访问 Qt/Stage；长任务不能阻塞 GUI，保留 timeout/cancel/error 边界。证明失败请求对原场景和发布件无破坏。

# 7. Phase 0.4 — Agent-Ready Capability Registry & Tool Contract

读取原 CAPABILITY_REGISTRY.yaml 并解析生成真实统计。已知附件版本曾统计 97 项（39 portable implemented、28 Blender implemented、11 case、12 research、7 gap），但请以本地当前实际输入为准，不盲目写死数字。

- 保留历史 capability_id、interface_version、原后端与测试信息，禁止重新编号。
- 区分 Blender 已验证、portable 已验证、USD 计划和 USD 已实测状态；所有未在本仓库执行的 USD 测试不得标记通过。
- 将 OpenUSD Gap Analysis 的历史映射关联回 registry；把 case/recipe 与通用 SDK 分离；已有合理 API 约定保留。
- 逐条为 Phase 1 建立迁移方式：portable reuse / OpenDCC reuse candidate / USD adapter / independent compute / defer。
- 能力实施状态、验证状态、Agent 暴露方式和 ready 状态分别表达。没有测试/合同/示例不能 open_for_agent。
- 不搭建空的数百个函数、伪造 API、实现全部旧 SDK。先登记、定位、排序，真正实现留待案例驱动。

新增或完善 docs/sdk/CAPABILITY_MAP.md、CAPABILITY_REGISTRY.yaml、API_CONVENTIONS.md、API_REFERENCE.md、SDK_TESTING_GUIDE.md 与 OPENUSD_MIGRATION_MATRIX.md；如果原文件存在，尊重原有生成器与格式，防止两份互相矛盾的权威源。

至少定义以下最小、真实可运行的 tool contract：
- capability.list / capability.describe（可读取目录，按 domain/backend/verification/readiness 过滤）
- runtime.check（只读）
- scene.inspect（真实 SDK 读 USD）
- scene.apply_operations（本阶段仅白名单 smoke 操作，如指定 prim transform）
- job.status 或等价执行结果接口（同步方案可返回 completed 状态）

统一请求/结果必须为机器可读 JSON，具 request_id、capability_id、version、workspace/project ref、parameters、expected revision（涉及写入时）、ok、diagnostics、metrics、artifacts、error；不得直接返回 C++/Python 对象。设计权限、受限路径、输入范围、时间/资源预算、失败回滚、日志及版本匹配。SDK 细粒度函数允许 OpenHands 在经授权的项目代码中组合，**不是每个 Capability 都注册 Tool**。

Strands Agents as Tools 设计：副导演主 Agent 通过 CodingAgentAdapter 调用 OpenHands，接口至少考虑 execution context、任务输入、所用 runtime、session/job ID、事件/日志、取消、结果/错误、产物；模型适配及 Skills 注入在未来实现，不能假设动态传入所有技能。Phase 0 实现 model-free contract/adapter interface 与可测试的 SDK 工具，不注册虚构 OpenHands 会话，不调用 LLM。可用 fake/stub 仅做 adapter 单测，并明确它不是 OpenHands 集成证据。

至少写两份简洁 Skill 草案，解释如何发现能力、调用 SDK 与操作 USD layer，如何执行/检查/失败回退；待 Phase 1 真实能力完善后补充示例。Tool 元数据、SDK 文档与 Skill 的边界清晰。

# 8. Phase 0.5 — Production/Renderer Foundations & Project Structure

确定 Film IR（项目、资产、场景、镜头、序列、发布与审批）和 OpenUSD Scene IR 的边界；第一阶段仅定义结构与约定，不完成全部生产管线。记录未来旧沙发内容层级，保留 Blender 最小 Gold Standard 对照方案。建议：

```text
benchmarks/01-aged-sofa/
  README.md
  project.yaml /* spec or validated example */
  assets/sofa/
    recipe/
    geo.usdc
    looks.usda
    asset.usda
  scenes/
  shots/
  work/
  artifacts/
  reports/
```

此处为目标文件规划；**不要创建伪装为已完成的 sofa USD/渲染件**，Phase 0 fixture 放在独立 smoke 路径。

渲染基础：明确 Storm 或实际可用的 Hydra delegate 仅验证 viewport；在环境中确实存在可用 Hydra CLI/RenderView 时做一个最小离线输出 probe，记录真实命令/格式/日志。若未构建该组件，记录 blocked/unverified，不强制依赖。建立 HGR future RenderJob/RenderArtifacts 契约：stage ref、frame/timecode、camera、resolution、color config、Beauty、Depth、Normal、Object ID、后续 Motion Vector；不声称尚未实测的 AOV 可用，不在此阶段选择所有生产渲染器。

# 9. Tests & Acceptance Gates

真实测试产物为主。请提供清晰的 PASS/FAIL/BLOCKED/SKIPPED，记录实际运行命令、退出码、日志路径、版本，不能将未执行的测试计为通过。

| Gate | 验证范围 | 完成条件 |
|---|---|---|
| G0 输入/基线 | 仓库、文件、docs、Gold Standard | 来源可追踪；缺失的 Blender 可执行源码与 fixture 单独报告 |
| G1 Subtree | OpenDCC Git 上游 | 真实 pin SHA、vendor 来源、升级策略与许可证清单；无破坏性 Git 操作 |
| G2 Native Build | Linux CMake 编译安装 | 实际成功构建、依赖/ABI 及运行探针，启动环境可复现 |
| G3 Headless SDK | pxr 和真实 stage | 新进程 create→save→reopen→inspect；真实几何/属性断言；无 bpy/GUI 依赖 |
| G4 Studio | OpenDCC + Hydra | 实际启动并加载 fixture、可视化、Python/Qt package 或可验证的最小插件 |
| G5 Bridge | GUI/worker IPC | ping + inspect + 对工作层的受控变换修改 + reload；错误请求、安全路径、无覆盖 |
| G6 Catalog | 原能力迁移地图 | 实际解析 registry、ID/版本无冲突、区分旧后端与新 USD，标记未验证 |
| G7 Agent Contract | gateway/SDK/Runtime | 可用 CLI 或 test client 调用真实 tools；schema、错误、日志、权限；无需 LLM |
| G8 QA & roadmap | 测试、docs、Phase 1 backlog | 复现命令通过；render probe 如有则真实结果，未实测明确；无虚假状态 |

最低工具测试包括非法 prim、非法参数、路径越界、revision conflict（如果写入采用该策略）、只读发布件约束、worker 错误及不存在的 runtime。测试使用单独临时目录，不修改用户项目。

Phase 0 的核心验收必须通过 G1、G2、G3、G4、G5、G6、G7；若遇到本地依赖、网络、GUI、源码或权限不可解决的问题，将其作为 blocker 整理，不宣称 Phase 0 完成。G0 部分资料缺失不意味着能够虚构迁移；G8 记录未实测的可选 render probe。若 GUI 问题需用户本机验证，提供具体运行步骤与预期证据，并把 G4/G5 保持待验收。

# 10. 输出交付物

遵循现有文件约定并避免重复：
- AGENTS.md / README.md / VERSIONS.md（保留原要求，纠正 Coding Agent 为 OpenHands；只更新确认的架构、运行方式、状态）
- docs/architecture/BASELINE_AUDIT.md
- docs/architecture/OPENDCC_UPSTREAM_INVENTORY.md
- docs/architecture/RUNTIME_ARCHITECTURE.md
- docs/architecture/ADR/：OpenDCC subtree、CMake/native build、Python/ABI/IPC、SDK vs GUI、Film IR vs USD、Strands+OpenHands、renderer
- upstream.lock.yaml、runtime manifest、native lock 及适用的 uv lock
- 真实构建、安装、启动、运行探针、upstream 升级说明/脚本
- Hitchcock OpenDCC 最小 package/bridge、headless SDK smoke 和受控 Tool Gateway
- capabilities 迁移矩阵与文档、Skills 草稿
- tests/unit、tests/usd/contract/integration（适配现有结构）
- smoke fixture、manifest、CLI 和 GUI/worker 证据、测试报告
- PHASE_0_REPORT.md
- PHASE_1_BACKLOG.md（下一阶段：Old Sofa 的 SDK Foundation 与可移植算法迁移）

PHASE_0_REPORT.md 最少包含：
1. 本阶段实际完成内容与源代码路径；
2. OpenDCC SHA、依赖/ABI、构建及运行证据；
3. 上游功能复用/优化/缺口，逐项状态；
4. 运行时管理、GUI/worker、Agent contract 是否工作；
5. 测试表、精确失败原因、阻塞项以及用户需要作出的决策；
6. 下一阶段工作范围、建议优先级，以及如何复用 Blender portable SDK 与 Gold Standard；
7. 现有规划和实际相比的变更、已知限制，以及未完成内容。

# 11. 执行纪律

- 先检查环境和代码，再实现；依赖与类/方法名以真实源码为依据。
- 优先最小、可测试、可维护的代码与 docs，不扩张范围，不重构无关项目。
- 所有 SDK 工作都以未来 Coding Agent 可调用、可验证、低上下文成本为设计原则。
- 不更改用户已批准 Blender 输出，不在同一工作区强制双向同步 .blend 和 USD。
- 未经确认不引入外部艺术资产；不随意下载大型额外依赖、付费 renderer 或使用模型 API。
- 网络/构建/许可等阻塞时尽可能完成独立工作，并明确指出不能通过的 gate。
- 不执行下一 Phase；请提交 Phase 0 报告、实际证据、所有未通过 gates 与 Phase 1 backlog，等待用户确认。

参考上游（使用实际 pin 版本对应文档）：
- OpenDCC：https://github.com/shapefx/OpenDCC
- OpenDCC 发布说明：https://forum.aousd.org/t/opendcc-is-now-open-source/2448
- OpenUSD：https://github.com/PixarAnimationStudios/OpenUSD
- OpenHands Software Agent SDK：https://github.com/openhands/software-agent-sdk
- OpenHands SDK/Agent Server：https://docs.openhands.dev/overview/introduction
- Strands Agents SDK：https://strandsagents.com/docs/user-guide/sdk/multi-agent/agents-as-tools/
