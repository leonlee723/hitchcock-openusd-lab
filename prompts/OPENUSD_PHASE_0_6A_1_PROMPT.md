# Hitchcock — Phase 0.6A.1
## Physical AI Source Integration & Customization Foundation
### Genesis World + Quadrants：源码控制、可重复构建、独立 Runtime 与定制化基础

版本：v1.0 | 日期：2026-12-26 | 执行者：Codex  
适用仓库：`hitchcock-openusd-lab`  
前置：Phase 0.6A 已通过限定研究验收（Limited Acceptance）  
配套：`ROAD_MAP_V0_5.md`、`OPENUSD_PHASE_0_6A_PROMPT.md`、`OPENUSD_PHASE_0_6R_PROMPT.md`  
首验平台：本机 Ubuntu 22.04 Linux x86_64 / RTX 3080 Laptop 16 GiB / CUDA 12.8.1（以实际探针为准）

**这是一次真实源码集成、原生编译、运行时绑定、回归及定制化演练，不是源码下载、技术调研或 Python 包装工作。** 成功必须证明 Genesis World 和 Quadrants 的实际执行代码与二进制来自 Hitchcock 管理的锁定源码；仅将源文件放入 third_party、用已有官方 wheel 安装、import 成功或修改版本字符串，均不算完成。

本阶段获得核心组件的自主维护能力，但不提前确认正式产品求解器选型，不展开物理引擎重写、编译器改造、完整 SDK 产品化，也不提前实现真实 Harness。阶段完成后等待用户审阅。

---

## 1. 产品战略、范围与研发原则

### 1.1 目标

Hitchcock 长期定位为 **AI-Native World Authoring Platform**。DCC Studio 是第一个产品，Film Studio、Robotics Lab、Physics Lab、Agent World、Generative Renderer 是后续独立应用/插件候选，不恢复 Film 优先架构。

Physical AI 是核心能力，包含 World、Physics、Perception、Action、Intelligence、Feedback。AI Physical Authoring 将视觉/程序化资产转为可计算、可验证的物理资产，区分用户指定、实测、推导、估计、未知物理属性，保留来源、审批、单位及误差；生成式 AI 不拥有唯一世界状态。

本阶段的组织决策：
- L1 核心架构组件：OpenUSD/OpenExec、OpenDCC、Genesis World、Quadrants、待 0.6R 选择的正式渲染候选。应保持源码、版本、构建、更新和定制的可控性；不等于必须将每个核心项目全部 Subtree 化。
- L2 关键框架：已有 Strands 和 OpenHands SDK/Tools 源码集成，保留现状。
- L3 专业算法/通用依赖：libigl、OpenSubdiv、MaterialX、NumPy、Torch、TBB 等，根据作用锁版本和构建；不为源码集成目标递归 vendoring 所有依赖。
- Newton+Warp 是备选研究后端，保持原 wheel 与证据，不继续双正式后端开发；本阶段不引入其 Subtree。Cycles Hydra 的正式源码集成待 0.6R 验证及选择；OpenUSD 保持现有锁定源码独立构建。

责任边界：

```text
Hitchcock UI / Application / (later) Agent Harness
    -> World SDK / capability contract / authoring & validation
       -> USD Core: persistent scene / revisions / layers / stable prim identities
       -> ordinary C++/NumPy / professional algorithms / OpenExec (pure evaluation)
       -> Quadrants worker (selected high-value numerical workloads)
       -> Simulation Runtime: time, actions, observations, state ownership
           -> Genesis adapter -> locally built Genesis -> locally built Quadrants
       -> Hydra / renderer: consume validated USD scene and snapshots
```

**原则：控制源码、最小补丁、适配层优先、证据驱动。** 源码纳入不是无限 fork；物理语义、USD authoring、项目身份、GPU 预算、IPC 和 Agent 规则尽量位于 Hitchcock 自有代码。确实存在上游接口缺口时，才修改对应最小上游模块，独立记录补丁和回归。不得将 Hitchcock 业务逻辑塞入 Quadrants 编译器或者 Genesis solver。

### 1.2 与其他阶段的关系

规划中在 0.6A 和 0.6R 之间插入本独立阶段：

| Stage | 核心工作 |
|---|---|
| 0.6A | 已评估官方 wheel 和候选路线 |
| **0.6A.1** | Genesis World、Quadrants 源码集成、独立可重复构建、运行时真实来源、最小定制化及更新演练 |
| 0.6R | Cycles Hydra 实际构建，物理/Exec/Quadrants 与渲染及感知互操作 |
| 0.6B | World SDK、Provider/Capability Registry、身份与通用 Authoring 基础 |
| 0.7–0.9 | 核心能力产品化，按既定阶段进行 |
| 1 | 旧沙发案例重建与基本物理化 |
| 2 | 真实 Agent/Harness 集成 |

若 0.6R 已开始或已被独立完成，不删除、回退或重做它；0.6A.1 可在其之后执行，但 0.6B 前必须审阅本次结果。0.6R 已有基于 wheel 的实际结果须保留对应 backend identity，不能冒充源码版本；源码版本选择需补做必要的渲染互操作回归。

本阶段只针对当前最新有效的仓库 Roadmap 做最小新增说明，标记 0.6A.1 的实际状态及与前后阶段的依赖。不要重写历史 ROADMAP.md 或未经确认覆盖用户的多个草稿；若 authoritative 文件不明确，新增本期 ADR/路线补充，注明待合并范围。

### 1.3 必须验证（P0）

1. 两个项目确切来源的完整构建所需源码，纳入 Git Subtree 或经用户批准的等效源码级策略，保留上游可追踪性。
2. 实际从锁定本地源码编译 Quadrants 原生核心及必要运行资源，构建 Genesis，形成可重复安装的本地 wheel/工件。
3. 在独立 managed Python/uv Runtime 中明确安装、加载、执行本地构建的两个组件，而不是官方 wheel、editable 脱离版本的源码或远端 fallback。
4. 实际 CPU + CUDA 数值与刚体回归，验证构建版本/ABI/Toolkit、USD 显式导入、既有 OpenExec/Quadrants 文件桥、状态动作与最小传感、标准 USD 交接。
5. 验证能够修改两个组件的源码、重建并证明真实改动由运行时执行（以最小诊断或功能扩展为选择，不改物理算法）。保持原版源码构建对照，回归可逆。
6. 验证本地 Git 更新、补丁保留、干净重建、回退和拒绝混入错误版本；原项目基线与工作区不污染。

### 1.4 禁止或延期

- 不重写 Quadrants LLVM/JIT/compiler、恢复整套 C-API/AOT、重做 OpenExec、CUDA 内存共享、创建新的 GPU scene database、直接把 step 塞入 OpenExec。未来如实验证实际接口缺口后专项评估。
- 不为追求性能随意改 solver、接触参数、材料本构、精度、积分策略、测试阈值。0.6A 限定盒体、接触穿透、进阶能力风险仍然存在。
- 不正式引入 Newton/Warp/Cycles 第三套或更多源码，不重做 0.6R 渲染专项，不改正式 SDK 26.11.1、OpenDCC/Qt6、CPython、ABI、原发行包。OpenExec ON、MaterialX ON 的独立候选继续隔离。
- 不引入真正 Agent、LLM、Film、Atlas、ROS2、整套 Robotics/RL、真实机器人、旧沙发制作或完整插件框架。不改产品名。
- Programmatic First，仅自建 primitive/mesh/标靶。不下载、运行、提交外部模型、素材、贴图、HDRI、骨骼、机器人描述、权重、训练数据或资产包。若必要上游构建资产不可与素材分离，清点、核实用途和许可，取得批准后再引入；不得偷偷将模型资产随源码 vendoring。
- 不升级全局 Python、驱动、CUDA Toolkit、系统 C/C++ 库，不 sudo、不全局 pip install、不接受未经确认的新商业许可、不上传用户资产。对大的源码/LLVM/子模块或依赖下载、长时间构建，先列网络量、磁盘/RAM/VRAM/时长、并行限制，按环境要求取得授权；不得绕过网络或安全限制。
- 不覆盖历史报告、输入和原始实验目录；不修改已验收清单以消除差异；不 git reset --hard、clean、stash 用户工作、不强制切分支、不自动 push 或覆盖 tag；不提交大型缓存/venv/build/db/密钥；不以 process isolation 宣称安全沙箱。

---

## 2. S01 — 进场审核、Git 基线和冻结

读取 AGENTS.md、README、当前 ROADMAP/ROAD_MAP v0.5、ARCHITECTURE、RUNTIME_MANAGEMENT、COMMUNICATION_PROTOCOL、THIRD_PARTY、VERSIONS、EXPERIMENTS、third_party/README、scripts/subtrees.py、0.4/0.5/0.6A 报告及 0.6R prompt/在途报告（如有）。

审核时实际状态（不是永久假设）：
- 0.5 HEAD `1e58d86e5f50cec210f833bd7e25ade30bac49e6`，annotated tag `phase-0.5` 对象 `3197fa0aa5bde6c1f76d24de61d55eb6bfd192d1`。
- 原仓库 third_party 下有 opendcc、strands-agents、openhands-sdk、openhands-tools；upstreams.json/scripts/subtrees.py 为已有管理基础，不直接当成支持 Genesis/Quadrants 的通用工具。
- 0.6A 尚未提交，工作区另有历史 tracked/untracked 用户文件。当前 HEAD、分支、index、worktree、tag、refs、状态须重新检查。
- 0.6A 报告研究 Gate 10 PASS/3 PARTIAL（A06、A11、A12），202 pytest passed；历史回归初次中断后补齐另 19 项。只认原已记录范围。
- 0.4、0.5、0.6A delivery 白名单 111/110/402 项（各包含 checksum 本身）；checksum 110/109/401 条、本地索引 105/595/784 条；先前独立审核全一致。新进场重新校验，不根据数字强行修正真实文件。
- `reports/phase-0-6a/world/handoff.json` 的实际内容 14 个文件均有源 identity；已有 motion.usda 是 Newton CUDA nt4，不是 Genesis；gs4/gs5 等真实 Genesis 轨迹在原始实验根，完整渲染留 0.6R。
- 0.6A 真实 CUDA 工具链：driver 580.196.07、sm86、Toolkit 12.8.1、nvcc 12.8.93、Torch 2.8.0+cu128。Newton/Warp 的 +cu12 实测报 CUDA 12.9，保留原事实，不称严格 12.8。

### 2.1 保护与冻结策略

1. 记录 git status --porcelain（含 ignored 范围摘要但不读取密钥）、当前分支/log/tag、staged diff、现有 worktree、dirty/untracked 路径归属和重要基线 hash。不要递归扫无关用户文件。校验原交付白名单、SHA-256、local-files.json 的大小和 SHA、文件路径合法且无意外链接，原生 SDK/发行锁、已有 subtree 的真实身份及历史证据。
2. 若尚未冻结 0.6A：提供实际待提交白名单和拟 commit/tag。**需要用户明确授权才能单独冻结既有 0.6A。** 授权后，确认 index 无其他用户内容，选择仅已验收的交付 white-list（历史含摘要共 402 项，按实际确认），保留原始字节，单独 commit + annotated tag（建议 phase-0.6A 或按现有命名惯例，不覆盖）。不把原有非交付用户改动、0.6R 进度、.lab 或缓存混入；不为方便提交重写旧文件。未授权，保持其未冻结状态并记录待审批。
3. Git Subtree add/merge 往往需要干净工作树。**不要在现有 dirty worktree 强行操作。** 在用户授权本期必要本地 Git 操作的范围内，建立明确的新候选分支与隔离干净 worktree（例如 phase-0.6a1-source-integration），以实际已验收 HEAD/经批准冻结的 0.6A 为基础。新的 worktree 使用独立 build/cache 目录；只读引用原目录的原始证据，必要时复制验证后的 0.6A 实验代码/fixture 到新的临时根运行，不将未冻结用户草稿偷偷提交。如果未取得创建分支/提交授权，可先做源码审计及隔离构建探针，Git 正式集成标 BLOCKED。
4. 两个子树引入、集成 metadata、必要补丁及本期试验分别提交。禁止提交到用户正在工作的分支，直到明确合并授权；最后给出候选分支、commit list、拟合并方案，保持原 worktree 状态。若用户明确批准选择性合并，检查当前 HEAD、工作区不冲突和审核白名单后单独处理。严禁 push。
5. 0.6A 原始目录不允许被本期运行脚本写入。旧脚本可能硬编码 .lab/physical06a、env、home、cache、gates。采用本期受控 wrapper、路径覆盖或复制测试驱动；记录适配差异，不能修改旧验收对象，也不能变更其算法与断言。所有本期新记录有新 run_id。
6. 首轮提供资源及构建计划：实际系统/CPU/RAM/free disk、GPU/VRAM，现有 compiler/CMake/Ninja/LLVM/uv/Python、CUDA，磁盘与网络/耗时预算，最大编译并行数、JIT/cache 隔离、停止条件。没有大构建授权则分别报告可做部分，不跳过 Gate。

产出：entry/refs/dirty/baseline.md、inputs.sha256、resource-plan.json、freeze/approval 记录。出现历史摘要不符或归属冲突先暂停相关操作，说明原因和待修项。

---

## 3. S02 — 上游源码、原生构建依赖及许可审计

### 3.1 精确来源（已记录候选，不替代本次核验）

| Component | Phase 0.6A version | Reviewed upstream SHA |
|---|---|---|
| Genesis World | 1.7.0 | 1b0fa6340ec76f0b711b880cb9fc2cf4925807a6 |
| Quadrants | 1.6.0 | fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc |

官方入口：
- https://github.com/Genesis-Embodied-AI/genesis-world
- https://github.com/Genesis-Embodied-AI/quadrants

先读取 `.lab/physical06a/src/` 的实际 LICENSE、README、pyproject.toml、CMakeLists、源片段和 refs，以及 `reports/phase-0-6a/sources`、`gen-packages.json`、`experiments/physical06a/{gen.in,gen.lock,extra.lock,torch.lock,README.md}`。这些为已审核资料，不是完整源码 checkout 或源码构建证明。

向官方仓库按锁定 SHA 验证 release/tag 对应关系（不要猜 tag 名）、Git tree、子模块/LFS refs、签名或 provenance 可用性、实际 source build 文档与测试。如果此前审查 SHA 与 wheel 发布时间/标签不严格匹配，明确证据差异，禁止伪称完全等价；先研究差异，版本更换或改动依赖合同需明确授权。优先保持 1.7.0/1.6.0，不为了编译方便直接升级到 HEAD。

### 3.2 完整源码与资产范围

要获取真正可构建的 upstream source，不是只复制 genesis 包和 quadrants Python wrappers。至少保留必要语言前端、native core、IR/JIT 编译与运行时相关源码、绑定、构建脚本、配置、版本机制、kernel 资源、构建必要 header/bitcode 生成规则、测试、许可证和声明。精确范围以当前源码为准。

审计全树：代码、必要运行资源、test fixtures、子模块、native deps、gitlink/LFS 对象、模型/图像/字体/机器人资产/训练数据、自动下载脚本、测试对外网络调用等。外部资产审批优先；不盲目下载所有 LFS/submodules 或仓库巨大素材。审查构建、打包是否会隐式获取 binaries、资源或执行网络安装。

默认完整核心源码树，如需剔除不必要资产/示例，采用确定性可复现筛选策略，记录精确文件路径规则、blob/tree hash、gitlink mode、每个排除项理由及其对构建/测试影响。对于保留的必须子模块，独立锁原始 URL + commit、构建方式，防止 squash 导入丢失内容；未经审计不要递归初始化所有子模块。对不能移除但又需用户批准的资源，先阻塞并解释，不能用空文件冒充。保留足够的上游测试源码，不要求引入大模型和全测试资产。

### 3.3 版本、构建工具链与许可证清单

逐项记录原生依赖（具体名称/版本以锁定源码自行核验）：
- Quadrants 当前 pyproject 的 scikit-build-core、nanobind、NumPy headers、setuptools_scm、CMake/Ninja，以及 native/JIT 所用 LLVM/其他工具链、LLVM 版本和组件、CPU/CUDA API、GPU code generation、device runtime/bitcode/资源生成；核对实际 submodule、预编译 SDK 或下载的 build dependencies。
- Genesis 当前 pyproject 的 setuptools/Cython 构建流程、可选 USD/renderer/dev extras、与 Quadrants 1.6.0 的精确兼容、Torch、numpy、物理/几何/图形依赖（如 libigl、manifold、图形 native 扩展等，按锁定版本）。
- CPython 3.12.16、Python extension ABI/soabi、平台 wheel tag、Compiler/GCC/Clang/stdlib/LLVM、CUDA Toolkit/driver/sm、TBB 等是否与本次正式环境或独立候选冲突。
- 0.6A 中实际 `gen.lock` 为中间态，Torch 安装后 nvrtc/nvJitLink 曾由 12.9.86 替换为 12.8.93。应从实际 installed metadata + 原锁与记录重建一致依赖图，不把多个冲突 lock 一起解析，不用更新依赖掩盖失败。
- 许可证：两项目当时根 LICENSE 为 Apache 2.0 的审计结论需重新验证；保留 LICENSE/NOTICE、源文件头及修改告知义务。第三方 native、工具链、预编译依赖、资源、字体、CUDA/Torch/图形相关依赖分别登记，开源根许可证不等于所有依赖的商业及再分发结论。真实二进制分发及闭源产品合规保留待专业审查；不接受未经批准的新条款。避免将本阶段实验构建宣称可商用发布。
- Linux x86_64 本机实际验证；Windows、macOS ARM/Intel、Metal、ROCm/Vulkan 等只做锁定源码层调查，未实测写 NOT_RUN，不能以声明代替实测。CUDA 12.8 当前硬约束，不能为 build 默默换 13.x 或 12.9。
- 建立独立 build dependency / runtime dependency / optional capabilities 三张锁。若既有锁不适用于本地源码构建，记录准确原因，评估可接受的最小 build-only 新依赖，不修改旧锁，不默认启用所有 dev extras。

产出：UPSTREAM_SOURCE_INVENTORY.md 或结构化 JSON（source URL、release/tag、commit/tree、filtered tree、submodule/LFS manifests、license inventory、build/run dep closure、asset scope、resource budget、风险、实际状态）。新 API/构建选项以锁定源码、官方文档和实际命令为证据，不能根据名称推测。

---

## 4. S03 — Git Subtree 正式源码纳入与维护策略

### 4.1 目录及锁

目标（按实际组织优化，不强制重构旧目录）：

```text
third_party/
  opendcc/                   # 原样
  strands-agents/            # 原样
  openhands-sdk/             # 原样
  openhands-tools/           # 原样
  genesis-world/             # 新：可复现源树
  quadrants/                 # 新：可复现源树
  upstreams.json             # 兼容旧格式的新增精确 lock

integrations/                # 自有 adapter/launcher/身份核验，按实际现有模块
experiments/physical06a1/    # 本期独立构建验证代码和测试入口
.lab/physical06a1/           # 不入 Git 的 build、构建依赖、cache、wheel、运行环境
```

优先使用已有 git subtree --squash 管理逻辑。检查 scripts/subtrees.py 的现有 PROJECTS、selection、filtered_tree、snapshot、baseline、fetch、sync、verify；它目前针对 Strands/OpenHands 的 package 级筛选，不应硬套两项目的 layout/version/submodules。最小兼容扩展：
- 保留现有命令/API、旧 lock 和旧组件的验证语义；如新实现复杂，可独立脚本管理 physical backends，明确统一的锁入口，不重复 registry 或重写旧工具。
- 如全树引入，直接使用经确认的 commit tree；如筛选树，确定性生成并记录完整 source commit → selected path/mode/blob → tree → split commit 链，能在干净 clone 重现。不允许 zip 拷贝后伪造 subtree metadata 或提交无来源快照。
- 子模块/依赖未内嵌时记录其来源、SHA、解析/构建策略，保证 clean rebuild，不以个人绝对路径当唯一依赖。
- 先在干净分支导入一个组件、验证、记录独立 commit，再导入另一个。记录 Git commit、subtree dir/split、upstream refs/tree、import method、版本、实际路径、过滤 manifest、许可证、维护 owner/状态。上游原始导入 commit 不能混入定制逻辑；锁、脚本与改动独立提交。
- 如无法保留真实 subtree 语义（gitlinks、历史、LFS、资源不许可），先报告具体 blocker 并提出经审核的替代源码管理方案。未经用户批准，不能以 submodule/无历史 vendor 替代已指定 Subtree，还把 Gate 标 PASS。

### 4.2 版本身份要分离

版本不能只读 __version__。
- upstream identity: repository URL、release/tag、upstream SHA、upstream tree、selected tree、split.
- local source identity: subtree prefix+source tree/digest、项目本地 commit、patch-series IDs、dirty 状态。
- build identity: build inputs、toolchain/lock hash、feature flags、platform、abi、native/wheel digests、build id。
- runtime identity: Python 路径、installed artifact、native library maps、实际 device/runtime、cache provenance。

**重点：Quadrants 当前使用动态版本/setuptools_scm。** Subtree 内可能没有原仓库版本标签，导致父仓库 tag、Git 根或默认版本被误识别。读取锁定版本的 pyproject/build metadata provider 和 CMake 版本逻辑，测试实际 wheel metadata 和 native 版本一致性。通过其官方支持的构建版本输入、或最小显式 packaging patch 解决，设置值必须来自核验锁，而非手工伪造上游标签或全局修改 Git history。若用 setuptools_scm 的 override，确认当前实际版本支持、只在构建该包的子进程设置，保存参数及版本来源。Genesis 的 quadrants==1.6.0 要求必须满足经审查的本地版本；不要简单放宽约束、伪造元数据、允许 resolver 回到官方 wheel。版本号即使保持兼容 1.6.0，也必须有可区分的 local build ID/patch digest 和 wheel SHA。若选择 PEP 440 local version，先实测精确依赖比较和锁行为，不能无证据假设。
- 验证 git source lock 在 pristine tree 与 patched tree 两种状态，不能以当前已修改工作树和上游树直接相等为目标；本地 patch 要可独立定位。
- 禁止把父仓库生成版本误当 upstream、修改全局 git config、无控制 git describe、仅使用同名同版本证明二进制一致。

输出：source-lock.json/扩展 lock、真实 git subtree 日志、third_party README、THIRD_PARTY 最小 append 或本期专门文档、版本与源树校验测试。用户可从 source lock 独立验证原始来源、定制差异和可更新性。

---

## 5. S04 — Quadrants 本地原生源码编译

### 5.1 严格构建路径

从 S03 本地 third_party/quadrants 的真实锁定 pristine source tree 构建（经审核复制到独立目录或使用上游支持的 out-of-tree build）。记录实际源码树摘要及 build input identity。不能在 site-packages 复制 native extension 或从官方 wheel 提取 .so 冒充构建。源码 checkout 不需保留嵌套 .git；动态版本按 S03 可靠解决。

- 首先按锁定源码的实际构建入口配置 Linux CPU 与 CUDA 所需 native targets。真实检查 CMake options、LLVM target/backend、CUDA、nanobind、Python ABI、C++ toolchain、bitcode/runtime 资源的生成方式，不能凭模型发明 flag。允许一个同时支持 CPU/CUDA 的构建，也可分别独立构建；必须分别运行验收。
- 所有构建隔离在 `.lab/physical06a1/<build_id>/`，如 scikit-build 配置默认 source-relative build path，显式处理为独立 build tree 或在可清理副本运行，不污染第三方源树。使用受管 Python、uv/pip wheel/build 的确切受控依赖版本；可按实际支持 use build isolation，或显式预装锁定 build env 后关闭自动隔离下载，记录差异。不得自动从网络获取未审计的大型 LLVM/SDK/预编译库。
- 若上游确实依赖已构建 LLVM、工具链或 native dependencies，允许经过审核的预编译工具链（不是 Quadrants 自身核心二进制），记录准确来源、版本、构建/下载 hash、license、ABI。不要宣称整个依赖闭包都从源码编译。核心 native library 必须有本期真实编译命令、链接、安装及产物。
- 复用已存在 CUDA 12.8.1 工具链，明确 CUDA driver API/Toolkit/实际 JIT 路径（某些 GPU 后端可能运行时生成代码而不是 nvcc 编译全部 kernel），不要把发现 nvcc 当 CUDA 实跑。记录实际 PXR/Torch/CUDA/LLVM 加载关系。若仅 CPU 可构建，先保留 CPU 证据并按 GPU blocker 处理，不接受无声 fallback。
- 输出可安装本地 wheel/等效 artifact、METADATA、WHEEL/RECORD、native .so/bitcode/库文件摘要、ELF build-id（可取得时）、RPATH/RUNPATH、ldd/readelf/编译链接日志、源码到二进制的构建 manifest。优先有实际 wheel；editable 对照只能辅助开发，不替代 clean wheel install。验证 native core 的编译/链接证据和 wheel 内对应内容哈希。
- 单独 pristine-wheel 保存为 A1Q0，本期定制版另建 A1Q1（需要区分 source hash/patch 与 wheel digest），不覆盖同名 artifact。重建时避免复用旧官方 cache 或错误源码 variant；build cache/JIT cache 按 variant/device/toolchain 隔离。

### 5.2 实际执行

新空受管 Python 运行环境，仅从已批准本地 Quadrants artifact 安装，锁定传递依赖，确保无旧 quadrants namespace 混用或 global/siteuser path。

- CPU 真 kernel，CUDA 真 kernel：至少 Phase 0.6A 的真实 ndarray 点变换 & radius（固定 seed 6081，旋转平移）和简单 device-specific smoke；使用独立 oracle、有限值、形状、dtype、device、显式同步、错误设备拒绝。GPU 需有实际 qd device selection + native library/驱动实际活动/真实计算证据，不能用仅 import 或 CPU 结果当 GPU。
- 上游适用的 test_ndarray 等选择性真实测试，覆盖 kernel launch、host↔device、sync、错误 dtype/shape 等；测试范围、skip/xfail、原因和源码版本清楚，不盲目执行需要外部素材/网络的上游全套。
- 对比原官方 wheel 的实际 baseline，小/中/大 workload 各自热/冷、JIT、分配、上传、同步、读回和真实正确性。详细数值回归见 S07。

S04 PASS 需要核心 native 真实构建、CPU 和 CUDA 执行真实通过，并且 runtime artifact 与本地来源一致。仅编译通过或 CPU 通过均为 PARTIAL；CUDA 不可用则具体阻塞 0.6B 的产品选型，不能放宽硬件约束。

---

## 6. S05 — Genesis World 本地源码构建及 Quadrants 依赖绑定

### 6.1 构建与独立环境

从 S03 本地 Genesis pristine source tree 以实际 build backend 构建可安装 artifact。若项目部分扩展在运行时 JIT/编译或使用传递依赖预编译库，清晰列其角色、版本及来源；不能因为主包是 Python 就认为没有原生依赖问题，也不要求重写所有外部依赖源码。不得替换现有官方 managed Runtime、.lab/physical06a/gen、正式 pxr/C++ SDK、原 Python 环境。

设计至少三个互相隔离的变体（可顺序创建/运行，避免复制巨大 torch 多份造成资源风险）：
- WHEEL_REF：0.6A 官方 Genesis + Quadrants 及实际依赖版本。原环境保留只读，测试可在新 reference 环境或独立新缓存运行；若依赖无法复原明确说明。不得拿旧报告冒充当前新跑。
- SOURCE_PRISTINE：两者本地原版构建 artifact，一切实验相同输入、普通依赖锁、设备，区别为核心包构建来源。
- SOURCE_CUSTOM：S08 本地受控补丁构建 artifact，包含确切 patch digest 和 source/build identity。

建立本期独立 uv/runtime manifests、build/run lock、wheelhouse 精确映射。推荐：
1. 根据完整 resolved dependency lock 在独立 venv 安装批准的普通依赖（保留实际 torch 等版本和 RECORD；重封装缓存需说明与上游 wheel SHA 不同）。
2. 精确安装本地构建 Quadrants 与 Genesis artifacts；可通过经当前 uv/pip 版本验证的 locked local sources/explicit artifact path/离线 wheelhouse、受控 no-deps + 完整依赖先行安装和 pip check 等方式。不要将同名官方 wheel 留在有效选择集合；不要盲目运行 uv sync 之后又解析回官方包。
3. 从空 venv 实际重装一次，执行 dependency check，检查 installed metadata、dist-info、requires-dist、RECORD、实际 imports、extension paths、实际共享库 mappings 和 version provenance，一份报告同时证明 Python package 与 native extension 来源。如果安装后版本号对但 artifact 错误，必须拒绝。
4. 不把 .lab 中研究用 uv 重封装依赖 hash 当上游原始 hash；保留来源、hash 对应和本地 wheel path。明确哪些是本机可复用依赖，哪些为二进制再分发尚未评审。禁止为了满足“本地源码”而修改全局 site-packages 或简单把第三方源码加入 PYTHONPATH 混合 native binary。

### 6.2 实际 Runtime 路径

新建独立 experiment runtime/launcher，遵循现有 managed Python/uv 与 IPC 原则，不在主 pyproject、正式 runtime manifest、App GUI 或 SDK 引入默认依赖。仅受控独立进程运行 genesis/qd。
- 明确 Python executable、环境 ID、source/build ID、锁摘要、device、cwd、输入输出根、HOME/cache、env allowlist，no user site、禁止隐式继承他人的 LD_LIBRARY_PATH/Qt/PXR 路径。把本地 CUDA toolkit loader 保持在 runtime 层；先核查 Phase 0.6A 的 ctypes pre-load 策略及实际 mappings，不未经证据将系统路径塞进 Genesis 或 Quadrants 通用核心。
- 只从本机锁定 CUDA 12.8（`/usr/local/cuda-12.8/version.json` 重新验证）和 driver 提供的库加载；Torch +cu128 与实际 cudart/nvrtc/NVJitLink/cuBLAS/Lt/cuFFT/cuRAND/cuSPARSE/cuSOLVER 等加载路径、SONAME、版本及 provenance；不能仅凭 torch.version.cuda 或目录名断定真正加载。必要使用 /proc/PID/maps、ldd/readelf、框架实际可用 probe，区分系统 libcuda driver 和 Toolkit libs。记录 CPU 是否仍强依赖 CUDA preloader，勿冒充 CPU-only 跨平台运行。
- 使用现有 phase 0.6A `experiments/physical06a/genesis_adapter.py` 的真实盒体路径（新 wrapper、不改旧文件）：CPU/CUDA 各 actual scene.build、step、observe、contacts、reset；核验 Genesis 真的执行本地 Quadrants native runtime。不接受 mock 或只 import。
- 最低一个实际相机 Rasterizer probe（原自建静态标靶，RGB/depth/ID）及显式 USD adapter probe，详细回归见 S07。Nyx、高级传感器、实际动态同 Cycles 对齐不在本期做。
- 第一次成功打印版本/host 信息只是诊断；以 actual process source evidence 和 output task identity 为准。

产出：三个环境的安装/依赖/来源清单、实际 argv、受管 Runtime 配置、wheel hashes/原生 maps、actual solve logs/outputs。pristine 和 custom 不能共用可能导致旧 kernel/源码污染的缓存 identity。

---

## 7. S06 — Build / Runtime Identity 与运行时来源守卫

这是防止未来软件升级、打包或依赖解析把本地源码重新替换成官方 wheel 的关键 Gate。

建立最小 versioned backend build manifest（可用 JSON + 校验器、typed dataclass，实际 schema 名按仓库风格），不全量实现 Runtime Registry/Capability Registry。

最低字段：
- component/repository/upstream_version/upstream_commit/source_tree/selected_tree/local_patchset/local_commit；
- build id、platform/arch/python-soabi/CXX compiler+stdlib/ABI、LLVM/实际 native dependency、CUDA toolkit/driver compatibility、build flags、build lock digest、runtime lock digest；
- artifact basename、wheel tag、bytes、sha256、关键 .so/native/bc 资源清单和 hashes、构建/链接日志引用；
- runtime python/env_id、installed distribution metadata、artifact source/digest、实际 module path、native library path + digest/build-id、实际 device/backend、已测 capability scope、cache identity。
- 标注上游、pristine local、patched local 三者，不能只靠 __version__；正式 solver 未选定，不写 product READY。

Build ID 必须绑定可规范化的真实构建输入，artifact hash 独立记录；不能把临时路径、时间戳或字符串拼接当充分 provenance。可复现不一定意味着 bit-for-bit wheel 重现，区别 functional/source reproducibility 与 bit reproducibility；有差异时明确原因。

在 worker 启动、真正初始化/编译 kernel 后两次收集实际映射，使用可信期望 manifest 核验当前加载版本；最小错误码：WRONG_SOURCE/WRONG_BUILD/ABI_MISMATCH/DEPENDENCY_MISMATCH/UNAVAILABLE_DEVICE/INVALID_ARTIFACT（按实际合同命名）。失败不允许默默 fallback，返回独立状态、日志且不发布仿真输出。

至少以下真实负测（仅在本期独立可丢弃环境中操作，不能破坏冻结环境）：
1. 有意装入同版本官方 Quadrants/Genesis 轮子或用保存的官方对照环境冒充本地期望 → launcher 拒绝，即使 import/version 正常。
2. SOURCE_PRISTINE 与 SOURCE_CUSTOM 工件/manifest 对换、错误 wheel SHA、ABI/backend feature 不匹配、tampered native/资源 hash、错误解释器，拒绝。
3. 环境 path 注入/同名 source shadow、错误 PYTHONPATH 或缺依赖，识别并阻止错误加载；不能将局部 guard 声称为通用恶意沙箱。
4. 请求不存在的 device/CPU fallback、缺 native resource/错 cache build id，拒绝或明确拆分重建（不可把 fallback 成功算 GPU PASS）。
5. 正确版本 restored/re-run 通过，源和 frozen outputs 不变。

注意不要为了身份校验把整个依赖树每步都 hash；以启动/任务边界和 Artifact 验证为主，记录实际成本。future 0.6B 的真正 Provider/Registry 根据实测边界设计。

---

## 8. S07 — Official wheel vs 本地源码版 A/B 实证回归

### 8.1 冻结输入、独立执行

复查 0.6A source/evidence indexes、`experiments/physical06a/README.md`、`limits.json`、`reports/phase-0-6a/gates`、0.5 Exec 输入、world fixture 原始 SHA。完整验证用新 job roots 和新 cache，不改原始 .lab/physical06a 数据、测试代码和门槛；如旧驱动硬编码路径，只做运行器路径/环境适配并记录 diff。独立环境测同一种设备和同一 stage/source revision、相同 seed、dt、参数、线程数、精度及真实 solver settings。记录硬件当前状态并避免并发导致基准污染。

WHEEL_REF 与 SOURCE_PRISTINE 都必须实际运行关键路径，不可只比两份日志或和旧图像对照；SOURCE_CUSTOM 再运行最小回归。旧 0.6A 数据仅作为第三方历史 oracle，真实重新跑才计本期验收。若官方对照环境确实难以重现（依赖缺失），明确结果限制，不冒充完整 A/B。

### 8.2 必须实测组合（研究 P0）

1. **Quadrants CPU/CUDA 数值小核**：0.6A 固定点变换（Z 轴转 90°、平移 (0.25,-0.125,0.5) m、radius），100/10k/1M 点按原规则，seed 6081，FP32 对独立 double 数值 oracle。核验误差、shape/dtype/finite/device；原 0.6A 最大误差约 2.81e-7 只是历史实测，不替代原 limits。cold/warm（记录缓存是否磁盘复用）、JIT/调用/同步/分配/传输分别，在相同设备有足量重复；不要求源码版本必然比官方版本快，不允许通过减规模、线程、精度而伪造性能改善。
2. **A / B 标准 USD 单位映射**：沿用 A Y-up m 和 B Z-up cm 的真实显式 SI adapter、source revision/source closure、稳定路径/Id、已有 authored 质量保护、未知物理属性/审批负例、惯量按长度平方归一、正交坐标转换。比较实际 CPU/CUDA solver 建模质量/AABB/惯量；direct importer 有已知 PARTIAL，保留限制并可选择性复测，不宣称已修好或改写 USD。实际生成物为新数据，保留所有旧输入。
3. **Genesis 真实刚体**：重力、同外观 2/6 kg、12 N 0.1 s（速度约 0.6/0.2 m/s）、接触、滑动、稳定、无动作对照/reset，dt=1/240s 和原已有的 480Hz 对照，原 F01–04、06 按实际测试 definitions。输出完整 states.npy/contacts/session settings，验证源 identity、finite、shape、接触穿透、轨迹区间等；各设备差异及 wheel/source 误差预先定义：优先使用原 limits，对离散接触敏感性解释，不能强制逐位相同也不能忽略显著漂移。旧 Genesis GPU ~19.92 mm 穿透、CPU 480Hz ~13.57 mm 为受控盒体历史数据，不是工程精度阈值或准许任意偏差。
4. **Observation / Action / Feedback**：真实状态观察、受控 force/action、有效时间/step/单位/超限/过期/错 revision、停推动作和对照，reset/异常恢复。LLM 不参与。沿用 phase 0.6A 合同与独立验证；若过去 control/coast 用的是 Newton，必须实际切到 Genesis 并说明结果来源，不能将 Newton 结果冒充本地 Genesis 闭环。
5. **OpenExec / Quadrants Worker 分离**：复用检查通过的 0.5 活值求值输出和 0.6A exec.json、bridge、相关 width 变化与独立无关字段、普通计算对照。实际 source Quadrants Worker 处理真实 typed data，source/shape/dtype/hash 校验、实际计算、输出重新解包 oracle、结果消费；至少一条普通/Exec 输入实际生成碰撞模型，Genesis 重建时 AABB/惯量变化、真实 step 正常，质量/审批保持。相关与无关 invalidation 的旧 Exec 路线、Q JIT/cache、input identity 区分。不能把用已有官方 wheel 生成网格称为本地源码计算；无 C++ direct API 的 BLOCKED 不在本期“修好”。
6. **Genesis 最小传感器**：实际自建 160×90 静态标靶 Rasterizer RGB/Depth/ID、camera projection 与 depth semantics（0.6A 中央/偏轴约 2.5m），实际 raw arrays、有限/有效背景、ID/深度数值 oracle；不能以调试图代替 depth buffer。探针失败要定位 build/runtime/图形依赖差异。无需引入 Nyx 外部依赖，动态传感-Cycles 对齐留 0.6R。
7. **状态交接小闭环**：本期真实 source Genesis 产生指定 step/时间的不可变 snapshot，用现有正式 SDK 的独立进程 New layer 写标准 USD bake、验证 source/step/object pose/quaternion/单位/time sample/可重开，保留 source layer；至少一项使用原生 OpenDCC/Storm 实际打开或回放验证（按既有验证方式）；这一小闭环不是完整 0.6R 渲染器研究。不要沿用 Newton motion.usda 当作 source Genesis。若已明确由 0.6R 做完整 Genesis 关键帧回放，本期也至少验证真实本地轨迹的标准 USD bake/回读，并登记完整可见性缺项。
8. **独立进程和失败恢复**：bounded CPU/GPU 任务、GUI 响应/已有 IPC 原超时、停止、worker lost/restart、锁冲突、不完整 artifact 拒绝、无缝用户工作区保护。只终止本期进程组；不故意 OOM 或重置 GPU。完整租约接管仍属后期，不能扩大已支持范围。

布料/软体/关节/IMU/ray/Nyx、异常导入等 0.6A 尚未通过能力保留为 P1/P2 限制；不为本期重复造复杂新场景，也不把未验能力记 PASS。

### 8.3 历史回归与测试规范

- 实际运行上游所选小型无需外部资产测试（Quadrants kernels / Genesis rigid/camera 等，按锁定源码），保存 command、实际测试数量、skip/xfail/fail 区别。任何自动下载 hook 先审查是否会请求外部资产。保留失败首次和修复。
- 跑当前主项目 pytest（0.6A 的 202 passed 是旧记录），新增真实来源/lock/subtree/manifest/negative tests。0.5 compute recheck、0.4 geometry/material 独立候选、0.3 GUI/IPC、0.2 原生 release/ABI 与必要阶段回归；实际执行方式在新目录，不改历史测试或超时。若中断，列准确退出码/已通过/补跑/缺项，不能汇总成全部通过。
- compare matrix：旧 wheel 实际基线 vs 本地 pristine vs 本地 patched，按每项源/版本/build id、设备、输入 identity、误差范围、耗时/RAM/VRAM、状态和限制。资源成本/冷启动/JIT 差异如实对照，不能把几组短测试推广为整体性能排名。
- 每个真实研究探针保留原始证据；独立运行不计为 pytest 测试数量。输出的统计有完整分母。

---

## 9. S08 — 最小定制化功能与上游更新/回退演练

### 9.1 自主修改能力，而不是为 fork 而 fork

先审查 Phase 0.6A 发现的实际接口缺口：
- 直接 USD 非米制惯量等未证，不直接修改 solver；显式 adapter 可解决。
- OpenExec 到 Quadrants 原生回调接口受当前接口限制，现阶段已经有真实文件 Worker 路线；恢复 C-API/AOT 需要专项评估，不是本 Gate。
- Pipeline 需要准确的 source/build identity、runtime native origin、受控状态导出和独立诊断。优先选择这些低风险需求作为本期最小定制，保留已有功能。

明确分别选定一个 Genesis 与一个 Quadrants 的验证性补丁（可选择下列方案或经源码审计后的等效更小方案）。补丁不得改变物理或数值结果。动手前说明为什么现有 public API、external adapter 或 build metadata 不能充分证明/满足需求，以及未来是否保留补丁。若现有接口足够，允许仅在实验分支做可逆诊断型补丁用于验证构建链；不为测试而污染正式框架。所有 patch scope 狭窄，不能为了证明 fork 而重写代码。

**Quadrants 建议最小实验：** 原生层提供受控的本地 build provenance/diagnostic（例如 expose 只读 build marker/source identity 的 native diagnostic，经目前实际绑定路径调用），或同等真正涉及 native 编译的可复验低风险修改。不要只编辑 Python __version__/源码注释/JSON，并声称原生定制。验证实际 modified native function 在新 .so 中真实执行、值与 source/build manifest 对应；官方及 pristine 对照没有该标记或行为，错误版本守卫拒绝它们。标记本身不能取代 artifact hash 的独立证明。若现有 native 诊断机制能自然复用，只作最小增量，不修改 JIT/内存管理/数学内核。

**Genesis 建议最小实验：** 通过实际公开 scene state 接口与可选的小型诊断/只读 API，记录当前 simulation step、原始 pose/velocity 数组描述、实际 Quadrants native runtime identity（或等效 backend diagnostics）。若自有 adapter 已可完成状态导出，不在 Genesis 添加重复 exporter，只做最小可逆源码探针验证修改被重新打包/加载；Hitchcock 的 project ID、USD revision、prim path、file I/O、审批、manifest 校验由独立 adapter/Worker 管理，而不是把 USD/GUI/Agent 耦合进 Genesis。禁止访问用户资产或新增网络遥测。新行为受明确调用/flag，不改变默认运行结果。验证改动由本地 wheel 实际执行，错误版本或缺诊断能明确识别。

两项必须分别证明：pristine import/actual native behavior → 新源码 diff/独立 patch commit → clean rebuild → 新 artifact hash/installed source identity → 实际行为差异 → 原关键 kernel/rigid/sensor/bridge smoke 数值未退化。仅 patch 文本、mock unit test、Python 文件覆盖和 native 旧缓存不算证明。若不需要永久补丁，演练后可选保留诊断分支/可应用 patch 文档，正式建议仍保持原版，加以说明与审批。不要因为试验成功就立即把探针合并到未来正式 solver。

补丁策略：
- 每项目原始 subtree 导入 commit 之后独立 patch commit（小型功能/packaging/bugfix 分开）；自有 Adapter 在 subtree 外。
- 所有 patch IDs、动机、影响文件、API/ABI、upstream base、测试、性能影响、是否适合上游贡献、未来移除条件写 PATCH_CATALOG.md；禁止推向上游，未来贡献另经用户同意。
- 不能用源码版本字符串假装本地构建 identity；不得仅为兼容 resolver 放宽/移除真实依赖约束。必要的版本派生修复单独 packaging patch，原版候选与 packaging-only 变体仍能准确审计。

### 9.2 上游更新能力实测

必须真正演练，不仅写 README。使用独立临时分支/worktree，保留目前锁定的正式 candidate，不替换当前 upstream SHA：
1. 从干净 clone/新 worktree 实际验证 subtree baseline + lock，原始 source tree 可恢复、patch diff 可重现，无依赖个人缓存绝对目录才算维护；需要批准网络依赖时记录明确命令和限制。
2. 使用经审查真实的次要上游提交（如有适合且不增加大量依赖/资产）在演练分支执行真实 subtree merge/sync 并记录上游 tree/祖先关系、冲突和处理。不得默认将其变为新正式版本。无合适真实上游 commit/网络受限时：至少用本地 upstream mock tree（真实 Git 操作、明确 SYNTHETIC，不冒充真实更新）演示一次非冲突变更与一次触碰本地补丁的冲突，验证检测、停止、人审 resolution、补丁保留。真实上游升级未测标 PARTIAL/NOT_RUN。
3. 重新构建受影响部分、跑关键 kernel/physics smoke、identity 验证；按资源条件，至少实际从 pristine/patch 重新构建并恢复一个已通过的 artifact。真实 next upstream build 未运行单列，不能称升级无风险。
4. 使用上一已验证 source/lock/build manifest 在独立任务环境回退，重装指定 artifact 并跑实际 probe；拒绝修改原 worktree 或覆盖历史 tag。清理仅本期临时工作树时先检查状态，无用户内容才做，保留所有失败/回退记录。若资源不够，保留候选分支和复现命令。
5. 保持对 OpenDCC/Strands/OpenHands 原 subtree verify 的兼容（实际检查）；不改它们原来的 SHA 和上游合并历史。

输出：独立真实 commit/diff、patch catalog、更新演练 log/ref、冲突和回退证据、source/lock/build 验证、从 fresh tree 重放说明。只有具备完整证据才声称有可维护的源码集成；不把模拟可合并等同于未来任意真实更新可无冲突。

---

## 10. S09 — 完整性、技术决策及后续交接

### 10.1 实际结论与保护

重新计算历史 0.4/0.5/0.6A 所有 checksum/local-files 白名单和正式 Native SDK/release 摘要，检查原 worktree 的用户已有 tracked/untracked 内容、index、HEAD/tag/refs 的变化须与批准操作一致；未改写旧证据、正式运行时或上游历史。记录本期 commit 身份、工作树位置、未合并/待审批状态和新旧路径，不把候选分支存在等同于主分支纳入。报告已提交/未提交文件、Git 操作实际结果，禁止自动推送。资源清理与保留的产物明确，失败首日志和重试不可覆盖。

### 10.2 ADR 决策

分别输出：
- 源码纳入状态、Genesis/Quadrants 原版构建/定制构建、真实执行、设备支持、构建/打包难度、错误版本守卫、上游合并/回退、许可及跨平台风险；
- candidate source distribution、build manifest、最小 SDK/Runtime 连接，是否采用本地候选取代 wheel reference（仅候选实验路线），正式产品选型待 0.6R/用户确认；
- 原版上游 API 优先，包装层与定制源码边界，补丁应保留/移除/延期，必要进一步定制的明确问题与证据（非泛化“优化所有计算”）；
- 实际定制需求来自既有用例和物理 authoring；OpenExec direct callback、跨进程共享设备 buffer、复杂 solver、完整 Sensor/Control、Mac/Windows 和商业分发的缺口如实登记；
- 本地源码化带来的真实代价（下载/编译/构建资源、产物体积、冷启动、对多平台发布维护成本），保留一份官方 wheel 对照路径便于升级/诊断。不能将本地源码控制宣称无需任何外部开源依赖；
- 0.6R handoff：锁定 source build id、实际 Genesis 轨迹与标准 USD snapshot/bake 的引用、Quadrants 实际 mesh 和 Exec provenance、实际 loader/设备/资源。0.6R 根据项目在途状态使用本地已通过候选重新验证必要交接；原有 wheel 渲染结果仍是历史对照，不能篡改。
- 0.6B handoff：将实证后的 package/backend/build/runtime identity、source closure、artifact/cache ownership、device/failure contract 作为 Provider/Capability Registry 研究输入，默认普通算法优先，不提前实现完整产品 SDK、不一定强制 dual backend。
- 在文档中追加 0.6A.1 的范围、状态、前后阶段依赖和不可用范围；保留已有 Roadmap 版本、历史计划、其他用户修改。0.6A.1 完成后仍要用户批准是否正式采用本地 source branch 和后续 renderer/solver 选型，不自动启动 0.6B。

---

## 11. 九项 Gate 与验收

研究状态与能力状态分列：PASS / PARTIAL / FAIL / BLOCKED / NOT_RUN；技术选型推荐 Adopt / Limited / Defer / No-go。研究证据充分不代表产品能力全部成功。以下是本阶段必验任务，不是预先承诺的结果。

| Gate | 必验交付 | 通过条件 |
|---|---|---|
| S01 | 基线、授权、资源、Git 隔离 | 历史路径/摘要/SDK/用户状态保护，实际授权或明确待审批 |
| S02 | 两个真正的上游锁、源码/依赖/许可/文件范围 | 可构建 source closure、可追踪来源、无未审计素材或依赖替换；未知分发状态明确 |
| S03 | 两个 Git Subtree、版本治理、原始 source tree | 锁定来源/筛选策略/subtree/history/管理工具真实可查；未获授权不能记已纳入正式分支 |
| S04 | Quadrants 真实本地 native build、CPU/CUDA 和 wheel | 从本地源构建核心、实际 native kernel/device、artifact/source 一致；单独 CPU 或 import 不算全部 |
| S05 | Genesis 本地构建与绑定本地 Quadrants | 实际两包来自本地 artifacts、真实 CPU/CUDA solve、无官方 wheel 隐性 fallback |
| S06 | Build/Runtime Identity 守卫 | 同版本错误来源/错误 build/ABI/device 等真实拒绝，正确恢复 |
| S07 | wheel/pristine/custom A/B 与物理、Exec、传感、USD、历史回归 | 实际相同输入/设备、原门槛及独立 oracle、新证据与旧证据区分，优先 P0 全通过 |
| S08 | 两项真实源码修改/重建/执行与更新回退 | 最小安全 patch、验证 native 与 Python 定制、正常功能不退化、真实或明确模拟的上游更新/冲突、回退可重放 |
| S09 | 历史保护、实证矩阵及 ADR/维护手册/后续 handoff | 清楚分列候选/正式、源码/运行时/产品选型、Git 实际状态，交付可复查 |

**本地 source integration P0 阻塞定义**：主要源码无法取得或完整构建、不可接受许可/依赖、无法维持真实 CUDA 12.8、CPU/CUDA native/physics 关键工作失败、实际运行回落至官方 wheel、同版本错来源未拒绝、源/历史污染、关键数值/仿真回归失败。此时可以完成研究报告并给 Limited/Defer，但不能写“本地后端已全部集成”，不能批准正式产品替代。若上游真实更新不可实测但合并/冲突/回退有明确局部证据，单列 S08 PARTIAL 和后续责任，不延伸为全部更新能力验证。

S01 Git 冻结待授权和源码候选尚未合并都需明确记录。若有失败，保留原首次命令/返回码/日志、最小修复方案、修复后新 run；不通过放宽依赖、精度、门槛、增加超时、用另一后端或静态 demo 掩盖。每项 Gate 输出研究状态、能力分项状态、真实命令/退出码、证据、原始与新数据、适用范围、未测项、影响、审批要求和下一步。严格区分历史与本期测试数量，不混淆 PASS 的分母。

---

## 12. 建议交付及文件结构

按项目实际结构最小新增。不要把大型 build、LLVM、缓存、完整 wheels、venv 或原始数据全部提交 Git；确实需要本机留存的文件以 local-files.json 索引。记录可移植复现方式，用户能通过锁定源重建，原始成果不能依赖唯一私有绝对路径。第三方源码本身由独立 subtree/source commit 管理，不重复收录其整个文件树到报告 checksum；使用 Git tree hash/commit 保护，报告明确区别。

```text
third_party/
  genesis-world/
  quadrants/
  upstreams.json
  README.md
scripts/
  subtrees.py                      # 仅兼容性增量，或专用管理脚本
experiments/physical06a1/
  README.md                        # clean bootstrap/source sync/build/run/replay
  locks/                           # source, build, runtime, ABI, dependency closure
  ...                              # audited build/run/identity/test wrappers
  limits.json                      # 预先设定测试/资源限制
  fixtures/                        # 自建/受控引用现有 fixture
tests/
  test_physical06a1.py             # source metadata/identity/negative tests 等
.lab/physical06a1/
  <unique-build-id>/               # 独立源副本/build/cache/wheel 环境
  <unique-run-id>/                 # 原始临时运行、数组、实际日志
reports/
  PHASE_0_6A_1_REPORT.md
  phase-0-6a-1/
    entry, refs, dirty, freeze
    sources, inputs.sha256, gates, platform
    resource-plan.json
    source-inventory.json
    build-manifests/
    runtime-manifests/
    build-logs/
    comparison/
    negative-tests/
    update-rehearsal/
    regression/
    local-files.json
    delivery
    checksums.sha256
docs/
  architecture/
    PHYSICAL_AI_SOURCE_INTEGRATION.md
    PHYSICAL_BACKEND_BUILD_AND_RUNTIME_IDENTITY.md
  decisions/
    phase06a1-physical-source-integration.md
  learning_notes/
    phase-0-6a-1-source-integration.md
  (适当位置) PATCH_CATALOG.md
```

本期报告必须包含：
1. S01–S09 的实际分母、状态、P0 blockers、补验责任及保留范围。
2. 两项目真实上游 URL、tag/SHA、source tree/split、本地 tree/patch、Git import commits 与本期候选分支/合并决策（未合并明确）。真实 local clean restore/verify 步骤。
3. 实际构建 manifest、源文件、编译/链接和 artifact hashes，Python/native ABI、工具链、依赖许可及实际库加载。Runtime 自身生命周期和实际版本/设备。
4. wheel reference vs source pristine vs source patched：所有必要真实数值/物理/传感/桥接/回归日志、误差、资源、冷/热成本、失败及实际限制。
5. 两项目最小可逆定制和行为证明、上游更新/冲突/回退演练，PATCH_CATALOG；原版候选不因诊断 patch 默认被替换。
6. 进出 SHA-256/bytes/source tree 复查，历史 SDK/release 与工作树状态，审批/版本冻结及候选集成的实际状态；本期 delivery 白名单和 checksum（不递归自身 hash），local artifact index。保留所有原始失败。
7. 清晰 0.6R 和 0.6B 的交接、正式 solver 仍待选择、需要用户决策的事项、后续 Roadmap 补充。不要把未运行的跨平台、工程仿真精度、复杂传感器和商业发布条件描述为通过。

请先执行 S01，提交实际基线检查、Git 处理方案及资源预算，确认必要授权后依次执行其余 Gate；独立不受阻项可以继续研究。完成本阶段后停止，交付审阅，不自动继续 0.6R/0.6B，不提前更换正式依赖或改产品名。

**最终成功的判据不是源码是否进入 third_party，而是 Hitchcock 能否在可审核、可重复、可回退、可继续跟踪上游的前提下，从自己管理的 Genesis World 和 Quadrants 源码构建真正运行的 Physical AI 后端。**
