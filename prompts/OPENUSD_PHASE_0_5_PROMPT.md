# Hitchcock OpenUSD AI-Native DCC — Phase 0.5
## OpenExec Feasibility & Compute Architecture

版本：v1.0 | 2026-12-25 | 执行者：Codex | 首验平台：现有 Ubuntu Linux x86_64 / RTX 3080 Laptop 16GB  
配套新版路线图：`ROAD_MAP.md`（v0.3）

**本次必须完成真实 OpenExec 构建、实际自定义计算注册、依赖与增量缓存/失效实验、专业计算库接入和 USD/视口纵向验证，而不是编写调研报告、自己实现一个假 OpenExec 或提前建设完整 SDK/调度平台。** 用户已确认新的产品研发方向，先安全冻结已审核 Phase 0.4；完成 Phase 0.5 后提交可复现的阶段报告，等待人工验收，不自动推进 0.6。

---

# 1. 最新产品目标、阶段边界和本阶段需要回答的问题

Hitchcock 的首个产品调整为可独立安装、运行、发布的 AI-Native DCC，以 OpenUSD 原生场景、独立专业 DCC SDK、计算、可审查 Agent 创作和基础物理模拟为核心。Film 延后为第一方专业扩展/独立产品，HGR 为可并行研究的渲染方向，不是 Beta 前置。DCC Core 禁止依赖 Film IR、Sequence/Shot、导演/剧本/角色领域类型。现有实验不返工，也不删除历史影视研究证据。Phase 1 前仍由 Codex 开发和验收旧沙发，不开展真实产品 Harness 或 OpenHands 集成。

| 阶段 | 目标 |
|---|---|
| 0.0–0.4 | 已完成基础：OpenDCC、原生 Qt6/OpenUSD/ABI、Unified USD Core、专业计算库验证 |
| **0.5** | **本次：OpenExec 可行性、普通执行器对照、依赖/缓存/失效、计算结果交付、架构选型** |
| 0.6 | DCC SDK Foundation & Generic Authoring：通用发布、SDK/项目/算法身份分离、Capability Registry、Project Type/Extension 最小合同、Render/Physics Job 接口 |
| 0.6R | Render Backend Selection：短期 OVRTX、原版 Cycles Hydra 隔离 A/B，用户确认单一正式后端 |
| 0.7 | Geometry SDK |
| 0.8 | Material, Lighting & Camera SDK |
| 0.9a/b/c/d | General USD Project / 本地 Git / 物理渲染 Runtime / Newton + Warp Simulation Runtime |
| Phase 1 | 旧沙发完整 DCC 纵向基准，Codex 执行，基础布料对照 |
| Phase 2.1–2.3 | 独立 Application Shell、第一方 Extension Manager、Strands/OpenHands、AI Authoring & Review |
| Phase 3.1–3.3 | 赛车、复杂环境、DCC Competitive Benchmark |
| Phase 4 / Beta | 产品化、首个 AI-Native DCC（含基础物理模拟） |
| 后续 | Film、HGR、复杂物理/角色/特效及其他扩展 |

本阶段重点回答：

1. 锁定 OpenUSD 26.11.1 中真实的 OpenExec API 是否可以在本机独立构建、注册并运行？
2. 当参数发生变化时，OpenExec 是否能在同一个计算系统中仅失效和重新求值相关节点，无关节点复用真实缓存？
3. 普通 C++/Python 函数与 OpenExec 的职责、代价和适用范围分别是什么？是否能复用同一个专业几何计算核而不是重写两套算法？
4. OpenExec 的计算结果如何由 USD Core 和视口消费？是否能够直接经 Hydra/SceneIndex 消费，或者当前更适合显式输出标准 USD？这是两个不同的 Gate。
5. OpenExec 是否意味着必须采用长生命周期 Stage/System，如何考虑跨进程、并发/缓存、取消、过期 Revision 和原生构建身份？避免重做 Phase 0.3/0.4。
6. 最终选择引入 OpenExec、有限使用、暂缓或否决，应基于实测；不能为了体现成功而替它手动实现缓存失效模拟，也不预设其一定进入正式产品。

## 1.1 允许范围

- Phase 0.4 的选择性冻结及后续架构决策文档。
- 独立研究构建、锁定候选源代码/依赖/构建身份、实际 OpenExec API 和测试。
- 简单程序化 USD 参数对象、真实 schema/computation plugin、普通计算对照、阶段实验代码及负测。
- 用 Phase 0.4 已验证的一个几何计算库（优先 OpenSubdiv 或 libigl）完成真实计算核桥接，小规模参数化网格与独立 artifact。
- 临时 read-only UID/Revision 输入、独立任务目录、候选 C++/Python Driver（必要才写小桥接/CLI），不发布到真实项目。
- 在原工作台/候选 Storm 实测标准 USD 输出；单独审计并尽力验证直接 Exec→Hydra 的路线。
- 落实 CPU/线程/内存测量、低负载与并行计算下 GUI 回归、FAIL/BLOCKED 的复现证据和下一阶段明确决策。

## 1.2 本阶段不做

- 不升级 OpenUSD/OpenDCC/Qt/Python/TBB 或改现有正式构建、包、运行时锁；不把 OpenExec 和 Phase 0.4 的 MaterialX 候选合并；不修改 PySide6/Qt ABI。
- 不实现完整 SDK/正式 Capability Registry 重构、通用发布协议、新项目 schema、完整插件管理器/GUI 或生产计算调度器；这些分属 0.6、0.9、2.1。
- 不引入 Warp、Newton、CUDA/驱动、OVRTX、Cycles、HGR 或其他新大型专业库，相关实际专项在 0.6R/0.9d；仅记录清晰边界。
- 不开发沙发最终模型、Film IR、Sequence/Shot 或真实 Agent/Harness/OpenHands；不调用真实付费模型/API，不外传资产、源码、密钥。不依靠 bpy/Blender 正式运行时，不引入外部贴图、模型。
- 不为了复杂度制作 Hydra 2 前端、全量 SceneIndex 插件、节点编辑器；若直接消费不可用，写 clear blocker 和未来需要最小 adapter，标准 USD bake 路径仍实测。
- 不无依据重写大量上游代码，不对普通计算额外创建一套 Agent 工具目录；不制造空架构。
- 不使用 sudo/全局安装/下载大模型/改变驱动，不改以前发行或标记的安装目录，不擅自删除旧数据。需要重大新依赖/许可/大幅重编且无法隔离时，事先说明并请用户决定。
- 不将测试断言改弱、隐藏失败、随意延长超时、用预制截图冒充实际结果、用另一个路径/渲染器默默 fallback 后标原 Gate PASS。

---

# 2. Task 00 — 进场核对、冻结 Phase 0.4（强制）

## 2.1 实际仓库、源和前阶段证据

已知本机源码仓库：`/home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab`，工作区可能不同，以 Git 根、实际文件和 AGENTS.md 确认。Prompt/ROAD_MAP.md 所在文档目录不是源项目根。找不到真实仓库、前阶段源码或证据、无法确认 Git 基线时暂停；不要在同名目录误操作。

先阅读：
- `AGENTS.md`、README、ROADMAP、ARCHITECTURE、RUNTIME_MANAGEMENT、COMMUNICATION_PROTOCOL、AGENT_HARNESS、INTEGRATION_GUIDE、CURRICULUM、VERSIONS、EXPERIMENTS、THIRD_PARTY、CODING_LAB、ASSET_AUTHORING。若提供新版 ROAD_MAP.md，作为后续范围的用户批准规划；旧阶段历史不被覆盖。若文档未放进源码仓库，本 Prompt 的阶段表及范围仍足以执行 0.5，只在报告注明缺少完整新版文件，不擅自重新生成其历史内容。
- `reports/PHASE_0_3_REPORT.md`、`reports/PHASE_0_4_REPORT.md`、`reports/phase-0-4/{delivery,checksums.sha256,native.sha256,freeze.json,local-files.json,gates,full.log,failures.log,timeout.jsonl}`（按实际存在的文件读取）。
- `docs/architecture/UNIFIED_USD_CORE.md`、`COMPUTE_CANDIDATE.md`、原生构建/发行与回退文档；`docs/sdk/CAPABILITY_MAP.md`、`CAPABILITY_REGISTRY.yaml`、`COMPUTE_DECISIONS.md`、`COMPUTE_EVIDENCE.json`；`experiments/compute04/README.md`、`geometry.cpp`、`pilot.py`、candidate/build/viewport/identity/negative 脚本。
- 原 native lock/build scripts/runtime manifest/upstream pin、`src/hitchcock/dcc/{contract,authoring}.py`、gateway、sdk_identity、Studio 本地 adapter、`tests/test_compute04.py` 和既有旧协议测试。实际目录以代码确认并记录。
- 已知 OpenUSD 源码在 `.lab/src/usd`（可能为已验 hash 的源码解包而非 Git clone）；核对源归档与锁、源码身份、构建参数、安装前缀，不只根据目录名猜版本。

下列是 0.4 报告和只读审核得到的历史基线，**不得抄成 0.5 新测结果**：

| 项目 | 已知基线 |
|---|---|
| Git | 分支 integration/opendcc-phase0，phase-0.3 commit fe905c865604aa75e00caf66b7fc770806de498e；0.4 未提交/tag。阶段开始时再核实 |
| OpenUSD | v26.11.1，源 pin 96c1989167d2aaab5bd34627f32a321a6b79866b |
| OpenDCC | dev 270d2f69f8e74541662cb548473f9b0f62d7fdb0；subtree tree 0c5685fd6dfaa937084b4925a460016e5919d0f1 |
| 正式 Native SDK | usd-v26.11.1-ec284aa60e6c60ce，.lab/h/sdk；Clang14、C++17、Release、libstdc++ ABI=1；Qt/PySide6/Shiboken 6.8.3；CPython 3.12.16 |
| 原计算库 | Eigen 3.4.0、libigl 2.5.0（EIGEN_MPL2_ONLY）、OpenSubdiv 3.6.1、Embree 3.13.5；TBB 等以 native lock 为准 |
| 正式 CMake | PXR_BUILD_EXEC=OFF、PXR_ENABLE_MATERIALX_SUPPORT=OFF；0.4 单独 MaterialX 候选为不同 SDK 身份，Exec OFF |
| 0.4 结果 | C40–53 14/14；167 pytest；110 SHA256；97 历史 capability ID、61 Gap，9 数值测试覆盖 14 ID 引用，未正式迁移 |
| 已有图形纵向 | v2 R1 权威输入（Tile X=.25），6 级 Catmark 4225 点/4096 面、163167B USDC；独立 verify、usdchecker、Workbench 实拍；未正式发布 |
| 已知风险 | C52 GUI 并行编译期间 author.publish timeout，原时限独立复测成功，根因未确认；SDK Build ID/Project identity 耦合；未开放任意几何发布 |
| 发行 | 0.3.0 既有 stage/TGZ/DEB，保留 0.4 审计摘要；不要重打包冒充新发行 |

## 2.2 选择性冻结

- 首先 `git status --short`、HEAD、branch、已有 local tags、`git diff` 和 stage index，记录非 0.4 工作。若已有用户 staged 内容，不将其混入本次 commit；无法安全隔离则报告阻塞。不擅自 reset/stash/clean。
- 实际执行 0.4 的 `sha256sum -c reports/phase-0-4/checksums.sha256` 与 native/source/发行摘要检查（按现有脚本路径、格式）；若本机大文件不在 Git，按 local-files index 核存在/大小/哈希，区分产品资产与 .lab 临时构建。必要时重放生成。0.4 历史报告记录的混合文档工作树哈希与 0.3 tag 不同是已说明的情况，不通过改旧清单制造通过。
- 对 `delivery` 白名单逐项审查，并与 git diff 对照。只 stage 0.4 已验收的源、实验、测试、文档、报告及轻量证据；混合文件按确认的阶段相关 hunks，保留其他编辑。不要 `git add .`、提交秘密/大二进制/虚拟环境/.lab、旧无关 desk/agents/v0.3 实验或用户配置。
- 复核 staged diff，创建独立 commit 和本地 annotated `phase-0.4` tag（如果标签已存在，查 identity 与证据；正确则复用，不重建；冲突时停止并报告，不移动 tag）。不 push。记录 commit/tree/tag object、staged 清单、前后状态及其他变更是否原样保留。
- 如 checksum/source 不吻合或无法确认授权的阶段内容，停止冻结并报告；不要把错误 snapshot 当作已验收基线。
- 后续 0.5 研究交付不自动 commit/tag；待用户验收再冻结。只读基线及回退使用已有 tag/release 或单独 worktree，不覆盖原项目。

## 2.3 回归入口

用已有命令做当期 smoke：当前 native SDK identity、主线 import/CLI、Phase 0.3 author.read/history/publish/rollback（新独立 fixture）、Phase 0.4 普通 geometry probe、旧 Workbench/Storm（有显示/GPU）及定向 pytest。保存实际 stdout/stderr、退出码、耗时、环境；本阶段最后复跑完整测试。记录并保留任何既有失败，不以 167 历史数字顶替实际新测试数。

---

# 3. Task 01 — 源码能力调查与产品边界 ADR

## 3.1 OpenExec 源码证据（当前实际版本为准）

优先以锁定的本地官方 OpenUSD 源码，而不是网络最新版本或 LLM 猜测为权威，必要时查与版本匹配官方资料。

上次只读检查确认源码存在以下真实入口（本阶段再次核实版本及内容）：
- `cmake/defaults/Options.cmake` 中 `PXR_BUILD_EXEC`；`pxr/exec/` 中 exec、execUsd、execGeom、execIr、esf/esfUsd、ef、vdf 等。
- `pxr/exec/execUsd/docs/overview.md`、`tutorial1ComputingValues.md`、`tutorial2DefiningComputations.md`；`extras/exec/examples/{computingValues,definingComputations}`。
- `pxr/exec/execUsd/{system.h,request.h,cacheView.h,valueKey.h}`、`pxr/exec/exec/registerSchema.h`、对应 type registry、context、diagnostics。源码出现 `ExecUsdSystem`、`ExecUsdRequest`、`ExecUsdCacheView`、`BuildRequest`、`PrepareRequest`、`Compute`、`ChangeTime` 与 `EXEC_REGISTER_COMPUTATIONS_FOR_SCHEMA`，但具体签名、输入注册/类型、可见性、异常和生命周期须按锁定源码使用。
- `pxr/exec/execUsd/testenv/testExecUsdRequest.cpp`、`testExecUsdInvalidation.cpp`、`testExecUsdRequestInvalidation.cpp`、`testExecUsdCallbacks.cpp`、`testExecUsdRecompilation.cpp`、`testExecUsdRequestExpiration.cpp`、`testExecUsdCycleDetection.cpp` 等真实上游样本。
- `pxr/usdImaging/usdExecImaging/`（CMakeLists、plugInfo、stageSceneIndex、adapterRegistry、computedDataSource、geomXformablePrimAdapter、irXformablePrimAdapter）。源码存在不等于当前 OpenDCC host 自动使用、所有自定义 Mesh 属性可直接交给 Hydra。调查实际启用条件、SceneIndex/plugin 链、数据源/adapter 支持和 host 缺口。

形成简短矩阵：API/模块、公开/内部/实验、源码位置/版本、C++/Python binding 情况、新 schema 或已有 schema、线程/notice/callback/持久性、已实际执行/未执行、对产品影响。若无 Python binding，不是假造 `pxr.Exec`；优先独立 C++ probe/CLI，Python 只做普通对照、驱动、标准 USD IO。不为本阶段开发广泛自定义 bindings。

必须区分：
- OpenExec：计算请求、依赖编译/求值、缓存、失效；不等同 USD Composition、UsdAttribute authored value 或事务；
- Native Compute：纯专业计算核、输入输出明确定义，可独立普通调用；
- USD Authoring：Stage/Layer/权威数据、CAS/发布/回退；
- Hydra：消费标准场景或明确被支持的 computed data source；
- Newton/Warp：未来独立时步求解/数值核，GPU 生命周期非 OpenExec 普通函数的隐含副作用；
- Render Runtime：未来单一物理渲染后端及 AOV，Stage 输入/独立任务，不在此阶段引入。

## 3.2 ADR（不开发完整插件）

新增一个简洁的 ADR，例如 `docs/decisions/phase05-dcc-platform-boundary.md`，明确：
1. 首个产品为 General USD AI-Native DCC；Standalone USD 与托管 General Project 后续分别支持；Core 禁止依赖 Film、Shot、Sequence 等业务。通用 timeCode、Camera、动画、任务事件序列仍合法，不得因词名删除。
2. Film 后续通过第一方 Application Extension 注册 Project Type、UI Action/Panel/Workspace、Agent、Skill、Tool、Worker；Extension host 管生命周期/Harness 管 Agent/Skill/Tool。Beta 不开放第三方插件市场。现阶段只明确边界和将来注册点。
3. Compute 合同可由普通函数调用、OpenExec 候选、未来 Simulation/Render 等独立任务 backend 按适用语义接入。不要把有状态时间求解和有副作用发布/渲染伪装成纯缓存函数。
4. 0.6 分离 Native Build ID、Project Protocol/Schema Version、Compute Backend Identity；保持 0.3 v2 的实际严格匹配行为，本期不得绕过 BAD_PROJECT 或假造新 build 身份。
5. 0.6R/0.9d 后置独立 probe 及 Beta P0：OVRTX/Cycles 二选一、Newton/Warp 基础模拟。记录未来 GPU 共享、许可与依赖风险，不实现这些库。
6. 按实际 repo 采用新路线图的安全放置/引用方式，保留混合 ROADMAP 和 ARCHITECTURE 中历史证据与无关用户编辑。不要整文件覆盖。

---

# 4. Task 02 — 先独立构建真实 OpenExec（不修改正式 ABI）

## 4.1 研究构建

推荐可复现目录：`experiments/compute05/`（可提交实验源码/runner）、`.lab/compute05/`（候选 build/install/独立工作区/大产物，不提交），报告于 `reports/phase-0-5/`。实际布局按项目约定调整，并记录。

以 0.4 已有 candidate.sh、正式 native lock 和 0.2 构建方式为例，使用**同一锁定 OpenUSD 26.11.1 源与相同原生依赖、编译器、C++/ABI、Python/TBB/OSD、编译优化及已知修复**，唯一主要功能变量是 `PXR_BUILD_EXEC=ON`。保持 `PXR_ENABLE_MATERIALX_SUPPORT=OFF` 与正式产品 baseline 一致，不从 0.4 MaterialX candidate 叠加修改。测试选项等为研究额外变化，明确列 diff。
- 新建独立构建、安装、plugin 资源路径；不能复用/覆盖正式 `.lab/h/build-usd`、`.lab/h/sdk`、既有 candidate feature/sdk 或发行包。
- 固定实际安装前缀；记录完整 cmake configure、CMakeCache 关键项、Ninja 命令、源码/diff、编译器、依赖 SONAME、CPU 内存/磁盘、失败及恢复。用适当 jobs 限制，避免与 GUI regression 同时大量编译；如失败，按既有锁最小修复候选、记录并说明，不改系统全局环境。
- 独立路径的 setup/env wrapper 使用清理后的 PATH/LD_LIBRARY_PATH/PYTHONPATH/PXR_PLUGINPATH_NAME 等；不把候选库塞入正式 OpenDCC 进程，也不使正式 Python import 候选同名 pxr。
- 若无现成源码或不匹配，按既有 pin/归档与 SHA256 获取或重放，不允许下载其他 OpenUSD 主版本规避。
- 记录 candidate build_id 为独立身份（清晰命名如 research-exec-...，通过实际项目身份计算/manifest），不要伪造旧 Build ID。列新增模块、链接图、动态加载实际路径、ABI、RPATH、单套 libusd/pxr/TBB/OSD。用 ldd/readelf + 运行 maps 证实不是只看到 include。
- 明确正式仍 EXEC OFF；0.4 独立 MaterialX 候选保持不变。

## 4.2 上游最小真实验证

至少运行实际上游相关测试或官方最小例子：
- request/compute、value invalidation、callback、recompilation/expiration 中相关用例；
- 至少一项 time 或 cache 的真实上游运行；若可用运行 cycle/结构失效负测。
优先按源码 CMake 注册的准确目标与 testenv 资源构建、执行必要测试，无需编译上游所有测试。若启用完整 tests 代价很大，在独立 test build 或小 test harness 按官方示例重放（注明不同于正式 upstream suite），不可将自写测试冒充上游测试。
- 输出每项实际 test target、命令、身份、退出码、数量、失败原因；有实际 exec callback/result，不仅是动态库编译成功。
- 若 OpenExec 构建/API 失败：保留最小复现、依赖与版本证据，继续能执行的普通执行器/回归和 ADR，对相关实验标 FAIL/BLOCKED/NOT_RUN，停止正式引入，等待用户选择。不得引入替代自制图引擎宣称 OpenExec PASS。

---

# 5. Task 03 — 真实自定义计算：依赖图 + 细粒度失效

## 5.1 最小 fixture

使用完全程序生成的标准 USD 试验场景（独立新目录；可参考 0.4 Tile，但不是修改已发布项目）：
- 一个参数化平面矩形（局部 XY、Z=0，点逆时针；Y-up、m、24/24 timeCodes），custom 参数 width=2.0 m、height=1.0 m，初始 X 平移 0.25 m（Y/Z 为 0）、独立 color 或 weight。对象可使用小型应用 API schema/自定义研究 schema（不改 UsdGeom 通用 schema、不假装现行普通 Mesh 自动有 computation）。研究资源独立于正式产品。
- 一个独立 Marker，含自己的 scalar weight/color 或其他属性，注册独立可求值分支。至少一个完全不被请求的无关属性。
- 后续必要时另建极小 3D cuboid 测宽高深，不增加本初始四角图的复杂度；不要求完整 3D 建模。
- 所有属性实际写入 USD，使用官方可验证的 typed schema/plugin metadata，按锁定版本 `EXEC_REGISTER_COMPUTATIONS_FOR_SCHEMA` 等实际机制注册。用真实 OpenExec value key/request 获取结果，记录 schema token、Plug 发现、精确 loaded library。禁止在 callback 中读取未声明的 Stage 全局属性绕过依赖；需显式列出输入。不要让 callback 写 Stage 或触发 GUI。

候选计算图（名称为研究语义，不是强制 API 名称）：

```mermaid
flowchart TD
  W[width] --> P[computePoints]
  H[height] --> P
  P --> B[computeLocalBounds]
  P --> G[optional professional geometry kernel]
  B --> WB[computeWorldBounds]
  X[transform] --> WB
  M[Marker weight/color] --> I[computeMarkerValue]
```

每个实际计算 callback 使用线程安全 diagnostic counter（例如 atomic）记录运行次数，按 node + prim + request/run 归因，避免因计时或日志错误影响求值。无关分支必须实际被请求并在第一次求值中计算，否则“零次数”不能证明缓存复用。以真实 OpenExec 的 invalidation callback/诊断（如可用）辅助证明，不能凭自己手工比较参数模拟失效。采集插件注册次数、Prepare/Compile/Schedule 及 Compute callback 次数，区分它们。不得使用外层 Python memoize/cache 伪装 OpenExec 自身命中。

## 5.2 普通执行器和独立数值 oracle（强制）

- 普通 Python（遵守仓库 AGENTS.md）读取同一 USD fixture，显式 alpha/width/height/transform 计算四角、局部和世界 AABB，独立解析式 oracle；同时有普通 C++/相同共享计算核直接调用对照。
- 点：`(-w/2,-h/2,0)`、`(w/2,-h/2,0)`、`(w/2,h/2,0)`、`(-w/2,h/2,0)`，索引 0,1,2,3；local bounds 从点真计算，world bounds 按本实验纯平移求得，明确不声称适用于任意仿射下精确包围盒。
- 实际 compare 采用有依据的类型/数值容差（单精度几何建议 1e-6 m，double 解析值更严格；在测试前约定、报告依据，不为通过任意放宽）。索引/点序/拓扑/路径精确，浮点有限/单位一致。
- 普通执行器无 OpenExec；每次需要计算时执行真函数，若另做内容缓存或优化作为明确标识的第三对照，不混入 baseline。独立 Python oracle 不调用 Exec 输出作为期望值。

## 5.3 一次真实长生命周期运行（主要验收）

在同一个 `ExecUsdSystem`、同一实际 Stage 和适当复用 request 生命周期内执行编辑/Compute；若某事件使请求不可用，按 API 合法重建 request 并记录原因。不能每个参数编辑都新建整个 Stage/System 再声称增量。每步记录输入、返回向量、真实节点计数 delta、value/time invalidation 回调及状态、是否重编、预期与实际结果。只请求/读取已声明图，确保 first compute 执行所有被观察分支。

| 步骤 | 实际编辑/动作 | 期望数值与求值行为（假设图和已声明依赖支持，应由实测证实） |
|---|---|---|
| S0 冷启动 | w=2,h=1,tx=.25, Marker=初始；请求全部 | points 4 个；local X [-1,1]，Y [-.5,.5]；world X [-.75,1.25]；所有有效分支首次执行 |
| S1 重复读 | 不编辑，复用真实同一 system/request 再 Compute/提取 | 数值相等；已缓存相关 callback 不应重复运行（检查真实 delta） |
| S2 改宽 | w 2→3 | local X [-1.5,1.5]；world X [-1.25,1.75]；points/local/world/依赖几何重新求值，独立 Marker 不重算 |
| S3 仅平移 | tx .25→.75，其它不变 | local X 不变；world X [-.75,2.25]；只重新求值依赖 transform 的分支，local points/bounds/本地细分与 Marker 复用 |
| S4 只改 Marker | 改独立 weight/color（有效 branch 输入） | Marker 数值改变并且该分支运行，几何、local/world bounds 均不变、不重算 |
| S5 无关属性 | 设置明确没有任何输入依赖的属性 | 所有已请求 node 数值不变，观察缓存与 notice；若结构性 invalidation 影响则明确区分 |
| S6 改高 | h 1→2 | Y [-1,1]，宽与 tx 不变；连带几何/包围盒；Marker 不重算 |
| S7 恢复值 | 将 w,h,tx 和 Marker 恢复初始（可拆步骤） | 回到 S0 解析数值；依赖正确失效，无关分支不受影响；不要求 OpenExec 必有跨历史值去重缓存 |
| S8 重复计算 | 固定值再请求多次 | 验证缓存、计数、结果一致 |
| S9 新环境重开 | 销毁旧系统并新进程/系统重开保存的输入 | 数值一致且冷启动重新求值（除非有明确外部 cache）；不把冷重建计算标成内部缓存 |
| S10 遇非法输入 | w<=0、NaN/Inf、缺失/错误类型属性等 | 受控错误或清晰诊断，无有效 output、无发布，后续合法输入/新任务可恢复 |

- 不硬编码“每个 callback 恰好一次”而忽略版本/调度细节。对于实际依赖相关分支，至少能证明重新执行与正确值；无关分支在稳定同一系统内应不执行或明确存在的版本限制。额外调用必须解释，不能用阈值隐瞒。对于 S5 先区分编辑已有非依赖属性的值与添加新属性导致结构 resync；后者不作为前者的无关 value-change 证明。
- 将 authored vs computed 独立核验：原参数 Stage 的 `UsdAttribute.Get()`/points 是否有 authored 意见？新的 computed 值只有 OpenExec request 可读，除非实际有官方桥接；禁止先 Python 重算并写 points 再当 Exec 自己更新。
- 验证至少一个 time-varying 输入（width time sample 或独立节点），按 `ChangeTime` 或锁定 API 求值于 Default / t1 / t2 / 同一时间、独立非时变分支；证明时间单位、实际值和失效行为。使用不同 stage/fixture 避免污染主表，区别时变与结构失效。
- 结构失效：最小测试删除/恢复 provider（或真实上游 request invalidation/expiration 对照）、新 request、新 Stage 生命周期，记录过期请求或安全重建，不使用失效的 CacheView/指针，不从 callback 重入 Compute。若 API 不允许并发编辑/Compute，禁止压测未定义行为；用串行 owner/消息队列实现实验边界。
- 每个步骤独立断言，保存机器 JSONL/CSV：run_id、stage_id、request_id、edit、timeCode、input_version、expected、actual、counter_before/after/delta（含 branch）、invalidated_keys/interval、compile/schedule 信息、wall time、错误/exit、实际环境 identity。数值输出不足以证明依赖正确，必须真实回调/事件计数。

---

# 6. Task 04 — 接入一个真实专业计算库（复用 0.4）

目的：证明 OpenExec 能调用真正的 Hitchcock 计算核心，而不仅是简单加法或直接写 USD。

优先路径 A：
- 将 0.4 已验证的 OpenSubdiv Far + PrimvarRefiner Catmark CPU 核心按最小可复用方式取出/适配（不要改冻结 0.4 证据；优先 shared function/header 或候选等价调用已验证算法，保留来源/许可/测试）。用 4 角单 quad、1 级作为最小探针，9 点/4 面，边界规则与 0.4 一致；可加 2 级或 6 级作为中等负载，达到报告已验范围才列对照。
- Input 来自真正 OpenExec `computePoints`/typed connection，而不是从外部偷偷传最终 points。只依赖 local geometry + topology + subdivisions/crease/options，transform/Marker 不重算本地核。
- 普通 C++ 直接调用和 OpenExec callback 调同一函数实现，并比较点数组、索引、边界、法线/面积、尺寸与解析约束；可同时用 0.4 plane 样例做重放。避免重复细分（bake 输出显式 subdivisionScheme=none，若未 bake 则另行声明）。
- 如果 OpenSubdiv 类型桥接当前 API 受限，优先备选 B：libigl 真实 boundary_loop/per_face_normals，双精度转换、拓扑/三角化/绕序/有限输入验证；普通调用与 OpenExec 真实 callback 同源。明确为什么 A 被阻塞、B 的能力边界，不伪称 A 已完成。
- 至少一个库必须真实进入求值回调，记录函数调用计数、使用的编译命令/链接映射（libigl/Eigen 为头文件，记录源码/header identity；OSD 为实际库 SONAME/path）。禁止调用系统未锁定库、手写 9 个顶点冒充 OSD、仅将先前文件作为结果。
- 记录可执行数值类型支持（Gf/Vt/Eigen 等逐元素转换、types/lifetime），不要假设布局相同。若返回数组 API 受限，使用经验证的实际类型/数据提取路径并记限制，禁止伪造通用自动转换。
- 负测：无效数组、索引越界、重复顶点、退化非有限、过大细分级别（预估点/面/内存，拒绝超预算）。回调纯计算、验证策略遵守 OpenExec 错误传播与线程限制，无异常跨不安全 ABI、不写权威 Stage。失败没有有效 artifact。
- 增加同一非沙发简易对象/多 Prim（例如第二个不同宽高的 quad）验证 ID/缓存不串，至少给出 S2 只改变 A 的专业核而 B 不重新计算的实际证据（若版本无法满足标限制）。

这只是候选 backend 可行性，不将本实验注册为正式 SDK capability 或产品 Agent Tool，不移植沙发全部专业计算。

---

# 7. Task 05 — OpenExec 结果如何交付给 USD / Storm

## 7.1 强制标准 USD bake 纵向实验（最低可用桥）

使用 Task 03/04 真实计算结果（不是从公式重新生成假结果）：
1. 建立独立实验 Stage，或只读 Phase 0.3 managed fixture 的明确历史 Revision（推荐通过原 `author.history` 取得验证过的 R1 root、base/closure hashes、SDK ID、relative paths）；在正式 SDK 进程定位/核验，不把旧索引送给异构候选偷换身份。各 proc 只访问允许的文件，原 managed index/层摘要一致。Task 03 的可编辑参数 Stage 是独立实验副本，不是不可变发布 revision。
2. Candidate Exec Worker 读取已验证输入，保持 parameter/computation output 明确区分，真实 Compute；复制结果到检过类型/数值/拓扑的 artifact（candidate 中间数组或 USDC）。Scheduler/driver 只能调度，不能秘密重算 OpenExec 计算值。
3. 独立 writer 将结果写为标准 UsdGeom.Mesh/points/faceVertexCounts/faceVertexIndices/extent/法线（正确 interpolation）、必要 xform/颜色/材质。声明是否 bake local/world、避免重复变换、是否应关闭重复细分、单位/轴/默认时间、相对依赖。不得改作者 Layer、覆盖历史哈希、绕开 0.3 严格事务。此处仅实验产物，不调用正式 author.publish 写真实算例。
4. 使用 candidate 和正式原 SDK 各自新进程 reopen 并独立检查几何、变换、extent、类型、拓扑、颜色/绑定、依赖，实际执行 usdchecker（按版本支持，记 warning 是否 blocker）；以原字节哈希验完整性，跨 SDK re-export 单独比语义/字节，不借新 hash 替换原发布记录。
5. 使用原 OpenDCC Workbench + HdStorm 实际打开第一次结果与 width 改变后的两份 standard USD 输出，固定机位、分辨率、颜色和设置；保存真实截图、实际 stage/prim/extent 标识及数字比较（如投影宽度/像素区域或 bounds），不能截图仅有 HUD/日志。比较 before/after 形状，确保处理的是 Task 03/04 真实输出；反复 reload/reopen 后核数值与 GUI。允许现有安全的 reload/reopen，明确其不是实时自动增量刷新。
6. 再变换并复用 local 几何结果，若可用验证对非相关颜色的编辑不会变动 mesh 拓扑/点；独立结果与原输入无污染，REVIEW_STATUS=未发布。

如果使用候选 usdview/Storm 做独立补充图像，独立身份环境运行；不得称候选安装等于正式 OpenDCC host 集成。显示/GPU 不可用标相应 BLOCKED，不用无 GUI 伪造视觉。

## 7.2 单独直接 Exec→Hydra 研究 Gate

在同版上游源码检查 `usdExecImaging`、相关 plugin/SceneIndex 实际启用方式，查适用的 geom/ir Xformable adapter 与其他已实现 schema。区分：
- A：纯 ExecUsdSystem computed value 可读；
- B：candidate 真实 SceneIndex/数据源能消费官方已支持的计算（例如变换，按实际版本）；
- C：自定义参数化 Mesh 的 computed points 能否直接经可用 adapter 被 Storm/实际 host 消费，**没有先写 authored points**；
- D：原产品 OpenDCC host 是否支持该链路（正式 SDK EXEC OFF，本期不替换它）。

尽量实现最小独立实测 B，若 C 有现成可复用路径则实际做，否则交付可验证的最小缺口（源码位置、构建选项、数据类型、接口、候选试验日志/失败），不编写全量自定义 SceneIndex 或重构 Hydra。针对 C 若声称 PASS，必须证明在输入属性编辑后没有手工 author points，真实自定义求值 callback、数据源/primvar 变化与实际图像对应；仅官方 transform adapter 成功不代表 Mesh 成功。

分别列 `direct_builtin`、`direct_custom_mesh`、`product_host_direct`、`standard_usd_bake_viewport` 的 PASS/FAIL/BLOCKED/NOT_RUN/UNSUPPORTED（若用 UNSUPPORTED，附 LOCKED 版本的源码/实际证据并映射总体状态）。禁止合并成一个“Hydra 支持 OpenExec”。**直接路径不是本阶段必须成功的前提；未知就诚实标记。** 但完成当前版本可复现审计与最小可行试验是必交付。普通标准 USD bake 才是本期可移植结果路径核心验证。

---

# 8. Task 06 — Compute 合同、缓存来源/身份及并发边界

依据本次实测和 0.4 COMPUTE_CANDIDATE.md，写候选决策文档（例如 `docs/architecture/COMPUTE_ARCHITECTURE.md`），区分试验合同、实际可用和 0.6 待正式化，不创立第二套永久 Registry。

## 8.1 三层职责与 cache scope

- Level 1：纯算法（普通 Python/C++/库）输入类型、数组、拓扑、数值与单位、确定性、版本、约束、错误；函数对 GUI、Film、Stage/Agent 无隐含引用；
- Level 2：ExecUsdSystem 依赖求值（同一 stage/system 生命周期、细粒度 value/structure/time invalidation，实际行为依据当前版本），普通执行器可独立运行；
- Level 3：Runtime/Job/Artifact/Authoring（计算所依据 revision、依赖闭包和运行时身份、任务状态、暂存、验证、审批、CAS、发布、回退）；本期只研究输入/临时输出，通用发布 0.6。

缓存讨论必须把 provenance 和 value key 分开：
- 来源：项目/Stage/Prim/Revision、完整输入依赖闭包/hash、time、layer/resolver、运行时 identity、任务／回放信息；旧版本来源不能被缓存命中重写。
- 纯计算 value key：实际相关有序数组、属性、类型/精度、坐标空间、单位、time（仅需要时）、变换（仅需要时）、算法/version/backend、参数/种子。不要把整个项目 Revision 当作所有纯函数唯一 cache key；无关 Marker/材质变化不应使可安全复用几何变成必重算。反之真实相关改变不能漏 invalidate。
- 本期真实 OpenExec 内部 cache 证据与未来跨任务持久内容缓存严格分开。不要求实现外部持久 cache/缓存服务器，不能声称 OpenExec 自动跨进程/重开复用。
- 纯几何/分析适于按需依赖求值；单次批量操作可更适合普通执行器；有状态物理模拟、发布、Undo、渲染等不是普通无副作用可 memoize 函数。GPU/Stateful worker 后续另行规范。
- 记录 cold/prepare/marshal/compute/cache hit/recompile/IO 与实时性能/开发复杂度。小样本不能外推复杂场景性能。

## 8.2 输入/Artifact/身份的纵向验证

复用现有 64 KiB IPC/RPC、v2 layer 及索引限制（0.4 为 16 KiB/4 MiB，实际代码核实）。大数组通过受信任务目录中版本化 file/artifact ref 交付，附 schema/media_type、长度、sha256、relative path、run_id、source revision、build/algorithm identity、状态。不要扩大现契约掩盖大数据问题。
- 对候选使用只读输入、单写者实验目录、超时/取消/失败不发布；计算不持项目写锁（检查 author.history Worker 已结束/锁释放）。
- 负测错误相对路径（绝对路径/穿越/软硬链接等）、大小/摘要不匹配、错误 schema、陈旧输出/重复 task id、目标被改动、来源/版本身份不匹配、进程异常/输出截断或超预算。按照可信本机边界验证，与恶意同 UID/跨机/真实 sandbox 另论，不冒称安全沙箱。
- 证明正式 Gateway 仍拒绝不匹配候选 build identity；在新合成目录或已批准 fixture 副本测试，原项目 index 与 hash 不变。可用 0.4 已有测试重放。候选只读兼容见事实证据，不冒称通用迁移。
- 如果当前无通用计算 publish，明确保持只读+未发布 artifact；用两个独立 Revision 的输入与结果 manifest 演示 stale（权威 Revision 变化时标记/拒绝提交候选），不伪造正式通用 CAS。写 0.6 合同建议：validate staging / verify closure、短锁 expected revision、atomic pointer、审查、恢复、外部依赖策略、保护 user overrides；旧 Build ID 与 project schema 如何显式迁移和回滚。

## 8.3 生命周期、执行线程及取消

- 记录真实 Stage 与 ExecUsdSystem/request/cache view 的所有者与销毁顺序；遵循源码所示 CacheView 不得 outlive 系统/请求、通知 callback 不重入 execute。输出值安全复制至 artifact，不跨 runtime 传裸 pointer/Vt 对象共享内存布局。
- 实验 worker 由主进程/CLI 管理，Stage mutation 与重求值按版本许可序列化，不将 GUI 主线程长时间占用；可用持久 subproc/明确 lifecycle 验证多次请求，若每次新进程仅证明冷启动，不宣称缓存复用。
- 实测等待/执行中至少一类取消（有条件时用专业核较重且可控负载）；记录 POSIX 终止、超时、退出码、临时 artifact 消除有效性、后续任务可运行，旧项目无改动。不声称 OpenExec 内部有细粒度抢占/GPU cancel，除非实际 API 和中途实测支持。
- 只做有限研究 driver，不创建正式常驻调度服务器、任务管理器或 Harness。记录未来跨进程 Stage snapshot/update、只读 revision、消息队列、取消/任务状态建议。

---

# 9. Task 07 — 性能及资源竞争（针对 0.4 C52）

## 9.1 同硬件/输入可复现测量

普通 Python/C++、OpenExec 的同任务对照（专业核同源；分别测 C++ 与 Python 调用/转换开销）：
- 冷启动/插件加载、request build/prepare、首次 Compute、无修改 repeated Compute、width 相关重新求值、transform-only、无关 Marker-only、跨 Stage 重开；
- 一项中等规模专业核（限制上下界，避免失控），至少 3 轮独立运行及足够重复采样（例如 30 次 warmed 操作/多组；不足说明原因），记录原始数据、p50/p95 或样本不足不算分位数、CPU time、wall time、peak RSS、线程峰值/实际 loaded libs、输出大小；
- 适当线程预算 1、4、默认（根据当前版本 env/compiler/runtime API 确认；如 PXR_WORK_THREAD_LIMIT、TBB/IGL 的实际限制，不能将 requested=4 冒充 measured=4），记录实际约束、线程数、OS/CPU/GPU、并发数、任务开销；使用相同环境区分 sampling callback 开销/计数日志和 benchmark run。
- 允许小实验中普通计算比 OpenExec 快；测量目标是证明 cache behavior、复杂度/适用价值，不预设性能倍数。不从 C++ 库 RSS 与整个 Qt 宿主 RSS 直接推断整体性能，也不把单次测量当基准稳定值。

## 9.2 GUI 与独立任务实际共存

0.4 有 author.publish 超时后单独重跑成功，不能认定已解决。先完成大量编译，重复旧 0.3 GUI/Worker publish/rollback baseline（用新独立项目）：
- 空闲 GUI/Worker 基线（至少数次，记录原 timeout 和 publish 延迟/状态）；
- 1 个后台候选计算 worker 及受控 2–4 个并发任务，在资源允许下采用锁定预算，与正常原 Workbench 小编辑/视口交互/publish/rollback 并行（不让两个任务修改同一项目、不混 ABI）。若必要做 heartbeat/timer/event 的最小观察，不开发正式 UI。
- 记录 GUI 实际事件、延迟/应用可响应、CPU/进程线程/内存/GPU（有可测工具才列）、RPC 超时、错误和经确认为正常的提交/回退；原项目只在独立测试 fixture 按既有协议操作。
- 不随意提高 timeout 或删除并行负测。若重现超时，保留 stdout/stderr、时序、进程资源与先后关系，区分编译资源压力、IPC、锁、线程池、显示等可证假设，进行一次控制变量复测后列出根因证据或未确认。若超时仍存在，本项标 PARTIAL/FAIL，0.6 明确资源治理入口；不能以低负载成功冒充高负载稳定。若实机无 GUI/资源则 BLOCKED，等待真实复测。
- 将观察范围限定本机、所测并发和确定算法；没有权限/实测就不声称跨平台或 GPU 模拟/渲染调度已完成。

---

# 10. Task 08 — 全量回归、上游更新能力与是否采用

## 10.1 回归与兼容

- 复查正式 native/source locks、OpenDCC subtree/overlay、Qt6 ABI、原发行 stage/TGZ/DEB 证据和前阶段历史项目 hash。保持不变。候选 build compare tokens/meta；不要把候选重编任务当成正式产品更新。不要求重新发布 0.5 安装包（产品二进制未变则复测原发行）。
- 执行仓库 full pytest，既有 0.4 为 167 pass，实际新测试数及 skip clearly；不得删除/修改旧断言只为 PASS。至少新增可重复 automated tests/脚本，覆盖候选身份、输入/回调事件/数值、真实专业核桥接、artifact/error、无项目污染。不将实际 C++/GUI probe 全部冒充 pytest coverage；运行单列命令。
- 重放 0.4 关键 geometry 与 candidate MaterialX 证据（可用 existing probe，不覆盖），原 v1/v2、作者冲突/rebase/发布/回退、旧 headless及实际 GUI/Storm smoke、发行只读与旧历史版本。全部记录实际命令/退出码；无法运行单列 NOT_RUN/BLOCKED。候选与正式 SDK 对照仅在各自干净进程。
- 上游更新：列本阶段源改动（优先只有 overlay/实验代码，无上游 diff）。如果需要修补源码，限隔离 candidate overlay、最小补丁及详细 upstream 原因/冲突风险；不替换 subtree pin。上游将来更新前重放真实 OpenExec API/测试、schema/plugInfo、SceneIndex、Qt/GPU 与 ABI 矩阵。不得伪称已合并最新上游；本阶段不做大规模 subtree 更新。
- 可提交轻量源码、测试、锁和真实日志/截图、摘要；大 build/cache/test artifacts 按 .lab / local-files index 记录，不 commit、不覆盖之前报告。

## 10.2 Decision Matrix（实验后填实测）

对普通执行器、OpenExec（实际支持在 scope）、直接 Hydra 消费/显式 bake、未来物理模拟和渲染任务逐类填写依据：
- 简单参数化几何、局部/世界 bbox、独立分析；
- 阶段 0.4 验证的 OpenSubdiv/libigl/Embree；哪些实际接入，哪些仅候选；
- MaterialX（尚未合并 Exec 候选），USD/MaterialX graph 与几何依赖；
- 时间相关 animation、状态式模拟（Newton/Warp）、渲染（OVRTX/Cycles）各自的不同语义；
- Graph 编译/失效/缓存生命周期、弹性/重启、多进程代价、用例规模、测试维护。
每项列“建议采用/有限试用/保持普通函数/后置”、证据、缺口与 owner。给出 3 种可能路线：
1. **Adopt**：关键图、专业库调用、细粒度缓存、正确性、标准 USD 输出及回归有真实证据，且宏观复杂度可接受；建议 0.6 以隔离兼容验证逐步纳入正式 build，普通函数保留。
2. **Limited**：关键计算可用，但无关缓存/类型/生命周期/直接消费/资源治理部分受限；仅选用有证据的场景或暂维持候选。直接 Mesh→Hydra 不通过本身不阻塞选择显式 bake；报告实际局限。
3. **Defer / No-go**：无法构建/注册、依赖或正确性不满足、维护/性能代价不适合产品；有复现和 ordinary fallback，明确需要用户批准才能按普通执行器继续 0.6；OpenExec 本身不标 PASS。
无论采用与否，不能宣称“所有 DCC 计算应直接进入 OpenExec”“自动缓存跨项目/进程”“物理模拟由 OpenExec 替代”或“已经是生产 SDK”。对 MaterialX + Exec 合并、运行时升级/项目兼容迁移、完整 0.6 通用发布和 Extension 合同给出具体输入，暂不执行。

---

# 11. Gate 清单（必须逐项写入最终报告）

Gate 使用 `PASS | FAIL | BLOCKED | NOT_RUN | PARTIAL`，依据真实证据。直接成品支持与研究候选分列。以下 E50–E65 是验收 Gate ID，不同于历史错误类别 E01–E12。

| Gate | 验收内容 | PASS 的最低证据 |
|---|---|---|
| E50 | 0.4 证据/安全冻结 | 0.4 checksum、delivery 审核、合法 commit/tag 及非目标编辑保留；原 native/发行 identity 不变 |
| E51 | 源码/架构边界 | 实际本地 OpenUSD API、注册/类型/notice/生命周期及 usdExecImaging 审计，ADR、DCC 与 Film/后续插件/Physics/Render 分离 |
| E52 | 真实候选构建 | 锁定 26.11.1，Exec ON、正式 MaterialX baseline OFF，独立 Build/Install、插件加载、真实库映射、原 SDK 不变；候选 identity |
| E53 | 上游最小运行 | 实际 request/compute/invalidation/cache 等版本匹配测试或官方例子与退出码，区分上游 suite 与复刻 |
| E54 | 自定义计算 | 真实 schema、plugin 注册、width/height 等 USD 输入与图中真实 callback/result；独立普通 Python/C++ oracle 比较 |
| E55 | 依赖与缓存 | 同一 Stage/System 依次 S0–S8 数值、真实 callback delta、正负依赖；不手动全图重建，不用外层 cache 冒充 |
| E56 | 时间、结构、生命周期 | 时间单位/timeCode 正确、time sample、request expiration/rebuild 与重开冷启动、无悬空数据；错误恢复 |
| E57 | 专业计算库桥接 | OSD 或 libigl 真回调调用与普通同核对照、至少一项局部/无关缓存/第二 prim 复用及边界/非法输入 |
| E58 | 标准 USD 数据交付 | 真 computed artifact、独立 writer、双 SDK 新进程 reopen、真实 usdchecker、原 managed revision/hash 保持 |
| E59 | 原 Workbench 视口 | 实际 before/after 图像和数值对照，明确 reload/reopen，未发布；无 GUI 则 BLOCKED |
| E60 | 直接 Hydra 调查 | 源码/adapter/实际隔离试验及 B/C/D 各自状态。此 Gate 是调查完整性，不能把 B 或 bake 通过冒充 C/D 通过 |
| E61 | Artifact/身份/负测 | 传 file/ref 而非大 RPC、错误/过期任务拒绝、旧项目拒绝外来身份、失败不修改权威数据 |
| E62 | 资源/性能及取消 | cold/warm/invalidation/普通函数对照、实际线程/耗时/RSS、后台任务取消/超时后恢复、真实原始数据 |
| E63 | GUI 并行回归 | 控制变量空闲/后台 CPU 任务实测、保留 0.4 超时证据，记录延迟/失败与未确认根因；无超时仅限所测规模 |
| E64 | 全量回归/上游边界 | 新旧 tests、Phase 0.4 compute、旧 v1/v2、实际 GUI/发行及 native lock 证据；无 upstream/product 隐式变更 |
| E65 | 交付与决策 | 完整重放、证据摘要、readiness、Adopt/Limited/Defer 和 Phase 0.6/0.6R 输入、未验证项；停止 |

特别要求：
- E60 的调查可 PASS，但其内部 `direct_builtin/direct_custom_mesh/product_host_direct` 分别实报，不必全部成功。其他核心 Gate 不得以条件备注把 FAIL/BLOCKED 统计成 PASS。
- E63 记录未确认根因是诚实状态。若受压下仍超时，该 Gate PARTIAL/FAIL，不能宣称已解决。只有真实合格实验才 PASS，并限定资源规模。
- 若 E52/E54/E55 等核心研究失败，整体不得称 OpenExec 可用；仍允许输出普通计算和主线完整回归，建议暂停/有限采用，交用户审批。不要因用户希望技术通过而造假。
- 本阶段不要求修改产品 native SDK、实现完整 0.6、Newton 或 renderer；这些状态保持“未进入/未验证”。

---

# 12. 交付物、可复现性与最终停止点

建议路径（若仓库现有约定不同，说明实际路径及等价文件）：

```text
experiments/compute05/
  README.md                  # 从锁定源码/干净环境重放
  CMakeLists.txt             # 独立候选实验
  candidate.lock.*           # 真实候选构建身份、来源/依赖、标志
  build*.sh / run*.sh        # 可重复、明确 exit code
  schema/ / plugin/          # 必要的真实研究 schema + plugInfo
  graph*.cpp                 # 注册、计数、request、依赖、负测
  plain*.py / plain*.cpp     # 普通对照，Python oracle
  geometry*                  # 复用专业核与注意事项
  bake* / verify* / viewport* / stress*
tests/test_compute05*.py      # 合理的自动化、真实独立 probe 集成
docs/decisions/phase05-dcc-platform-boundary.md
docs/architecture/COMPUTE_ARCHITECTURE.md
docs/learning_notes/phase-0-5-openexec.md
reports/PHASE_0_5_REPORT.md
reports/phase-0-5/
  delivery
  checksums.sha256
  entry / exit / freeze.json / source / native identity
  gates / failures.log / commands / events.jsonl
  candidate-build / upstream-tests / plugin-maps
  graph-counters.jsonl / expected-actual / timing raw
  artifact manifests / local-files.json
  viewport before-after / imaging evidence
  negative / gui stress / full tests / release verification
.lab/compute05/               # 独立 build/install/cache/big evidence，不入 Git
```

文件清单名称是建议，禁止为了满足名称制造空日志。报告引用真实文件、真实命令、退出码、版本、重现步骤；源与小型可重放样例随交付保存，大型构建/截图（按现有策略）附哈希/长度/本地路径索引，不提交 secrets、模型下载、个人配置、冗余二进制。

`PHASE_0_5_REPORT.md` 必须包含：

1. 日期/实际平台、进入与退出工作树、0.4 Git commit/tree/tag、校验及旧发布保护。
2. E50–E65 逐 Gate 判定和证据，总体状态及实际测试数、skip/fail 数。保留所有失败（含首次错误、修复与复测），不可用“全绿”遮盖候选限制。
3. 真实 OpenExec API 源位置、候选构建、正式/候选身份/动态库、注册方式和 upstream 实测。
4. 图、参数与数值对照表、S0–S10 callback/失效 delta、生命周期/time test、普通 Python/C++ 及专业核对照；附机器可读记录。
5. 标准 USD artifact、数据验证/视口 before-after；直接 Exec→Hydra 的 B/C/D 单列，不能从截图推出未经验证的自动计算。
6. 性能、线程预算及 GUI 并发真实测量，取消/负测、0.4 timeout 问题的证实或未确认；讲明实验规模不代表通用性能结论。
7. 主线与候选兼容、MaterialX 原候选、不发布、不重写项目及 SDK identity 的事实；后续 0.6 通用发布和版本迁移的具体设计输入。
8. 采用决策、风险清单、0.6R 渲染选择和 0.9d Newton/Warp 的前提、第一方扩展边界 ADR、需用户确认的事项。保持 Film 后置、Phase 1 前不真实集成 Harness。
9. 逐项列 Native Mainline / Unified USD Core / Storm / 普通计算 / OpenExec candidate / OpenExec custom Mesh direct / 原产品 direct host / MaterialX candidate / OVRTX / Cycles / Newton / Warp / 正式 Harness / Phase 1 状态，未进入项不可标 PASS。
10. 实际修改/新增文件清单、重放命令、sha256、local files index、已知 limitation 和严谨的下一阶段建议。

**DoD：真实运行+可复现证据，而非架构文档完成。** 结束 0.5 后停止，等待用户审核。仅冻结既有 0.4，不自动冻结未经审核的 0.5，也不自动开始 0.6、改变产品 native SDK、引入新渲染器或物理 runtime。
