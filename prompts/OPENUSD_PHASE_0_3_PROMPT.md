# Hitchcock OpenUSD AI-Native DCC — Phase 0.3
## Unified USD Core & Authoring Management

版本：v1.0 | 执行者：Codex | 首验平台：现有 Ubuntu Linux x86_64 开发机

**本阶段要求真实实现、运行和验收，不是仅提交架构设计文档。** 以 Phase 0.2 已验证的 Native Runtime 为基线，将现有 USD 编辑闭环演进为统一、非破坏性、可跨进程使用的 USD Core。先验收冻结 Phase 0.2，再开始本阶段开发。完成后停止，等待用户验收；不要自行启动 Phase 0.4。

---

# 1. 最新项目目标与阶段边界

Hitchcock 的长期目标是构建 AI-Native DCC 与影视创作平台。当前研发目标已调整：**先建设可独立运行的 Hitchcock DCC Engine，完成旧沙发案例的专业资产生成验证，再建设完整 Hitchcock Studio 和真实 Agent Harness。**

当前依赖关系：

- OpenUSD 是持久化世界状态、资产、场景组合和编辑层的权威数据描述。
- OpenDCC 是现阶段的原生 DCC Development Workbench，提供已验证的视口与编辑功能，暂不建设最终产品界面。
- Hitchcock USD Core 提供统一的 Stage / Layer / Edit Session / 变更 / 版本管理与受控修改规则；可被 Studio 原生编辑路径及独立 DCC Worker 复用。
- 未来 Hitchcock DCC SDK 封装专业计算、参数化生成、材质和其他可重复使用的能力；USD Core 是其 authoring 基础，而不是全部专业计算 SDK。
- 延续已建立的多 Runtime、统一 USD SDK Build Identity、依赖锁、C++/Python 互操作及可重定位发行策略。现有 Strands、OpenHands 源码和 Runtime 集成保留但不扩大，不作为当前阶段的推理依赖。
- 当前使用 Storm 作为研发视口及可视化验证工具。

统一后的阶段规划：

| 阶段 | 名称 | 任务 |
|---|---|---|
| 0.0–0.2 | Native Foundation | 原生依赖、OpenDCC 集成、Qt6、ABI、Runtime（实际完成范围以报告为准） |
| **0.3** | **Unified USD Core & Authoring Management** | 本次：场景管理、独立编辑层、发布、冲突检测、回退、GUI/Worker 联调 |
| 0.4 | DCC Capability Audit & Computing Libraries | 审计 OpenDCC、Blender SDK、OpenUSD；验证 libigl、OpenSubdiv、MaterialX 等 |
| 0.5 | OpenExec & Compute Architecture | 计算依赖、失效传播、缓存、求值及输出桥接 |
| 0.6 | DCC SDK Foundation | 迁移/复用能力，Capability Registry、Tool Contract |
| 0.7 | Geometry SDK | 专业几何计算能力 |
| 0.8 | Material SDK | MaterialX、PBR、程序化材质 |
| 0.9 | Asset & Rendering Foundation | 资产参数、生成器、项目/资产组织、渲染验证基础 |
| 1 | Old Sofa Revisited | 使用新 DCC Engine，程序化重做旧沙发 |
| 2 | Studio Application & Agent Integration | Hitchcock Application Shell、真实 Harness/Coding Agent |
| 后续专项 | Simulation Runtime | Newton、Warp |

Phase 0.3 的目标不是把所有规划中的 SDK、资产库和影视生产设施提前实现，而是证明：**不同 Runtime 中的程序和原生 UI 能够受控地操作同一 USD 项目，保留彼此变更，不覆盖受保护的数据，并能发布和回退。**

## 1.1 强制研发约束

- 先审计后实现，优先复用和适配 OpenDCC 已有代码以及 Phase 0.1/0.2 的 Gateway、Worker、Binding、CLI、脚本、fixture、测试。禁止无故重写。
- Programmatic First：仅使用原创程序生成的最小几何 fixture，不引入外部模型、贴图、扫描、骨骼和其他艺术资产，不用 Blender/bpy 作为主线生成后端。
- OpenUSD Native：用真实 USD Stage、Sdf Layer、composition、Reference/Sublayer、EditTarget 和可检验的属性来源；不以自制 JSON 场景图替代 USD。JSON manifest 仅用于管理和版本元数据。
- 默认不修改上游 OpenDCC subtree；优先项目侧 Adapter、现有 Binding、package、命令接口。确需补充 C++/Python Binding 或修复上游时，范围最小、逐项记录理由、影响和升级成本，沿用现有 overlay/patch 管理。
- Core 不直接依赖 Qt、Studio GUI、Strands、OpenHands 或模型。GUI 侧可有独立适配模块。
- 不升级既有 OpenUSD、OpenDCC、Qt、Python、TBB 等原生版本来解决本阶段设计问题。保留 Phase 0.2 的统一 SDK、ABI、插件加载和优化设置；确有不可规避阻塞应先报告并申请批准。
- 不启用 OpenExec、MaterialX 新构建能力，不扩大 libigl/OpenSubdiv 等专业计算封装，不启用被关闭的可选 OpenDCC 模块，不开发几何/材质/动画/物理 SDK。本阶段只审计 USD Core 所需的命令与基础设施。
- 不制作 Hitchcock 独立 Application Profile、Startup、最终工作区或完整 Harness UI；保留并复用现有 OpenDCC 开发工作台及最小测试面板。
- 不进行真实模型推理，不启动真实 Strands/OpenHands Agent，不需要 API key 或付费服务。使用确定性的 CLI/Python 程序模拟未来 Agent Worker 的受控编辑请求，不得将模拟称为真实 Agent 验收。
- 不引入 Cycles、RTX、HGR、新的渲染器或 Hydra 2 重写。当前 Storm 链路仍应工作；Cycles/OpenExec 状态应如实记为 NOT_RUN。
- 不开始 Phase 1 旧沙发，不提前建设正式 Film IR、通用资产市场、用户 Git 服务、多用户实时协同、全量生产资产管理数据库、网络服务或商业发行系统。
- 不使用 sudo、不修改全局系统 Python、Qt、驱动和库，不删除、重置或清理用户工作树。不得传输本地资产、凭证及代码到外部服务。
- 遵守仓库 AGENTS.md 与项目规范；历史路线和本文件冲突时，采用用户最新阶段约束。对新 API，先检查锁定版本的源码、测试、官方文档和真实可运行探针，不能把 LLM 的判断当作 API 证据。

---

# 2. Task 00 — Phase 0.2 基线审计、冻结与回退（强制前置 Gate）

## 2.1 确认真实仓库与当前状态

先定位实际仓库。已知报告时路径为：

`/home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab`

不得将 Prompt 所在目录误认为项目目录。路径变化时使用真实环境核对；不能确认时暂停并询问用户。

读取仓库 AGENTS.md，以及 README、ROADMAP、ARCHITECTURE、RUNTIME_MANAGEMENT、COMMUNICATION_PROTOCOL、AGENT_HARNESS、INTEGRATION_GUIDE、CURRICULUM、VERSIONS、EXPERIMENTS、THIRD_PARTY、CODING_LAB、ASSET_AUTHORING 等现有说明（按实际路径），并阅读：

- `reports/PHASE_0_2_REPORT.md` 以及 `reports/phase-0-2/` 的轻量证据与可访问日志。
- Phase 0.1/0.2 的实际 Git 提交、tag、upstream.lock.yaml、依赖/Runtime/源码锁、构建配置、测试和发行清单。
- `docs/architecture/UNIFIED_OPENUSD_SDK.md`、`BUILD_AND_DISTRIBUTION.md`、`NATIVE_RUNTIME_MODERNIZATION.md` 等已有设计。
- 现有 C++/Python/GUI 闭环、Gateway/CLI、SDK Identity、现有 Capability Registry 草案及其测试。
- 可追溯的实际安装前缀、旧发行包、原生 overlay、构建和回归记录。

报告中已验证的基线（输入证据，而非本次探针输出）：

| 项目 | Phase 0.2 报告结果 |
|---|---|
| Git | Phase 0.1 提交 `6ddc3d0f1f83b413f278631f11d4713b21084929`；本地 annotated tag `phase-0.1`；报告时尚未创建 Phase 0.2 commit/tag |
| OpenUSD | v26.11.1，pin `96c1989167d2aaab5bd34627f32a321a6b79866b` |
| OpenDCC | dev pin `270d2f69f8e74541662cb548473f9b0f62d7fdb0`，subtree 集成 |
| DCC Native SDK | `usd-v26.11.1-ec284aa60e6c60ce`，开发前缀 `.lab/h/sdk` |
| 原生 CPython / Qt | 3.12.16 / Qt 6.8.3 / PySide6 6.8.3 / Shiboken6 6.8.3 |
| 构建 | Clang 14、C++17、Release 优化，统一 libstdc++ ABI，oneTBB 2021.12.0 |
| OpenSubdiv / Embree | 3.6.1 / 3.13.5 |
| Storm | 实际 GPU 渲染，默认 legacy delegate → Scene Index 适配；非原生 Hydra 2 验收 |
| 编辑闭环 | Python Worker → C++ → Studio 拾取、拖动、撤销、重做、保存 → Gateway → Studio Reload |
| 稳定性 | 报告限定负载下 1,200 秒压力测试 PASS；H00–H11 有本机证据 |
| 发行 | Linux TGZ/DEB、重定位及三份本地解包运行已验证；非干净机/商业再分发验收 |
| Agent | 独立 Runtime、导入、工具合同及错误测试已验证；未调用真实模型 |
| Cycles / OpenExec | NOT_RUN |

报告有明确的复现边界，尤其原生 Sdf identity 生命周期 overlay 修复、严格别名编译 workaround、Qt/Shiboken 和 TBB/OIIO 依赖统一。不得在本阶段无故撤销、覆盖或绕过这些已验收修复。

## 2.2 冻结 Phase 0.2

在开始修改源码前形成独立的、真实包含 Phase 0.2 交付物的 Git 基线。

1. 核对 branch/HEAD、index、worktree、untracked、ignored 文件和报告的实际位置，核对 Phase 0.2 的测试、源代码、锁、脚本、overlay、报告、轻量复现证据。
2. 明确选择 Phase 0.2 应提交的文件清单；区分此前未完成的文档、Agent/desk 实验、用户无关修改等。禁止 `git add -A`、stash、reset、clean、强制 checkout，禁止覆盖或隐瞒既有工作。
3. 原生大型构建缓存、virtualenv、大型包不提交 Git；按已有策略保留路径、hash、manifest、重建与独立回退方法。不得在基线冻结前覆盖实测安装前缀。
4. 在确认不混入无关和敏感内容后，提交阶段成果，例如 `chore: freeze verified Phase 0.2 Qt6 native runtime baseline`，创建本地 annotated tag `phase-0.2`，核对其实际解引用提交。若真实阶段提交/tag 已存在，核对并复用，不制造空提交或重打 tag。
5. 如果既有 tag 冲突、staged 变更无法安全拆分、阶段成果来源无法确认，STOP 并报告具体问题，请求用户决定。不得自行移动 tag、push 远端或重写历史。
6. 记录实际 commit/tree、tag、SDK Build ID、OpenDCC/OpenUSD SHA、安装与发行产物的来源及校验值。记录 Phase 0.2 基线命令重放结果（至少 headless slice、依赖/身份检查及适用回归）。不要在未验证的历史报告值上宣称本次 PASS。

本 Task 是用户明确要求的阶段冻结动作。先完成，后开发 USD Core。后续 Phase 0.3 的最终冻结留待用户验收，不自行进入下一阶段。

---

# 3. Task 01 — USD Core & OpenDCC 既有能力审计

**不要直接从空目录开始重写 Stage Manager。** 先理解现有调用链和它的限制，从真实源码、测试和运行结果形成最小实现方案。

## 3.1 优先审计的现有代码

以下路径已经在当前仓库中初步识别，后续以实际源代码为准：

| 来源 | 审计对象与目的 |
|---|---|
| `src/hitchcock/gateway.py` | workspace、request/response contract、expected_revision、错误、Worker 调用 |
| `src/hitchcock/dcc/smoke.py` | 现有原生 pxr worker，fixture、白名单、只读基础层、flock、版本检查、临时层验证与替换 |
| `src/hitchcock/protocol.py`、SDK identity、CLI 入口及 Runtime manifest | IPC、Artifact、Build Identity、现有错误码和 Runtime 生命周期 |
| `studio/packages/hitchcock/python/hitchcock_panel.py` | QProcess、Open/Reload、GUI 脏状态保护与面板测试 |
| `scripts/unified/slice.sh`、`scripts/unified/probe/`、`scripts/unified/gui/dcc_user_setup.py` | Python/C++/GUI 编辑链、实际 Stage、拾取、拖动、undo/redo、刷新 |
| `third_party/opendcc/src/lib/opendcc/app/core/` | session、application、stage_watcher、usd_edit_undo_watcher、wrap_session、wrap_undo、命令与 Binding |
| `third_party/opendcc/src/lib/opendcc/usd/layer_tree_watcher/` | Layer 变更监听 |
| `third_party/opendcc/src/lib/opendcc/base/commands_api/` | 原生命令及命令撤销体系 |
| `third_party/opendcc/src/packages/opendcc.usd_editor.layer_cmds/` | add/remove/move sublayer、set_edit_target、mute_layer、layer file/text commands 与测试 |
| `third_party/opendcc/src/packages/opendcc.usd_editor.common_cmds/` | 受控 Prim/属性编辑等可复用命令与测试 |
| `tests/test_dcc.py`、`tests/test_unified_sdk.py`、`tests/test_native_modern.py` 等 | 当前合同、SDK 身份、非法输入、读写保护与编辑回归 |

现有 Gateway 及 smoke worker 有意限制在生成的 fixture 和少数 prim/属性，并用固定 expected_revision、文件锁、全层比较、临时层检查保护当前测试。这些是重要成果，不是完整的多会话 authoring 平台。

必须区分：

- 已被当前产品路径调用并有证据的功能；
- OpenDCC 源码中存在、尚未在当前锁定构建运行的功能；
- 依赖 GUI/Session 的功能，不能假设可 Headless 调用；
- 本阶段必须新增的功能。

## 3.2 需要给出的审计结果

输出一份针对 USD Core 的小型能力矩阵，而不是全面 DCC Capability Map（全面地图属于 Phase 0.4）：

- Capability / 现有文件与 API / 当前启用状态 / 语言 / GUI 依赖 / Headless 实测状态 / 建议复用方式 / 缺口 / 验收用例。
- 分类：直接复用、Adapter 封装、最小 Binding 扩展、必要新实现、暂缓。
- 图示实际原生 UI command → Stage/EditTarget → Undo/Notice → Layer 文件的路径，以及既有 Gateway → Worker → USD 的路径，标明可能绕过管理规则的操作。
- 给出可实施的最小模块边界、预计文件变更及新增测试。发现重大设计需要重写上游时先沟通，不凭空声明已解决。

---

# 4. Task 02 — Unified USD Core 的最小架构、接口与 Stage 管理

## 4.1 核心语义

这里的“统一”是统一逻辑职责、编辑规则、API 合同、数据权威与版本管理；**不是在不同进程之间共享一个 C++/Python UsdStage 指针，也不要求所有 UI 操作通过 IPC 远程执行。**

建议逻辑边界（具体模块名称、C++ 与 Python 放置位置由仓库审计决定）：

```text
OpenDCC native application                 Headless DCC Worker / local program
    own UsdStage + native commands          own UsdStage + pxr/C++ API
             |                                          |
     OpenDCC Authoring Adapter               SDK/Gateway Authoring Adapter
             |                                          |
             +------ Unified USD Core contracts -------+
                  Stage / Edit Session / Layer management
                  validation / revision / conflict / publish
                                     |
                         managed OpenUSD project
                      immutable published revisions
                       independent working layers
```

- Studio 继续使用自己的原生 Stage 和已验证的命令、Undo、Viewport；把其 EditTarget 和保存/发布路径接入受控管理。
- 独立 DCC Worker 使用同一锁定 OpenUSD SDK Build Identity，打开自己的 Stage/Layer 对象；不依赖 Qt，不在进程之间传递原生指针。
- Python 是项目、任务、版本、发布流程的首选编排语言；已有 C++ 模块继续承担原生操作。只有审计确认 Binding 缺口或必要原生能力时，才新增 C++ 接口/扩展。不要为了“统一”制造另一个不必要的 C++ USD 封装库，或重复实现已有 pxr/OpenDCC API。
- 原生控件、CLI、Python API 应共享业务语义和错误合同，允许内部 Adapter 因进程而异。
- 读操作可以使用受信任代码中的 pxr/OpenDCC 现有接口；针对托管项目的正式 authoring 路径应执行同样的权限、EditTarget、版本和发布规则。文件级隔离及进程分离不是恶意代码安全沙箱，不声称能控制任意外部程序直接写文件。

## 4.2 最小接口

可适配现有设计，建议覆盖以下职责。不要拘泥示意命名、机械创建空模块或为未来所有业务定义 API：

| 接口职责 | 最小要求 |
|---|---|
| Project / Stage | 创建并打开受控项目；定位当前已发布版本；列举使用层；检查有效组合、基本元数据及来源 |
| Layer | 识别基础、已发布、工作、会话/预览层；设置合法 EditTarget；检查层归属、可写策略及引用路径 |
| Edit Session | 创建 session、绑定基准 revision、owner/actor 标识、工作层路径、生命周期状态；独立写入、检查、关闭/丢弃 |
| Authoring | 最小白名单属性操作（例如两个简单对象的 transform）及读取/验证；返回受影响的 Prim/属性、工作层及工作 revision |
| Change / Preview | 记录可定位的变更及 revision；查询、组成预览；显示受影响的内容与来源 |
| Validation | 检查组合、权限、路径、类型、finite 数据、未授权属性、非目标变更及基准依赖完整性 |
| Publish | 在版本检查与提交锁保护下验证、发布，返回可重开的新 revision、author/session 来源及 changed properties |
| Rollback | 选择已发布版本，验证其依赖完整性后恢复当前发布指向；保留历史及后续审计记录 |
| Error / Artifact | 沿用现有结构化 request_id、错误、revision、项目/session ID、Artifact、诊断和 SDK 身份；必要时增加有测试的版本化合同 |

明确旧版 smoke/Gateway 协议与新托管项目模式之间的关系。旧 fixture/API 回归必须保留；不要偷换已有 expected_revision 的语义，若新模式扩展合同，应兼容或明确区分 profile/API version，而非默默破坏调用方。

## 4.3 OpenUSD 约定与生命周期

- 定义最小项目根、稳定项目/Stage ID、层标识、revision 及会话归属；使用相对、可迁移的引用路径与项目边界。
- 基础资产、发布层、历史 revision 在受控流程中持久化且不可原位覆盖；用户工作层和程序工作层独立。
- 区分 USD EditTarget/SessionLayer 与 Hitchcock 应用的 Edit Session，不要混淆临时 session layer 和持久化工作层。
- 明确 Stage 的打开、关闭、重新组合、刷新、Layer registry/cache、Notice 订阅与清理，防止跨进程文件变化被误认为本进程自动完成重新求值。
- 检查 prim/property stack 和 composed value。只看到正确最终值不能证明写入正确层。
- 项目坐标与时间约定以 AGENTS.md/现有主线规范为准。Phase 0.2 专项已有 Z-up fixture，不擅自修改旧 fixture 或将其改成新的全局资产规范。新增 fixture 应明确轴、单位、帧率并测试；不做坐标体系迁移。
- 支持同一 Stage 的多个独立会话。首版不实现复杂实时多人协同、不要求通用 USD 语义级三路合并、跨网络事务或任意外部文件的版本管理。

## 4.4 项目目录与数据身份

先创建一个新实验项目类型/模式或在兼容现有 workspace 的条件下扩展，不要改坏原有测试数据。示意：

```text
managed-project/
  project.json              # project identity, schema version
  assets/                   # original/baseline programmatically generated layers
  revisions/<revision>/    # immutable committed root/manifest/layers (model to be verified)
  sessions/<session>/      # own working layer, base revision, changes/status
  current.json              # authoritative published revision pointer (or equivalent)
```

此结构是接口意图，不是强制最终目录。必须通过真实 USD composition 验证层的强弱关系、root layer 与 sublayers 的路径定位及相对引用迁移。

- 不通过复制完整场景、Flatten 或将 USD 内容转成 JSON 来掩盖 composition、引用和编辑层问题。工作层只保存该会话的受控意见和必要的组合信息。
- 可使用受控 manifest 作为发布快照与元数据；revision 应能识别相关受保护依赖，不仅是某一 root 文件的字节 hash。当前只要求项目内、有限 fixture 的可追溯依赖，不开发全局内容寻址储存系统。
- 版本的唯一权威发布入口必须明确，避免同时存在两个无法一致验证的 HEAD/current。读取方遇到未完成/损坏版本应拒绝或恢复到已验证 revision，不得静默继续。

---

# 5. Task 03 — 独立 Edit Session、非破坏性修改与冲突检测

## 5.1 编辑隔离

创建一个最小、确定、可渲染的程序化 USD fixture（至少两个可独立编辑的几何对象 A/B，第三个未修改对象或其他非目标属性用于负面检查，必要的固定相机、灯光和材质/显示色）。允许复用现有 Tile/Marker 的设计，但应使用独立的 Phase 0.3 实验空间，不覆盖冻结 fixture。

1. 创建初始已发布 revision R0；记录 USD 层和依赖的 hash、实际组合值和属性来源。
2. 在 Studio 中从 R0 打开 Stage，创建 Human Edit Session H，指定 H 的独立工作层为合法 EditTarget。
3. 在独立 Python DCC Worker 中从同一个 R0 打开 Stage，创建 Program Edit Session P，指定 P 的独立工作层。
4. H 只修改 A，P 只修改 B。工作层身份、文件路径、actor/source、base revision 必须可区分；H 与 P 不直接写入同一个工作层和已发布层。
5. 独立检查 H、P 各自意见、合成结果及未授权变化。发布前 R0 和原始资产仍保持原 hash，不因预览/编辑隐式写入。
6. 在受控预览中使 A、B 的预期修改可见；明确工作层强弱关系、冲突时的预览策略，以及预览是否保存。不得把预览状态冒充已发布版本。

H/P 可以是独立进程的实际重叠编辑任务；P 使用确定性 CLI/Python Worker request，不启动真实 Agent。证明真实独立 PID、同一项目、同一基准 revision、同一 SDK Build Identity，不能仅在一个 Python 进程中模拟两层便宣称跨 Runtime PASS。

## 5.2 变更集合与检测

实现或复用具有足够能力的变更记录（至少在本阶段白名单范围内）：

- 受影响的 Prim path / property path，必要的 time sample/metadata 标识；
- 编辑前 expected revision/基准值或属性意见、编辑后值/意见；
- actor、session、工作层及基准版本、命令身份；
- 重试、失败、取消或关闭后的状态。

应比单纯“最后写入者获胜”更严格。不同进程写工作层时，也应进行适当的同一 session 写入所有权/期望 revision 检查，避免同层被并发覆盖。

对并发冲突设计明确、保守且可复验：

1. 两个会话在同一基准 R0 上修改同一属性，不允许以 Layer strength 静默解决发布冲突。
2. 对 stale expected revision，至少必须拒绝发布、返回结构化冲突信息，并保留双方意见及已发布版本；不能悄悄覆盖。
3. 对不相交的白名单属性变更，允许采用保守的“拒绝过期 revision → 显式重新基线/重放 → 验证 → 再发布”流程。第一版不强制自动 merge；应演示 H/P 的两个不同对象变更最终可以受控地共同出现在新发布版本中。
4. 对无法可靠判断的删除、路径变更、复杂 composition/引用、列表操作、时间采样等，本阶段拒绝或标明不支持，而非猜测自动合并。明确冲突检测的保证范围，即使采用全 revision 保守冲突也不能虚假宣称属性级通用合并。
5. 明确冲突错误的原因、当前 revision、session base revision、已知冲突 Prim/property（在已实现范围），并给调用者足够信息选择保留、丢弃或重新基线。

## 5.3 权限、路径和数据完整性

- 保护基础层、历史 revision、其他 session 工作层，以及非允许 Prim/property；通过应用层和可验证路径/层所有权策略拒绝越权写入。
- 保留已有白名单、输入尺寸/类型/finite 数值、项目根、symlink/path traversal 等保护，不为“通用 SDK”扩大成任意 Python/命令/路径执行接口。
- 若对读入 USD 的 composition 路径开放新的能力，先审计允许的引用/sublayer/资产来源。首版只需受控本地生成的 fixture 及项目内依赖；验证未知、缺失或越界依赖应拒绝。不要承诺不受信任 USD/插件的完整安全沙箱。
- 检查非目标层、对象和属性的实际内容/结构，不仅比较目标位置数值。拒绝、异常、取消后原始已发布数据保持一致。
- 继续使用受控项目根和现有 Runtime 启动方式；日志、manifest、输出不得泄漏凭证或无关机器敏感路径。

---

# 6. Task 04 — 受控发布、版本与回退基础

本阶段需要实际可用的最小发布闭环，而不是空的 `publish()` 接口或仅输出一个不同文件名。

## 6.1 发布合同

- 创建会话时获取当前有效 revision 与工作层归属。
- 发布前检查 session 状态、expected revision、提交权限、工作层变更与受保护依赖的完整性。
- 在同一项目的提交保护机制内完成“检查 current → 检查会话及组合 → 生成并验证候选 revision → 正式切换发布指向”。所有正式发布路径遵循同一互斥/CAS 规则，避免 TOCTOU。优先复用已有锁与临时文件/原子替换经验，锁的粒度和语义需审计。
- 先在临时位置或新版本路径构建完整候选、验证真实 composed Stage，再以可验证的原子更新方式切换 authoritative revision pointer；不要让读取者看到部分写入的版本。文件系统范围、相对引用在最终位置的解析、必要的持久化/失败处理必须明确。不能把跨文件原子性、断电 durability 或网络文件系统适用性当作天然成立。
- 发布记录含 revision/base/parent（适用时）、会话、变更、依赖标识、结果、诊断，能追溯发布输入。
- 未完成候选、写入失败、模拟失败注入或退出后，不得成为 current；保留或按明确的安全策略标记/清理只属于本次实验的临时数据，禁止清理用户文件。重启能够判别未完成候选与已发布结果。
- 发布后旧版本保留，不再被修改；会话可关闭或进入显式新会话；不得默默吞并用户未保存编辑。

## 6.2 最小版本回退

提供可运行的版本列表/查询、打开指定历史 revision、恢复发布指向的接口或 CLI：

1. 从 R0 经独立修改发布 R1，再发布 R2。
2. 验证 R0/R1/R2 的组合值、属性来源、依赖和文件 hash。
3. 明确执行回退：恢复到 R1 或形成基于 R1 的新 revision，保留历史及回退记录；不得覆盖 R2。
4. 新进程、Studio 都能正确读取回退后的权威版本。
5. 在 stale session 上尝试发布，仍按冲突规则处理；回退不让旧会话绕过 revision 校验。

不要把简单回退发布状态与 OpenDCC 原生 Undo/Redo 混淆：

- Undo/Redo：本地未发布编辑会话中的命令历史。
- Publish/Rollback：已发布 revision 的管理与记录。

如需在创建新版本后继续保留 UI Undo，应定义其合法作用域；不得以跨版本重置整个原生应用掩盖数据丢失。

---

# 7. Task 05 — OpenDCC Workbench 与独立 Worker 实际联调

## 7.1 最小 GUI 适配

使用现有 OpenDCC 工作台、原生控件和项目侧 Python package。必要时在现有测试面板上增加最小会话/预览/刷新/发布/冲突信息按钮或自动化测试入口，避免另建产品 UI。

重点：

- 打开托管项目的真实 Stage，并在实际原生 Stage 中设置合适的 EditTarget。
- 使用原有 Viewport 进行真实拾取、移动/编辑 A，并通过原生命令栈验证 Undo/Redo 只影响 H 工作层。
- Worker 通过既有受控 Runtime/IPC/Gateway 路径修改 P 工作层；使用真实后台进程，不在 GUI 主线程直接执行可能阻塞的计算、文件工作或子进程等待。
- 通过现有 QProcess 信号、项目侧事件/查询或其他明确可验证的最小 IPC 方式通知 Studio。定义刷新时机、版本、变化类型、失败处理与 GUI 主线程更新的边界。v0.3 首版允许显式刷新或明确的事件触发刷新，不强制实现操作系统级实时文件监控或长期常驻服务。
- 验证跨进程写入后本进程能真正 re-open/reload/更新 composition 和视口，而不是只显示“操作成功”；检查 PXR Layer registry/caching、原生 Stage 的当前 EditTarget/当前 Root、选中对象及非目标属性。
- 在 H 有未保存的本地意见时，禁止直接使用全 Stage reload 丢弃 H。可以在保护工作层后重组装预览、在不覆盖 H 的独立 Stage 查看 P，或明确拒绝不安全刷新并让用户选择再继续。最终必须演示 H 的编辑仍在，P 的非冲突变更也可以在受控工作流中被 Studio 显示。
- 预览/发布/回退后恢复合法 EditTarget。禁止直接让原生 Ctrl+S、Save As 等受控实验路径将修改写到已发布历史层或其他 session。审计并测试所有本阶段实际启用的保存入口；无法覆盖的入口应禁用/拒绝或明确不支持该路径，不声称已经完成全应用写入安全治理。
- 维持已有的 Qt6/PySide6、Storm GPU 视口、DPI 坐标、拾取、拖动、撤销、重做、保存和现有 reload 功能。不要替换 renderer，不要在失去 GPU 验收时静默走其他 renderer。

## 7.2 实验脚本要求

编写一个可重复运行的 Phase 0.3 独立入口（命名可沿用项目习惯，例如 `scripts/unified/authoring-slice.sh`），有明确 headless / GUI 模式、随机或唯一任务目录、隔离数据和日志。

至少实际验证：

- 两个不同 PID 使用相同 SDK Build Identity 打开同一项目/同一 R0。
- 独立工作层由相应 actor 编辑，正确的组合与属性来源，未授权数据不变。
- 可重复的 H/P 发布顺序、stale session 拒绝、显式重新基线后的非冲突共同结果。
- 同属性冲突及层归属错误拒绝；外部新进程读取结果。
- 原生拾取、真实 GUI 拖动、Undo/Redo、工作层保存、Worker 更新与安全刷新。
- 在未保存意见情况下刷新不丢数据，冲突清晰可见，GUI 无长期阻塞。
- 发布与回退后的实际 Storm 图像及结构检查，历史层/资产 hash 保持一致。

保留原始日志、事件、真实 Layer/Prim/Property 检查、实际 GUI 图片或帧序列。应用状态、视口 framebuffer 及 composed Stage 一起作为证据；不能使用伪造图片、mock GUI、仅日志字符串来代替真实联调。没有可用图形会话时标记 GUI 项 BLOCKED，不能宣称全阶段 PASS。

---

# 8. Task 06 — 工程回归、上游维护与后续扩展边界

1. 在项目侧汇总 USD Core 的正式/实验 API 和使用方式（Python/CLI/C++ Native Adapter），编写简洁可运行例子。保留现有 Capability Registry 及 Tool Contract，但不进行全面迁移或 Registry 重构；只按当前需求扩展实际使用的小接口。
2. 对 Phase 0.3 的新增/适配模块建立单元测试、跨进程集成测试、真实 GUI 测试；通过当前仓库已有 test runner 完成全量既有回归。确保旧 smoke profile、CLI、Runtime/SDK identity、错误及只读检查不回归。
3. 重放 Phase 0.2 的相关 H gates，至少 native identity/加载路径、原有 headless 与 GUI slice、Gateway/pytest 和安装产物的相关 smoke。若未改原生构建、锁、ABI、patch 或打包链，按影响范围使用已冻结基线证据加本次回归，不强制无意义全量重编；若触及这些内容，必须重跑受影响的 H gates 及相关重新装配/重定位验证，并逐项说明实际结果。若新增模块应进入现有产品包，验证实际装配包含它、旧安装未被覆盖、解包启动和新入口真实可用。
4. 记录新增原生扩展、上游文件修改/overlay 的精确清单，给出每一项原因、API/ABI 变化、可否留在项目层、上游升级时处理方法。禁止仅为了统一管理而重写 OpenDCC 应用核心或大量手工复制上游源码。
5. 做最小的重复编辑/发布/读取压力与故障测试，使用确定性数量、真实重开检查、相互独立进程的竞争发布测试。记录执行次数、耗时、RSS（可测时）、失败分类。不得对生产场景、无限时间或跨平台作未经验证的外推；第一阶段不设不合理绝对 FPS 指标。
6. 更新必要的现有架构及路线文档，明确新阶段安排和“不依赖真实 Agent”。不要借机重写此前的无关 Agent、Harness、项目文档；保留已有用户修改并在报告中区分。
7. 输出 Phase 0.4 的有限衔接清单：USD Core 已暴露的 authoring 合同、需要审计的 OpenDCC 计算模块、未来 Geometry/Material SDK 所需数据访问和写入边界、当前待验证的计算库。不得提前做全面 DCC Capability Audit 或引入计算库。

---

# 9. Regression & Acceptance Gates

按照以下 Gate 逐一实际运行、记录命令、环境、退出码、证据位置和限制。可根据仓库实际 API 优化测试脚本，不得降低所要求的语义或以 mock 替代要求真实执行的项目。

| Gate | 目标与验收条件 |
|---|---|
| U30 | Phase 0.2 基线已安全冻结，实际 tag/commit/lock/产物身份明确，保留现有用户工作 |
| U31 | Task 01 USD Core 复用审计完成，真实源码/API/Binding/构建状态有证据；Stage/Layer/Session 的设计与实现边界明确 |
| U32 | 新托管项目可创建/重开，基础和发布层受保护，真实 USD composition/依赖/属性来源正确；旧 smoke 仍可运行 |
| U33 | GUI/独立 Worker 或相应 native/headless 真实进程身份可核验，独立 Stage 从同一 revision 打开；共同 SDK Identity |
| U34 | H/P 独立工作层编辑两个对象，非目标对象/属性、R0 与基础层 hash 不变；EditTarget 和意见来源经结构检查 |
| U35 | stale expected revision、同属性写冲突、同层并发/错误归属被拒绝；至少一次不同对象变更通过受控再基线流程共同发布 |
| U36 | 受控发布成功，新版本经独立进程重开；竞争发布只有符合合同的候选生效；失败注入/异常未损坏 authoritative current 和历史 |
| U37 | 历史版本可列举、重开、回退；回退结果经过新进程/Studio 读取，版本与历史完整；旧会话仍不能绕过 revision 检查 |
| U38 | 真实 OpenDCC/Storm 原生拾取、拖动、Undo/Redo、工作层保存正常；受控预览/刷新/发布/回退显示实际变更且 EditTarget 合法 |
| U39 | GUI 存在未保存意见、Worker 更新、冲突及 Worker 失败的情况下，受控刷新不静默丢弃或覆盖意见，GUI 可继续交互 |
| U40 | 错误路径、symlink/越界写入、未授权 Prim/property、无效数据、损坏/缺失依赖、受保护层写入等测试按实现范围实际拒绝；原数据不变 |
| U41 | 原有自动化测试及相关 H gates 回归；原生/发行变更时追加所影响的 ABI、加载、打包与重定位验证；记录实测和未测项 |
| U42 | 设计、API、测试、复现步骤、完整阶段报告、证据与升级维护记录齐全，可从已冻结基线重现当前成果；未越界开发后续阶段 |

每个 Gate 的状态只能是 PASS、FAIL、BLOCKED、NOT_RUN、PARTIAL（遵循仓库规范）。有错误则保留首次失败、修复理由及重新运行证据；不要删除失败记录。U30 的前置冻结未通过时不得继续修改代码；其他 Gate 若因明确阻塞无法继续，记录依赖、重现、替代方案与影响，不能宣称整个 Phase 0.3 验收成功。

---

# 10. 交付物

沿用现有项目结构，不强制新建与实际设计不符的文件。至少交付：

1. **Phase 0.2 冻结证据**：Git commit/tag、实际身份、选择性冻结清单、构建及回退记录。
2. **实现代码**：统一 USD Core 的必要模块、OpenDCC/Worker Adapter、可执行 Python/CLI API 及实际需要的 C++ Binding 增量（如有）。旧版入口兼容。
3. **最小真实实验资产**：由代码生成的受控项目、独立工作层、版本/发布/冲突/回退记录。保留原始生成代码与参数、seed（适用时），大型运行产物留在指定实验目录。
4. **自动化验收**：结构、权限、版本、失败、跨进程、GUI/Worker 及现有回归脚本和测试。无任意模型推理前置。
5. **架构与学习文档**：例如 `docs/architecture/UNIFIED_USD_CORE.md`（实际路径可调整），说明职责、Stage/Layer/Session/Revision 数据模型、C++/Python/GUI 边界、编辑/发布协议、冲突检测范围、刷新与 Undo/Rollback、保存路径、复用/patch 与上游维护规范，以及未来 SDK 接入方式。按 AGENTS.md 在 `docs/learning_notes/` 记录 API 实验、失败及实际限制。
6. **Phase 0.3 报告**：`reports/PHASE_0_3_REPORT.md` 及 `reports/phase-0-3/` 的轻量证据；大日志按项目规则记录实际位置和复现方法。

报告必须包含：

- 真实进场与结束 Git 状态，Phase 0.2 冻结结果，Native SDK/Runtime/Build Identity/上游 pin。
- 实际审计矩阵：OpenDCC 功能哪些已复用、直接封装、不能 Headless 使用、增加了哪些接口；如没有新增 C++ 扩展，说明如何利用现有接口。
- 从主要架构决策到实际文件/类/接口的映射，示意图应与真实运行链路一致。
- A/B 对象在各个 revision、工作层和最终组成 Stage 中的数值/属性来源/依赖/文件身份及相应 hash。
- 不相交变更、同属性冲突、过期版本、权限错误、失败注入与回退的现场证据和结果。
- 实际 Storm 截图/帧序列、GUI/Worker PIDs、事件次序、刷新/撤销重做及 dirty-state 实验结果。
- U30–U42 明细、命令、退出码、证据、限制；既有 pytest 与受影响 H gates 结果。
- 不支持的编辑类型、冲突粒度、进程分离的边界、原子提交的文件系统/故障模型限制、未测平台/发行风险，不能声称完成通用并发编辑或生产级协同系统。
- 精确文件清单、upstream overlay/patch 变化、更新及复现成本。
- Native Mainline / Storm / Unified USD Core / OpenExec / Cycles / 真实 Harness / Phase 1 分别列出状态，后四项本阶段不得被虚假宣称完成。
- 明确 Phase 0.4 的前置条件和待处理问题。**停止执行，等待用户确认 Phase 0.3；不要开始 OpenExec、专业 SDK 或旧沙发实验。**

---

# 11. 实施顺序与停止条件

请严格按下列顺序进行：

1. Task 00：确认真实仓库、已验收 Phase 0.2 证据、安全冻结及基线。
2. Task 01：只读源码/Binding/Runtime 审计，确定复用与设计边界。
3. Task 02：实现最小项目、Stage/Layer/Edit Session 管理与合同、独立 headless 测试。
4. Task 03：工作层隔离、变更检查与冲突检测，先测试真实多进程。
5. Task 04：受控发布、失败保护、版本回退。
6. Task 05：复用原生 OpenDCC 界面，接通受控 GUI/Worker 编辑与预览链路，验证 dirty-state、Undo/Redo。
7. Task 06：工程回归、维护审计、记录真实证据，交付阶段报告。
8. 逐一检查所有 Gate，遇到问题修复或明确 BLOCKED；停止等待用户验收，不自动进入后续阶段。

本次验收的核心不是代码规模或接口数量，而是能够以现有 OpenDCC 工作台、独立 Python/C++ Runtime 和真实的 USD 数据，证明基本的 **“读取 → 独立工作层编辑 → 校验 → 受控预览 → 发布 → 版本回退”** 闭环，并在并发与失败情况下保护原始数据和用户未发布编辑。

只有这一基础稳定以后，才值得在 Phase 0.4 对 OpenDCC、已有算法、专业计算库实施全面能力审计与计算验证，并在后续阶段逐步建设 Hitchcock DCC SDK。
