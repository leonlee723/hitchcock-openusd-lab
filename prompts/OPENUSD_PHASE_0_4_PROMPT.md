# Hitchcock OpenUSD AI-Native DCC — Phase 0.4
## DCC Capability Audit & Computing Libraries Validation

版本：v1.0 | 执行者：Codex | 首验平台：现有 Ubuntu Linux x86_64 开发机

**本阶段要求完成真实源码能力审计、计算库引入/核验及可复现的最小计算实验，不是只编写调研报告，也不是提前实现完整 Hitchcock DCC SDK。** 先对已验收的 Phase 0.3 安全冻结，再开展本阶段。执行至本阶段报告，等待用户验收，不自动进入 Phase 0.5。

---

# 1. 最新项目阶段、目标与范围

当前指导思想：先建立可独立运行的 Hitchcock DCC Engine，再使用 VS Code + Codex 与程序化 SDK 重做旧沙发，确认专业资产创作能力；之后再建设完整 Hitchcock Studio、真实 Strands Harness 和 OpenHands Coding Agent。

| 阶段 | 名称 | 本次范围 |
|---|---|---|
| 0.0–0.2 | Native Foundation | 已验收范围：统一原生 OpenUSD SDK、Qt6、Python ABI、Runtime 等 |
| 0.3 | Unified USD Core | 已完成，先冻结：独立工作层、受控发布、冲突、回退、GUI/Worker |
| **0.4** | **DCC Capability Audit & Computing Libraries Validation** | **本次：已有能力来源审计、专业计算库可运行验证、Backend 选型、建立能力证据地图** |
| 0.5 | OpenExec & Compute Architecture | 依赖、失效传播、缓存、求值与输出桥接 |
| 0.6 | DCC SDK Foundation | 能力提取/迁移、正式 SDK 合同与 Capability Registry |
| 0.7 | Geometry SDK | 专业几何计算能力 |
| 0.8 | Material SDK | MaterialX、PBR、程序化材质计算 |
| 0.9 | Asset & Rendering Foundation | 资产参数、生成器、组织、渲染验证 |
| 1 | Old Sofa Revisited | 程序化高质量资产制作与 Blender Gold Standard 对照 |
| 2 | Studio Application & Agent Integration | 独立应用壳、实际 Harness 与 Coding Agent |
| 后续专项 | Simulation Runtime | Newton、Warp |

**核心问题**：之前 Blender Lab 已沉淀的专业能力中，哪些能够直接移植，哪些应由 OpenDCC 提供，哪些实际上已经由 OpenUSD/其他依赖实现，哪些必须使用 libigl、OpenSubdiv、MaterialX 等专业计算库，哪些确实需要 Hitchcock 自研？对于旧沙发的第一批真实需求，选择可维护、可测试、可被独立 Headless Runtime 调用的方案。

以已有 Capability Registry/Map、迁移矩阵为起点，建立“需求/能力 → 最佳实现来源 → 实际证据 → 选型和差距 → 后续阶段”的可追溯体系。不要把 AST/文件枚举、编译成功、依赖存在、API 注册或模型推测当作功能可用的证据。

## 1.1 本阶段与其他阶段的严格区分

本阶段必须真正运行：

- 当前 OpenDCC、OpenUSD、Blender SDK 中与旧沙发及通用资产生成相关的能力审计；至少对关键候选做最小探针。
- libigl、OpenSubdiv、MaterialX 的实际安装/可用性与功能验证；已有依赖尽量复用，不重复引入。
- 用程序化最小 mesh/材质样例建立可重开的标准 USD 输出、独立验证及可视化证据。
- Headless 计算与 USD Core 权威数据之间的输入、产物、验证、将来受控写入边界，提出基于实际大几何数据的候选方案。
- 对现有 Capability Map/Registry 的历史条目逐项审计，区分历史状态与 OpenUSD 当前真实状态，补充证据索引；保留历史函数的版本和语义。

本阶段不做：

- 不启用、注册或实测 OpenExec，不把计算依赖/增量求值/cache graph 的设计提前冻结。为 0.5 留普通执行器对照、可验证输入输出与候选函数清单。
- 不实现完整的 Geometry/Material SDK，不大规模迁移 Blender SDK，不把临时 probe 注册为最终可供 Agent 使用的 Tool，也不为了接口数量制造空模块。
- 不把 Phase 0.3 的双对象平移实验直接扩大为通用任意 Prim、属性、引用和材质的写入 API。只读真实指定 revision，输出到独立、非发布实验产物；必要的安全/兼容性 bug 可按证据修复，完整生成事务合同等到 SDK 阶段。
- 不开发旧沙发最终模型、最终渲染、正式 Film IR、人物和其他完整专业流水线。旧沙发历史文档、参数、SDK 源码、已冻结测试和截图可作为只读需求/算法/Gold Standard 证据。
- 不开发 Hitchcock 独立 Studio、完整工作区、真实 Harness/Agent、真实 LLM 调用或付费服务。保持 Strands/OpenHands 现状，OpenDCC 继续作为研发工作台。
- 不引入 Newton、Warp、其他大规模专业计算依赖、正式渲染器（Cycles/RTX/HGR）、Hydra 2 重写；当前 Storm 仅用于真实可视化。
- 不基于 Blender/bpy 制作主线 OpenUSD 资产，不构建 blend/USD 双向同步。需要时只读取 Blender Lab 的代码、测试、历史输出及接口说明，不修改该项目。
- 不引入外部纹理、模型、HDRI、扫描、骨骼或模型权重。所有计算实验由程序生成；普通代码库依照既有来源、版本、许可及依赖锁规则引入。
- 不安装系统驱动、不改变全局 Python/Qt/系统包，不运行 sudo、不破坏用户工作树及前阶段 release/安装目录，不外传本地资产或访问真实模型。
- 遵守仓库 AGENTS.md。专业 API 以锁定版本的真实源代码、测试、官方参考及运行探针为准。外部许可或依赖的重大变化、需大规模重编且无法隔离、未知来源或阻塞，先报告必要性及方案并请求批准。

---

# 2. Task 00 — Phase 0.3 安全冻结、兼容性基线与问题清单（强制）

## 2.1 定位真实仓库并确认已有工作

已知本机仓库根为 `/home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab`，Blender Lab 位于同级 `hitchcock-blender-lab`。应以本机实际定位为准，Prompt 所在位置不等于源码仓库。不能确认真实仓库或源代码时暂停，不在其他仓库误操作。

阅读 AGENTS.md 及当前相关 README、ROADMAP、ARCHITECTURE、RUNTIME_MANAGEMENT、COMMUNICATION_PROTOCOL、AGENT_HARNESS、INTEGRATION_GUIDE、CURRICULUM、VERSIONS、EXPERIMENTS、THIRD_PARTY、CODING_LAB、ASSET_AUTHORING；特别阅读：

- `reports/PHASE_0_3_REPORT.md` 和 `reports/phase-0-3/` 下的验收及 SHA256/命令证据。
- `docs/architecture/UNIFIED_USD_CORE.md`、`docs/learning_notes/phase-0-3-authoring.md`，以及 0.2/0.3 原生构建、SDK Identity、打包、回退文档。
- `src/hitchcock/dcc/authoring.py`、`contract.py`、`gateway.py`、`sdk_identity.py`、`scripts/unified/authoring-slice.sh`、`tests/test_authoring.py`、现有 Qt 适配与旧 smoke/CLI。
- `runtimes/native-deps.lock.yaml`、`runtime_manifest.yaml`、`studio-sources.lock`、源码锁、上游 pin、Native SDK/host/发行 manifest 和可用真实前缀。
- `docs/sdk/CAPABILITY_MAP.md`、`CAPABILITY_REGISTRY.yaml`、`OPENUSD_MIGRATION_MATRIX.md` 及 `scripts/opendcc/catalog.py`，相应历史 Gap 和 source registry 的实际来源。

Phase 0.3 报告及初步复核得到的输入基线（不得写死为本阶段新测结果）：

| 项目 | Phase 0.3 基线 |
|---|---|
| Git | `ba12aab127e0aa454b9261a512a934090c2fe985` 与本地 annotated tag `phase-0.2`；Phase 0.3 结束未提交/tag |
| OpenUSD | v26.11.1，`96c1989167d2aaab5bd34627f32a321a6b79866b` |
| OpenDCC | dev `270d2f69f8e74541662cb548473f9b0f62d7fdb0`，subtree |
| SDK Build ID | `usd-v26.11.1-ec284aa60e6c60ce`，当前开发前缀 `.lab/h/sdk` |
| 原生构建 | Clang 14/C++17、Release、libstdc++ ABI=1；Python 3.12.16、Qt/PySide/Shiboken 6.8.3、oneTBB 2021.12.0 |
| 原生几何库 | OpenSubdiv 3.6.1、Embree 3.13.5；OpenDCC 构建传入 libigl 源路径；具体实测能力本阶段确认 |
| Gate/测试 | U30–U42 本机有限范围 PASS，164 项通过，Phase 0.3 无新增上游/overlay/C++ ABI 改动 |
| USD Core | author.* v2、独立本地快照、有限平移编辑、受控发布/回退；v1 smoke 兼容 |
| 发行 | 0.3.0 Linux TGZ/DEB/stage 本地回归；报告目录 `.lab/h/release.T2sEL9k6`，旧 0.2 产物保留 |
| 视口 | hdStorm 实际 GPU；legacy delegate → Scene Index；未验收原生 Hydra 2 |
| OpenExec / Cycles / 真正 Harness / Phase 1 | NOT_RUN |

## 2.2 冻结 Phase 0.3

先核对实际 branch/HEAD、index、worktree、stage/untracked/ignored 及报告对应的文件身份。报告时已有许多用户改动、旧 desk/Agent 实验、prompts、笔记等，不能与本阶段冻结自动混合。

依据 `reports/phase-0-3/delivery`、`source.sha256`、报告、实际 diff 与运行证据，复核报告对应源文件，并建立白名单：

- 仅选择 Phase 0.3 已验收实现、测试、适配、必要文档、重放入口、轻量证据及打包配置。
- 区分在既有文档上新增专项说明与此前已有编辑。若无法安全拆分，先停止，请用户确认；不得吞并无关改动。
- 禁止 `git add -A`、stash/reset/clean、重写历史、覆盖现有 tag、push 和访问密钥。大型构建缓存、venv、二进制/包留在原路径，记录 hash、来源及可回退方法。
- 提交已确认阶段成果（例如 `chore: freeze verified Phase 0.3 managed USD authoring baseline`），创建/核对本地 annotated tag `phase-0.3`。已有正确 tag 复用；有冲突 STOP。不制造空提交、也不把新 0.4 代码混入 0.3。
- 记录实际 tree、commit、tag object、SDK Build ID、原生 lock 与 overlay hash、Phase 0.3 release/stage manifest、历史项目 fixture 可重放依据。
- 至少重放现有 Phase 0.3 headless authoring、原生身份/依赖检查及适当自动化回归；记录本机证据、退出码、失败修复及未重跑项。保留 GPU/GUI 实验和完整回归入口；若环境许可执行实际 GUI 基线 smoke。
- 在不覆盖当前安装的条件下验证回退入口/旧安装可读取既有示例。若阶段冻结无法确认，先停止，不能直接开始新依赖建设。

本阶段结束后不自动提交/冻结 0.4（除非另有用户明确指令），等待验收后再决定。

## 2.3 必须带入下一阶段的已知风险

以下是 Phase 0.3 有意采用的有限实验设计，当前不算阻塞。但 0.4 在扩展计算能力时必须识别、隔离，不得掩盖或以关闭校验绕过：

| 已知限制 | Phase 0.4 约束 |
|---|---|
| authoring.py / contract.py 只支持两对象默认 double3 平移和模板校验 | 不冒充通用资产管理；读指定历史 revision、在独立输出位置证明专业计算，不开启任意 author.edit |
| 模板逐字比较和单层 16 KiB 限制 | 记录标准 USD/USDC 编码、结构/语义/哈希/依赖检查方案，勿将小 fixture 保护启用在任意大型输出上 |
| RPC 64 KiB、索引 4 MiB、项目/会话数量限制 | 网格等大数组走受控 Artifact，RPC 仅传身份引用、简短参数和摘要，不放宽现有上限来掩盖接口问题 |
| current.json 包含具体 SDK Build ID，模板输出依赖序列化 | 候选 SDK/MaterialX 构建导致身份变化时，验证兼容边界并给出 migration 方案；不修改旧索引或取消 Build ID 校验，不破坏旧环境 |
| 项目目录排他 flock 持续到处理完成 | 专业计算应从已确认的不可变 revision 读取、在发布锁之外执行，Phase 0.4 只验证这种分离，无需改造所有并发架构 |
| GUI 是实验适配入口，通用 SaveAs/脚本等未完整治理 | 现有 Workbench 仅用受控实验输出，保留已验证 authoring 权限和 Undo；不要扩展到通用产品界面 |
| request_id 仅审计，非自动幂等；本机 rename 而非断电、远程多用户事务保证 | 实验重复运行用独立任务、明确输出，不自动重试写发布；保留诚实的限定保证 |

**不做 Phase 0.3 全量重构。** 只有能证明影响本阶段现有安全、兼容或回归的缺陷，才在最小范围修补并补回归。

---

# 3. Task 01 — 审计并扩展已有 Hitchcock DCC Capability Map

## 3.1 不要重复建设历史 Registry

已经存在可追溯的历史登记：

- `docs/sdk/CAPABILITY_REGISTRY.yaml`（初步检查：97 个不同 Capability ID）。
- `docs/sdk/CAPABILITY_MAP.md`、`OPENUSD_MIGRATION_MATRIX.md`（已有对 61 个 Gap 主题的核对与迁移分类）。
- `scripts/opendcc/catalog.py`（从 Blender 原始登记与 Gap 索引生成历史迁移视图）。
- Blender Lab 本地 `docs/sdk/`，包括 CAPABILITY_REGISTRY、CODE_AUDIT、CAPABILITY_MAP、API_REFERENCE、SDK_ARCHITECTURE、SDK_TESTING_GUIDE。
- Blender Lab `src/hitchcock_blender_lab/dcc/`（geometry/fields/material/upholstery/aging/damage/validation 等），及其 `dcc/blender/` 的后端和案例代码；Benchmarks/aged-sofa 与相关影视实验报告作为需求与原有能力证据。

这些数值是进场前的初步检查，不要求维持 97/61 的数字不变。如果源项目已有变化，记录来源、变化、重复/缺失/新增项，按实际生成器和来源处理。不得因为要满足表格就伪造条目、版本、源路径或测试证据。

应首先重放现有 catalog check 或等效对照，在适用的已锁定 Python Runtime 中核验源数据和生成物。源项目没有可确认 Git commit、文件或版本时，记录实际可验证的源码 hash、清单和来源，并标明不可验证部分。不要为了让 git rev-parse 成功而自行创建或提交别的项目。

**不另建一套互不关联的 Registry。** 保留既有历史 ID、原验证/源后端/接口版本与来源语义；使用可回溯的附加证据表/来源映射和生成视图，或在不破坏历史生成器、调用方与测试的情况下扩展现有结构。候选只是候选，不能把 Blender 的 tested/rendered 状态改写成 OpenUSD 已验证，也不因当前 probe PASS 就自动暴露给 Agent。正式 SDK 注册重构属于 Phase 0.6。

## 3.2 四类能力来源

对照历史功能定义和需求，逐项识别：

1. **Blender Lab portable algorithm / backend adapter / recipe**：核查实际依赖、输入输出、测试、算法和资产专用逻辑。区分纯 Python/数值算法、bpy 适配、案例专用配方、历史研究和尚未完成的缺口。只读审计，不批量迁移/复制。
2. **OpenDCC**：查本次锁定 subtree 的实际 API、CMake/package 状态、GUI/Session/Renderer 依赖、绑定与命令。辨别可以直接调用的专业能力、可分离算法、UI 适配与暂不可用模块。
3. **OpenUSD**：查真实 pxr C++/Python 的 UsdGeom、UsdShade、Sdf、Gf、Vt 及相关算法支持。标准 USD schema/attribute 的描述能力不等于专业几何算法或实际渲染器求值能力。
4. **专业计算库**：当前优先 libigl、OpenSubdiv、MaterialX；核查 Eigen 等传递依赖及已验收 Embree，避免重复计算和引入。识别剩余缺口，若有必要建议其他库，但未经独立评估不要加入大依赖。

## 3.3 能力矩阵与优先级

覆盖所有实际历史条目及重要新增通用候选，针对 Phase 1 的核心能力深化。每个条目至少具有：

- 现有 Capability ID（新增候选仅为稳定审计 ID，不冒充已注册正式 Tool）、name、domain、原 source/接口与原验证；
- 面向创作的用途；是否服务 Old Sofa/其他场景，需求与历史 Gap 对照；
- 备选实现来源（Blender portable、OpenDCC、OpenUSD、libigl/OpenSubdiv/MaterialX、必要自研）；精确源文件/API/版本及输入输出；
- 现有运行状态/依赖（是否在当前构建启用；共享 ABI、GUI/Session/Stage、Renderer、Python/C++/Headless 依赖）；常见风险及许可核验状态；
- 当前 OpenUSD 证据（NOT_RUN/PARTIAL/PASS/FAIL/BLOCKED）、实际 probe/test/report 位置、适用范围、不能证明的事项；
- 选择理由（直接复用 / 适配 / 提取算法 / 库封装 / 自研 / 将来算法评估 / 延后）及备选；不因使用某库而牺牲必要质量和维护性；
- 下一阶段负责人/目标（0.5/0.6/0.7/0.8/0.9/Phase 1/专项），对应未完成的验证及验收标准。

建议先标记优先级，最后依据源码与实验调整：

| 优先级 | 第一批需求 |
|---|---|
| P0 Geometry | 网格数据与拓扑检查、点/面/索引与法线、邻接/边界/距离查询、参数化曲线/Loft/扫掠、局部变形、细分与边界/折痕控制、资产部件组织 |
| P0 Material | UsdShade、可移植材质图、PBR 基础、参数化织物/磨损/污渍及程序化纹理、材质绑定、验证 |
| P0 Foundation | USD 读写与属性来源、生成层 Artifact、版本/引用、验证、独立计算 |
| P1 | UV 生成/编辑、网格修复、重采样、局部曲率、Bezier 曲线、雕刻算法、实例、相机、灯光 |
| P2 / 后续专项 | 动画、骨骼、模拟、HydraOps、复杂节点编辑、多渲染器、复杂人物等 |

不强制 P0 全部在本阶段实现。优先用最小探针验证影响架构选型的代表性能力，把艺术创作和正式 SDK 能力实现留到后续。

---

# 4. Task 02 — OpenDCC / OpenUSD 专业计算能力复用可行性

## 4.1 源码、启用状态及 Headless 依赖审计

查看 `third_party/opendcc/src/lib/opendcc/app/core/`，特别是：

- `topology_cache.*`、`half_edge_cache.*`、`mesh_bvh.*`、`point_cloud_bvh.*`、`selection_list.*`、与几何法线/空间查询相关的实现；
- `usd_editor.common_cmds` 的 create_mesh、create_prim、材质创建/绑定、对象分组与常用命令；查看具体参数语义与 Session/Undo 依赖；
- 在 `src/packages/` 下审计 sculpt_tool（sculpt_functions、sculpt_strategies、mesh_manipulation_data）、bezier_tool、uv_editor、paint_primvar_tool、texture_paint、point_instancer_tool、material_editor、common_tools；
- 动画、表达式、HydraOps 等按较低优先级记录，不在本阶段实现/大规模启用。

源码存在不等于当前产品构建启用：`scripts/unified/host.sh` 的 0.2/0.3 实际配置关闭了 UV、Sculpt、Bezier、Point Instancer、Texture Paint、Node Editor 等部分模块。核对 CMake cache、编译命令、已安装产物或绑定，记录关闭原因和依赖。不能只列目录然后声称功能可直接调用。

区分：原生 headless 可用函数、需要 Stage 但不需要 QApplication 的函数、需要 OpenDCC Application/Session/Selection/Viewport 的 GUI 功能、未编译/未绑定或不宜复用的算法。若通用代码与工具 Context 耦合，提出最小 Adapter/必要提取边界，不大规模复制、fork 或重写上游。

## 4.2 可运行探针（真实编译、调用和结果）

在锁定原生环境中，选择至少两个能影响后续 SDK 设计的 OpenDCC 代表性候选：

- 优先 Mesh/拓扑/边界/空间查询之一；
- 优先网格/属性 authoring、材质绑定或另一种几何能力之一。

首先尝试已有 API/headless 依赖最少的路径；若实际绑定仅要求 GUI/Session，则演示受控原生应用路径、记录无法脱离 GUI 的约束，并使用 OpenUSD/专业库的 headless 对照说明可替代性。必要时用小独立 C++ probe 连接已有构建，不要求把 OpenDCC host 链入通用 Worker。不可用要保留最小重现与选择结果；不要为了让每个模块 PASS 而开启整个插件集。

同时用实际 OpenUSD API 验证：

- 从指定 Stage/revision 读取真实 UsdGeom Mesh 的拓扑（faceVertexCounts/Indices）、points、normals、primvars、extent、subdivisionScheme、必要的 local/world transform 与坐标/单位；区分源属性和计算后的结果。
- 标准 USD 几何输出创建/重开，类型、索引范围、拓扑一致性、finite 值、法线/UV interpolation、绑定和依赖解析。
- 标准 UsdShade 创建/绑定和材质图检查；不把几何描述、标准 Subdivision 属性或 shader ID 当作实际算法/着色验证。

优先复用 0.3 指定权威版本的只读数据、0.2 生成 fixture 与已有算法测试，必要时新增受控 mesh（单个网格片、闭合立方体、带边界网格、简易曲线）。必须保存生成代码、参数、原始和期望数据，无外部资产。

交付 OpenDCC 路径的实际探针、替代方案及明确 Capability 映射：使用直接 API、Binding 补充、将来抽离计算算法、普通库实现、仅用于 UI 或延后。不能以未实际调用的源码代替实证。

---

# 5. Task 03 — 专业计算依赖的来源、ABI 与隔离构建治理

## 5.1 起点与选择规则

已知当前仓库的输入证据（以本机实查和 probe 确认）：

| 库/组件 | 目前情况 | 本次核心任务 |
|---|---|---|
| OpenSubdiv | 3.6.1 已在锁定 SDK 中构建 | 真实直接计算、编译链接/加载身份及与 USD subdivision 表达的区别 |
| libigl | `runtimes/studio-sources.lock` 有 v2.5.0，host.sh 设置 `IGL_ROOT` | 复用现有来源，验证可独立 Headless 编译/调用；不假设 Texture Paint 已启用 |
| Eigen | OpenDCC 已 find_package、编译环境已有 include | 查真实版本、头文件来源、C++ 标准与 ABI/编译定义；不要重复引入版本 |
| Embree | 3.13.5 已实测，oneTBB 已统一 | 核对真实 identity，复用已有 BVH/射线探针，按需求补计算对照 |
| MaterialX | 当前 native lock 标记 ENABLE_MATERIALX_SUPPORT 为 OFF | 选定与 pin 相容的版本，隔离验证 standalone 及 USD/Shade/Storm 链路 |
| OpenExec | 当前 BUILD_EXEC OFF | 本次保持 OFF，不启动实验 |

对每个候选库写入可追溯记录：真实源路径和 tag/commit/hash、获取方式、构建模式（如 header-only/编译库）、导出 API/CMake target、必要直接和传递依赖、实际许可证文件及可供商业兼容性审查的材料、可用平台/ABI 风险、为什么适合当前需求。许可核验必须依据实际版本源码和依赖（尤其可选模块、示例资产、Python wheels、third-party 及其各自条款），不要把生态通用印象当作法律结论；不确定或存在冲突时先报告，未批准不可启用/打包有冲突的组件。

不要为了版本越新越好而升级。本次优先已冻结版本及与当前 OpenUSD pin 可验证兼容的版本。外部下载受阻时先检查本地归档与缓存、锁和来源；保留错误，必要项标 BLOCKED，不用任意不同版本或未经来源校验的依赖替代。

## 5.2 构建组织

- 保持 `.lab/h/sdk`、原 OpenDCC host、原生 Python、Release 脚本/锁及 0.2/0.3 安装产物不被覆盖。对新计算 probe 创建独立、可重建的 build/install prefix、CMake targets 和必要依赖锁/manifest，例如 `.lab/compute04/`（按已有约定定名）。
- 若 libigl/Eigen/OpenSubdiv/Embree 已可从现有锁定 SDK 使用，则使用明确 include/target/lib 路径，不重复编译或复制到同一 Runtime。不为了 SDK 方便另引入一个冲突的 TBB、OpenSubdiv、Eigen 或 usd-core wheel。
- 独立 headless C++ / Python probe 可采用与已验证 SDK 相容的编译器、标准、stdlib、ABI、构建优化和适配；记录 compile_commands、link、实际运行映射。Eigen/header-only 以确切头文件版本、编译定义及消费方为证据，不假造 ELF 动态库。
- 检查是否加载第二个 pxr/TBB/同名原生库，核验真实 Build ID、Python SOABI、依赖解析、相同 SDK 指向及已知 Sdf identity/stability 修复。已有 native ABI 审计 helper 应复用。不能仅靠 ldd 或 import 成功认定运行时安全。
- 可选的原生特性（如 MaterialX）需要重建 OpenUSD 时：保持 OpenUSD/source pin 不变，单独建立候选 OpenUSD SDK prefix 与独立 Build Identity，准确记录启用 flags、MaterialX 版本/来源、原有补丁是否依然生效。**不混用** 新 pxr/插件与旧 host 或旧库，需启动候选 Storm/OpenDCC 时必须证明宿主、bindings、SDK、插件来自完整兼容的同一构建组；不要覆盖已有阶段的锁、安装或产品 Build ID。
- 若开启单一 feature 需要代价显著的重建/依赖变更，先做 standalone/domain probe、报告后果并决定是否安全开展隔离集成验证。禁止为一个 probe 升级全套 Qt/Python、TBB 等；若实际阻塞需要重大变化，先向用户申请批准。
- 记录每个 candidate probe 的 Runtime 依赖归属，它是否需要 USD、Qt/GPU/Renderer、是否可在独立纯计算进程执行，以及如何以 Artifact 与 USD authoring 交互。不在本阶段改变项目正式 Runtime 体系，不预先新增常驻服务。

---

# 6. Task 04 — Geometry / Spatial Computing 实际验证

本阶段是可用性与选型实验，允许简洁 C++ executable / 脚本及少量 Python 对照。禁止大规模实现 Geometry SDK，不要包装每个库的每个函数。必须使用真实库函数而非纯 Python 替代后冒充该库已通过。

## 6.1 libigl + Eigen

基于实际 v2.5.0 或进场已合法锁定的兼容版本，阅读本地源码及其 API/测试，选择简单、可独立 Headless 的能力：

- open mesh 的拓扑/边界环或邻接/边数据；
- per-face/per-vertex normal、局部曲率或其他可数学对照的网格能力；
- 额外可选：局部平滑/距离/参数化（仅选一个与旧沙发需要直接相关且依赖可控的 probe）。

采用程序生成的开口规则网格、闭合简单网格、必要的非规则/退化输入。验证：

1. 点、面和索引输入类型、矩阵/数组布局、三角化约定、维度、finite、索引边界；区分原始多边形面与算法中的三角化，不默默破坏拓扑。
2. 实际边界/邻接、法线数值（至少与解析量或简单独立算法对照）；必要时记录误差容忍和有向面/非流形/退化输入处理。
3. 输入异常需明确拒绝、限制或报告库真实行为，不冒充所有异常已支持。
4. 可独立运行、依赖清楚、不依赖 Qt/OpenDCC Session；确认 Eigen 和 libigl 头文件及编译状态，若已有 Python 方式则验证真实 binding 来源，不自行安装不明 wheel。
5. 输出一份标准 USD/USDC 几何/属性小产物（可与第 8 节统一入口协同），保留输入、输出、算法参数、误差、真实库身份。

libigl 当前已被 OpenDCC Texture Paint 的边界环计算引用；本次应验证其可独立提供通用能力，而非必须打开该整个工具。

## 6.2 OpenSubdiv

3.6.1 已在 Phase 0.2 的 SDK 链路中，但库被链接/Storm 显示细分不等于 Hitchcock 已有可直接使用的专业细分函数。

- 在当前相同 SDK 环境直接调用实际 OpenSubdiv CPU subdivision/topology/primvar 相关 API（以锁定版本源码、已导出的 target/symbol 为准）。
- 至少选闭合网格及有边界的简易 patch，指定 subdivision level、scheme 和边界规则，验证结果的顶点/面数、索引、finite、极限/评估位置与必要的约束。另选择 crease 或边界控制实验，记录其实际效果与语义（无相应 API/条件时明确限制）。
- 对照简单预期拓扑/数值，不以渲染“变圆”代替结果验证。区分控制网格、离线求值/细分后的网格与 USD 上声明 subdivisionScheme/crease 数据由渲染器求值两种路径。
- 输出需要明确是控制网格还是 baked mesh；对于已经细分的 baked mesh，防止 USD 渲染器再细分造成双重细分。验证真实重开结构及 Storm 预览。
- 保持相同原生 OpenSubdiv 版本，无不必要的第二份库，记录它与 OpenUSD/Storm 内部使用的区别以及未来 Geometry SDK 是否适合暴露直接 CPU 计算。

## 6.3 Embree 与 OpenDCC 空间查询对照

基于既有 Embree 3.13.5 / 统一 oneTBB 环境，复用 Phase 0.2 已有射线命中与距离探针。必要时对同一简单网格以解析解或独立方法检查命中、未命中及局部空间查询。

结合 Task 02 审计 MeshBvh/TopologyCache/half-edge 与 Embree/libigl 的用途差异，形成推荐：哪些复用 OpenDCC 已有原生基础，哪些由独立计算库提供，哪些暂不考虑。若 OpenDCC MeshBvh 不能在目标 headless 环境中独立执行，报告准确依赖与替代方案，不声称它已被注册为可复用 SDK。

## 6.4 测量与证据

对实际选择的函数小规模重复运行，记录 fixture 尺寸、数据规模、输出差异、单次/多次运行耗时（区分启动/加载与计算）、依赖图和可测峰值 RSS。采用固定参数、合理容忍；对不同实现比较必须使用相同定义和输入。不要从极小场景推导真实生产帧率、速度倍数或完整沙发质量结论。

---

# 7. Task 05 — MaterialX 与 OpenUSD 材质计算可行性

本阶段要实证 MaterialX 能提供什么，而不是先建一套材质库或把 Blender shader 节点机械翻译成 MaterialX。Phase 0.3 的 Native Lock 已关闭 MaterialX；不得将这一状态标记为“已支持正式材质渲染”。

## 7.1 Standalone MaterialX（必须尝试实际验证）

1. 查锁定 OpenUSD 版本相关 CMake、UsdMtlx/MaterialX plugin/测试源码，并选一个有证据、来源和许可证可追溯的兼容 MaterialX 版本。优先本地可验证依赖；必要时按 Phase 0.4 允许范围引入最小 standalone Runtime。
2. 保留原有 native install，通过独立 candidate prefix、依赖锁、可运行 C++/Python API probe 验证读取、生成、保存、重新读取、validate。
3. 用程序创建最小 PBR/适用 standard surface 或支持的 shader 定义图、一个数值/颜色输入与一个简单程序化节点（如受支持的 noise/checker；没有相应节点时验证已明确支持的最小图），连接输出；不引入外部贴图、HDRI 或资产。记录节点类别、namespace、类型、参数、文档/标准库版本、真实 validate 结果。
4. 验证至少两组参数可区分、节点图结构/连接/输入、文档重读一致性；错误类型或失效连接按库实际语义验证。MaterialX 文档信息正确并不代表已经渲染，不能混淆。
5. 确认 MaterialX standalone 的计算/图描述、标准库、shader 生成/渲染相关依赖的实际边界；不把程序化节点自带免费 PBR 图误称为已完成完整程序化纹理 SDK。

## 7.2 USD Shade / MaterialX / Storm 集成分层验证

在当前 0.3 的原 Native SDK 中，先用程序生成标准 `UsdPreviewSurface`/UsdShade 材质、设置两个明显不同参数、绑定简单几何，并进行真实 composed Stage 检查与 Storm 对照（现有能力基线）。

再根据锁定 OpenUSD 源码和 standalone MaterialX 结果，明确需要什么样的候选 USD feature/build 及插件路径：

- 尝试有实际依据的 MaterialX 文档导入/UsdShade 节点图 authoring/转换或其他该 pin 支持的标准路径（不得自创不可用 API）。
- 如果必须重编启用 MaterialX，按 Task 03 隔离候选 SDK、Build ID 和全部实际加载身份管理。只在完整兼容候选运行环境内验证，不把 .so 随意塞到现有 0.3 host。
- 分开记录：standalone document 验证；USD 材质图/资产引用/Shader node discovery；Renderer/Storm 是否实际消费该网络。若前两项通过但 Storm 失败，分层标注，选择 baseline PreviewSurface 对照并报告不能证明 MaterialX 渲染的具体原因。
- 有可运行的 MaterialX → USD → Storm 链路时，使用固定几何、相机、灯光、参数、直接画面差异/采样和实际 shader/material binding 检查，证明确实加载该材质，而非 fallback/default/displayColor；保留截图、framebuffer/日志和 renderer 身份。不能把同一图片、手动置色或 PreviewSurface fallback 当作 MaterialX 成功。
- 若当前 pin/Storm 不支持某个材料节点或隔离构建阻塞，应证明最小重现，层级标 FAIL/BLOCKED/PARTIAL，说明能否以 standalone 可移植材质图研究继续 0.5/0.6 以及待解决的生产渲染器接口。不要为完成图像而引入 Cycles/RTX。

输出 MaterialX 候选选择、接口和依赖边界，对历史织物、磨损、材料 aging、图节点生成的 Capability 做映射。只验少量代表节点和最小材质，不实现完整旧沙发材质及生产图。

---

# 8. Task 06 — USD Core 与专业计算的最小 Vertical Probe（不扩展正式 SDK）

## 8.1 目标和隔离策略

证明专业能力不是孤立的库 Demo，而能消费 Hitchcock 的真实 USD 数据、产生标准 USD/USDC 计算结果，并保留 Phase 0.3 的权威版本和编辑管理能力。这是新阶段最重要的综合证明。

```text
author.read / history (approved immutable revision)
       |
       | verified artifact identity, input schema + read-only Stage
       v
Headless candidate compute probe (libigl / OpenSubdiv / other chosen function)
       |
       | real numerical result, no authoritative project writes
       v
job-scoped USD/USDC output + manifest + structural/semantic checks
       |
       v
re-open output in independent USD process → usdchecker → Storm Workbench
       |
       +-- future USD Core controlled generated-layer validation / publication
                         [reserved for later SDK implementation]
```

- 从 Phase 0.3 生成独立、受控测试项目。通过现有 author.read/history 或受控只读入口获得指定 revision 的 root/依赖路径与 hash，真实检查 input Build ID；在独立 native/Python/C++ 进程打开权威 revision，读取实际 Mesh 的 points / topology / transforms / primvars 等。
- 冻结输入 revision/依赖。使用明确的已验证输入和只读层，不让专业计算在项目 flock 内长时间运行，不把权威 Stage 作为可变全局对象传给计算库。
- 根据实验需要采用可复现的三角化、数据布局/索引/坐标适配，执行 Task 04 至少一个真实计算能力。必要时在隔离实验目录额外生成较丰富的网格 fixture（例如细分 patch 或网格阵列）覆盖有序数组/较大数据量，不修改既有 0.3 的白名单/模板。
- 输出是实验任务下独立标准 USD/USDC asset 或 generated layer（有稳定路径、实际几何属性、可选标准材质），不是 author.* 已发布 revision。不把整个项目 flatten 成一份场景、不写 base 或历史层、不绕过项目 CAS 直接修改现有 current.json。
- 验证原输入层及 revision hash 在前后相同，旧 author.read/history/发布/回退仍正常。通过受控路径的 Artifact 引用、摘要、短参数和状态传递，不往 64 KiB RPC 里塞顶点数组、完整 MaterialX 文档或完整 USD 文本，也不扩大 v2 16 KiB 限制/索引上限。至少对 >64 KiB 或超过现有 16 KiB 层限制的独立计算产物给出可重复的文件式数据传输/读取验证，且不误声称 author v2 已能够发布它。
- 输出表现应能从算法预期解释，输出经新进程独立重开、usdchecker、结构和数值校验；由已有 Workbench 打开隔离输出，实际 Storm 画面证明几何形状/属性变化；保持当前已验证 Stage、GUI、权限和原运行时不受影响。
- 完整 manifest 包含输入 project/revision/artifact identity（或受控 fixture ID）、输入闭包 hash、算法与版本/参数/seed（适用时）、native/compute build identity、输出相对路径/size/hash/schema、验证结果和诊断。可变开发机绝对路径不得进入可发布 USD 资产的引用；任务元数据可记录必要的本机实验来源但区分迁移数据。
- 计算失败、非法输入、输出失败/取消时，原权威项目不修改；不因错误声称产物已发布。独立 Pilot 输出不得注册为用户的正式资产。

## 8.2 SDK Build Identity 与兼容边界

重点处理 Phase 0.3 的严格 Build ID 约束：

- 记录现有管理模式在 0.3 SDK 下正常运行，以及不相同 Build ID 进入旧项目会被安全拒绝的行为（采用隔离样例或现有安全探针，不修改真实受保护项目索引）。
- 若设置新的独立 compute backend，不因仅新增一个库就擅自变更权威 USD SDK identity。计算后端记录单独的来源/版本/ABI/identity，并可保持原有 OpenUSD Authoring Runtime。
- 若 MaterialX feature candidate 真实重建了 USD/改变了 SDK Build ID，尝试验证候选对标准 USD 文件的只读兼容及序列化/结构差异（通过安全副本/隔离 dataset，非原索引绕过）；记录现有 authoring 合同的拒绝边界。不要直接改变旧 current.json 中的 build_id、修改旧锁或关闭校验。
- 给出 Phase 0.6 所需的候选迁移决策：是否把“运行库构建身份”“项目协议/schema 兼容身份”“专业计算后端版本/来源”分离；哪些已验证、哪些需 explicit migration/回归、中间数据如何验证。此次不提前实现通用 USD 项目迁移工具或强制切换正式原生基线。

## 8.3 后续 Compute Architecture 输入输出契约草案

仅输出来自真实试验的候选合同，供 0.5 OpenExec 验证决定。至少标明：

- 能力标识、参数/输入数据 schema、单位/坐标、数据规模、运行库身份。
- 输入是否读取 USD、只读取不可变 revision、是否有纯数值输入形式；依赖集合、可复现性与异常语义。
- 计算输出是 scalar/数组/Artifact 还是生成层；是否只读、是否有副作用、何时需通过受控 authoring。大型值不要进入 Agent prompt/RPC。
- CPU/GPU/GUI/Renderer 依赖、可否独立 headless、内存/精度、是否可候选缓存、可取消边界。
- 真实普通函数执行器的输入→计算→输出验证例子（Task 04/06 probes 即可），作为 Phase 0.5 OpenExec 实验对照。
- 建议 OpenExec 代表性小实验：参数化几何的宽/高/深或 mesh points/derived bounds 等依赖与无关对象；不在本阶段启用 OpenExec、注册自定义计算、建立 reactive graph 或假定 Hydra 自动消费计算结果。

明确这是**候选**合同，不是正式 SDK API。Stage/Layer 管理、Compute 与专业操作的职责不得混为一体。在 Phase 0.6，结合 0.5 的实际结果再决定能力怎样封装与注册。

---

# 9. Task 07 — 回归、证据地图、SDK 开发决策与学习记录

1. 更新或扩充现有 `docs/sdk/CAPABILITY_MAP.md`、历史迁移矩阵的证据层/关联索引和源 provenance。若生成文件有自动生成规范，改正确来源或生成器，不手工破坏自动生成约束；保持旧 Registry、catalog/查询用法和原测试有效。审计状态不自动授权 Agent tool。
2. 输出 Phase 0.4 的优先 Capability backlog，特别给出旧沙发第一批能力的来源、建议负责阶段、依赖、设计风险、验收指标（可控尺寸、拓扑、细分、局部变形、材质、兼容、结果可回读）和预计缺口。不要把没有 probe 的函数标为 ready/implemented。
3. 记录每个专业库的最小可执行 probe、fixture、参数、日志、数值对照、启动/计算测量、Shader/geometry 源和产物、重开校验、视口图片。保留首次失败、诊断、实际修复和复测；明确数据源与测试可重复性。
4. 验证 Phase 0.3 的全部已有自动化测试（实际数量由测试决定，报告历史为 164），旧 authoring-slice headless/GUI、原始 smoke/Gateway、原生加载身份/相关 H gates 至少按影响范围回归。用独立自有实验工作目录，不覆盖既有数据或更改冻结校验值。
5. 对隔离计算依赖/SDK candidate 执行 SDK identity、ABI、实际加载图、线程/重复计算等核验。对未变的原基线重新核对依赖锁、patch、version identity 等及 release 文件摘要；若实际产品路径/包内容改变，完成实际 staging/重定位回归，并记录原因及范围。隔离研究候选不默认进入生产包，无产品变化时无需无意义重编整个 0.3。
6. 验证受控输入、输出路径/Artifact、非法拓扑/数据类型/NaN/引用越界、失败计算不修改受保护层。保留原有 Project/Stage/Layer/发布冲突防护与旧 API，不能为新增 probe 放开任意脚本执行。只执行授权的本地可复现命令。
7. 延续上游可维护策略：默认 OpenDCC subtree/overlay 原样，必要小适配须列出精确文件、git diff、API/ABI 影响及理由。不得为了实现通用计算而大量移植 OpenDCC UI code 或改写已有 Blender Lab。
8. 每一类新技术在 `docs/learning_notes/` 记录实际所读锁定版本源码/API、原理、最小例子、误区（例如 USD 描述 vs 计算、MaterialX validate vs 渲染、OpenSubdiv 控制 vs baked 网格）、失败类型、复现命令，按现有学习/知识体系管理。
9. 明确哪些实验需后续 OpenExec、Geometry SDK、Material SDK、资产发布/渲染专项。结束时给出 Phase 0.5 输入（普通计算对照/依赖定义建议），不提前做 Phase 0.5 实现。

---

# 10. Regression & Acceptance Gates

用下表进行真实逐项验收。记录实际命令、退出码、运行环境/版本、输入输出、日志/图片、限制与状态。命名 C40–C53（可增加子项，不删除核心语义）。

| Gate | 验收内容 |
|---|---|
| C40 | Phase 0.3 已安全冻结；commit/tag、源 hash、SDK/上游/原生依赖、旧 release 与回退链路明确，用户无关工作保留 |
| C41 | 历史 Capability Map/Registry/Gap 及实际 Blender SDK 来源核验完成；历史与新验证状态清楚，重复/缺失/变化可追溯 |
| C42 | OpenDCC/OpenUSD 四类来源能力矩阵成型，关键候选已核对源码、真实构建/Binding、Headless/GUI 依赖；有码级探针与复用/替代依据，不把 source-only 当可运行 |
| C43 | 专业依赖清单：OpenSubdiv/libigl/Eigen/Embree/MaterialX 的来源、版本、许可材料、真实编译/加载/传递依赖和隔离策略明确；已冻结基线未被覆盖 |
| C44 | libigl 真实编译/调用，至少边界/拓扑和法线或另一项有数值对照的计算通过；可复现输入、异常及输出证据 |
| C45 | OpenSubdiv 实际直接计算，闭合/边界网格、有效索引/点/面结果及边界或 crease 实验；控制与 baked 输出语义明确 |
| C46 | Embree/空间拓扑查询与现有 OpenDCC 对照，有真实已有或重放/新增实测证据，完成后续库选型判断 |
| C47 | MaterialX standalone 实际文档生成、validate、保存/重开、参数/连接及基础错误检查；版本和标准库身份真实 |
| C48 | USD Shade/PreviewSurface 基线实测；MaterialX→USD/Renderer/Storm 可行性分层尝试，分别记录实际状态。MaterialX 文档验证不等于 Renderer PASS；没有真实材质图消费证据不得将该子项标 PASS |
| C49 | 至少一个真实几何计算能力从不可变 USD 输入到独立标准 USD/USDC 输出并独立重开、usdchecker、结构与实数校验、实际 Storm 图像；原 revision/层保护通过 |
| C50 | 大数组 Artifact 化验证与权限隔离，原 0.3 authoring 限制未被突破；记录 Build ID 兼容/拒绝边界及候选迁移策略；不把实验产物冒充已发布资产 |
| C51 | 普通函数计算对照、候选 Compute Contract、P0/P1 选型及 OpenExec 实验输入齐全；没有提前启用 OpenExec/正式 SDK |
| C52 | 既有自动化、authoring、原 smoke、相关 H gates 与受影响的 ABI/GUI/发行回归；新增 compute 依赖独立身份/加载检查通过，旧基线未破坏 |
| C53 | 能力证据地图、源码/配置/测试、报告、真实证据、依赖维护/许可与复现边界、后续 backlog 齐全，未越界开发其他阶段 |

状态遵循 PASS / FAIL / BLOCKED / NOT_RUN / PARTIAL。C48 可拆 C48a 标准 UsdShade、C48b MaterialX→USD、C48c MaterialX→Storm，分别报告；其他可选支持也可拆分。

- 对所有要求实际运行的核心能力，未尝试/纯文档不算 PASS。
- 外部兼容、网络、许可证、工具/硬件阻塞时如实记录最小重现、影响、可行替代及所需用户决定。已完成的审计和可执行其他实验继续完成，不把未工作的 optional renderer path 混淆为整个核心计算不可能，也不能将必需项目的缺失掩盖为“全阶段通过”。
- 对 C42 的不可 headless OpenDCC 能力要记录此结果、适配或替代路径；对 C47/C48 可能的 MaterialX 集成阻塞明确分层状态，不任意升级 native SDK、静默 fallback 或跳过。
- 全阶段是否通过须以用户对实际验收边界和未解问题的确认决定。若有必须的 Gate 未通过，报告实际范围和建议，不自动进入后续阶段。

---

# 11. 交付物与报告

沿用项目实际结构，避免无必要的新目录或重复工作，建议至少交付：

1. Phase 0.3 Git 冻结/回退记录与实际基线证据。
2. 扩充现有 Capability Map 的四类来源证据、历史 ID 对应关系、初步 Backend 决策及旧沙发第一批能力 backlog；可附结构化 JSON/YAML/CSV 证据索引和人类可读矩阵，避免重复维护同一真源。保持现有 Registry 查询/旧测试兼容。
3. 原生计算 probe 与独立配置、依赖来源/版本/hash/许可材料、CMake/运行命令、计算 fixtures、可重复的 headless 脚本、标准 USD/USDC/MaterialX 生成程序及小产物；大型构建产物按现有 .lab/忽略规则留在本机。
4. 至少一个结合 USD Core 指定只读 revision 的几何计算 vertical probe，以及结构/语义、实际 Storm、Artifact 与版本兼容验证记录。不得赋予其正式发布权限。
5. 学习/架构文档：可在现有 `docs/sdk/`、`docs/architecture/` 和 `docs/learning_notes/` 中扩充，说明 OpenDCC复用、各计算库、隔离构建、常见数据适配、职责边界、候选 Compute Interface，不重写未涉及的历史文档。
6. `reports/PHASE_0_4_REPORT.md` 以及 `reports/phase-0-4/` 的轻量证据。大型日志/构建缓存/原始产物记录真实路径、大小、必要 hash、复现指令，不误提交大文件或资产。

PHASE_0_4_REPORT.md 必须包含：

- 真实进场/结束状态、0.3 冻结 commit/tree/tag、上游 pin、SDK、原生/候选 compute identity、依赖锁与原 release/回退校验；
- 审计范围及来源计数、历史 ID 和 Gap 对照、当前验证状态、变动和无法确认的来源；每种来源的推荐复用、风险和优先级；
- 针对旧沙发 Phase 1 的几何、材质和资产能力 backlog，哪些已通过最低探针，哪些需 0.5/0.6/0.7/0.8/0.9 或后续专项；
- libigl/OpenSubdiv/Eigen/Embree/MaterialX 真实版本、构建 flags、头/库来源、ABI 和加载、许可材料与引入成本；独立候选是否触及现有 Runtime；
- 逐实验真实输入、库/API、数值/结构预期及实际结果、误差、失败/修复/限制、依赖图/性能范围；具体可重跑命令；
- MaterialX Standalone、USD/Shade、Storm 分开说明；测试材料引用、实际可见变化及 fallback 区分证据；
- USD → compute → isolated output → USD/Storm 的真实纵向闭环，输入来源/revision/Artifact hash、输出格式/size/hash、只读保护、较大数据、失败与兼容性边界；
- 0.3 协议限制未被破坏，原 authoring/旧 v1 smoke/native/GUI/安装相关回归的详细状态；
- 所有 C40–C53 及重要子项的状态、命令、退出码、证据、未通过原因；
- 实际代码、文档、锁、配置和 upstream overlay 变更清单；是否新引入 Python/C++ binding，为什么；
- 单独列出 Native Mainline、Unified USD Core、Storm、各计算库、MaterialX 各层、OpenExec、Cycles、真实 Harness、Phase 1 的状态（未进入后三阶段不能标 PASS）；
- Phase 0.5 的明确输入、候选计算依赖图和要验证的风险；对重大 blocker/许可不确定性说明必要用户决定；停止，等待用户批准再继续。

---

# 12. 执行顺序

1. Task 00：核对证据与安全冻结 Phase 0.3。
2. Task 01：读取已有 Registry/Map/Gap、Blender SDK 与历史案例，建立本阶段审计来源和优先级。
3. Task 02：OpenDCC/OpenUSD 复用审计、源码/构建/Binding 核验与代表性探针。
4. Task 03：基于真实需求锁定依赖来源/版本/许可、ABI 和隔离构建方式；不得污染 0.3。
5. Task 04：libigl、OpenSubdiv、空间查询实际最小功能实验。
6. Task 05：MaterialX standalone、USD/Shade 与候选实际渲染分层验证。
7. Task 06：现有 USD revision 到专业计算再到独立实际 USD 输出的 vertical probe，校验 Artifact、大小和 Build ID 边界；提出候选 Compute Contract。
8. Task 07：更新证据地图、后续 backlog、重放回归、记录学习与维护边界。
9. 逐项审核 C40–C53，真实记录失败、阻塞和未测，交付报告及所有证据。结束，不开始 0.5、正式 SDK、旧沙发或真实 Harness。

**本阶段最终验收，不在于安装了多少类库、写了多少行封装，而在于回答 Hitchcock 应该使用哪些已经存在的专业能力、这些能力在当前统一工程中是否真的可用、各自适合怎样的 Runtime 与数据合同，以及哪些能力值得在接下来的 OpenExec/SDK 阶段实现。**
