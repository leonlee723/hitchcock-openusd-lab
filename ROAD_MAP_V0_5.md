# Hitchcock AI-Native World Authoring Platform — ROAD MAP

版本：v0.5 | 日期：2026-12-25 | 状态：World Authoring 产品定位与 Beta 范围修订提案，待用户批准  
适用项目：`hitchcock-openusd-lab`（首验 Linux x86_64；开发机 RTX 3080 Laptop 16GB）

> 本版继承 v0.4 以及 Phase 0.5 审核证据。核心技术路线、Phase 0.0–0.5 历史和 A01–A13 评测主线不变。调整平台定位、AI Physical Authoring、Beta 的最小产品门槛、案例顺序。Genesis World + Quadrants 优先候选；Newton + Warp 对照；Cycles Hydra 优先正式 DCC 渲染候选。未经实际评测及用户批准不得正式替换依赖。依据用户提供的 World Model / Atlas 与 Physical AI 战略讨论，不以特定生成模型的当前商业能力、开放接口或上线时间作为项目依赖。本版是规划，不是新阶段验收或启动授权。

## 1. 产品愿景与边界

**长期平台定位：AI-Native World Authoring Platform（AI 原生世界创作平台）。** Agent 驱动、可编辑、可计算、可验证、具有持久状态的三维世界创作基础设施。让世界拥有独立于语言模型、生成模型和任意单一仿真 backend 的可读可编辑描述，具备按用途选择的显式物理与交互能力。关闭生成与语言模型后，已提交的资产仍能在已安装的运行环境内被编辑、渲染、求解与回放；并非要求所有第三方专有程序也能无依赖运行。

**首发独立产品：DCC Studio（工作名 Hitchcock AI-Native DCC）。** 面向三维创作与可仿真资产的实际用户，而非第一天就作为覆盖工业、科研与影视全部场景的开放平台出售。AI Physical Authoring 是首发差异化：对已具结构的对象自动建议、检查、修正物理参数和碰撞关系，交付明确证据与版本，而不只生成视觉上真实的图像。平台范围扩大不等于首发功能扩大；产品名称可另行决定，暂不重命名现有仓库、Python 包或 API。

| 应用方向（工作名） | 关系与状态 |
|---|---|
| DCC Studio | 第一个 Application Profile 和产品；首发 Beta 仅实现此应用 |
| Film Studio | 平行的未来专业应用/第一方扩展，没有固定为 Beta 后第一项任务；平台核心无 Film、Sequence、Shot、剧本、角色 Agent 必填项 |
| Robotics Lab | 未来候选：机器人、传感器、控制与训练，依赖实际需求和专项验证；不先建设 |
| Physics Lab | 未来候选：参数实验、材料模型和数值/科研验证，不宣称工业认证 |
| Agent World | 未来候选：持久、多智能体的可交互环境；独立于 Film 和 DCC UI |
| Generative Renderer（原 HGR） | 可独立研发或作为共享 Provider/服务，复用场景、相机、时间与真实 AOV 合同；不阻塞 DCC、不强制特定生成模型 |

- **原生 Physical AI 是世界核心合同**：World、Physics、Perception、Action、Intelligence、Feedback。合同原生；实现按阶段成熟。普通艺术资产无需强制物理化；声明 SimReady 类用途或执行任务时才验证对应 Profile。第一版不承诺 Isaac Sim/Lab 的完整能力或工程级物理精度。
- **L1 视觉、L2 空间、L3 结构、L4 物理、L5 交互**是本项目决策用的能力分类，非行业正式标准，不是必须顺次通过的五个认证等级。平台先提升 L3–L4 与最小 L5，现有 DCC 渲染支持 L1–L2；未来导入图像/扫描/Splats/生成式场景时，可在得到有效结构和可编辑代理后物理化。未结构化场景不能假定完整对象和可测量物理参数。Atlas 等模型可为输入，但不作为唯一世界表示、必需依赖或验收前提。
- 平台优先通过专业 SDK 与程序化创作，手动交互用于检查、控制与覆盖；不复制成熟 DCC 的全量 UI。Phase 1 前仍仅使用 VS Code + Codex 及可确定性重放的 Worker/测试驱动；真实 Strands Harness 与 OpenHands Coding Agent 在 Phase 2 才产品化。
- 优先程序化生成几何、材质和仿真数据；必须引入外部生成模型、模型输出、贴图、扫描、骨骼或类似现成资产时说明用途、授权、数据传输、替代方案并取得用户批准。用户明确提供/授权导入的资产按实际支持格式处理。无需联网或模型才能读取已发布的世界；生成数据的许可及来源不能被导入步骤抹除。
- 一次只选择一个正式 DCC 物理渲染后端；HdStorm 保留交互视口。允许独立评估感知渲染，不维护两套完整正式 DCC renderer；不依赖 Blender/bpy 作为正式 OpenUSD 后端，不做 Blender/USD 双向同步。

## 2. 当前证据与冻结基线

| 阶段 | 当前状态与主要成果 |
|---|---|
| Phase 0.0 | 已完成：仓库、来源、历史 Blender SDK 证据审计 |
| Phase 0.1 | 已完成：OpenDCC 源码集成、统一 OpenUSD 基线和纵向试验 |
| Phase 0.2 | 已完成：Qt6/PySide6、OpenUSD 26.11.1、ABI/Runtime、构建和包分发验证 |
| Phase 0.3 | 已完成：受控 Unified USD Core、工作层、CAS、冲突、发布、回退、GUI/Worker 刷新。Git commit fe905c865604aa75e00caf66b7fc770806de498e，tag phase-0.3 |
| Phase 0.4 | 已完成并冻结：14/14 Gate，报告 167/167 回归测试，97 历史能力 ID、61 Gap，110 交付摘要。Commit 6eb427b2fbcf0ccdcffcd41194fea6b8be64419f，annotated tag phase-0.4 |
| Phase 0.5 | 建议验收：交付报告 16/16 研究 Gate，178 回归及 7 项上游专项测试通过；109 交付摘要与 595 本地证据 SHA-256 独立复核通过。OpenExec Limited，隔离候选，标准 USD Bake；自定义 Mesh 和原产品直接 Hydra 路径 BLOCKED；尚未提交/tag phase-0.5 |

重要边界：

- 现有 Stage/Layer/Revision 管理仅为受控 Tile/Marker fixture 纵向实验，并非已支持任意第三方场景的通用 Authoring。
- Eigen 3.4.0、libigl 2.5.0、OpenSubdiv 3.6.1、Embree 3.13.5 已有实际数值/几何/空间查询验证。正式 SDK 的通用接口和全面质量验证仍未完成。Catmull-Clark 与历史保留点序、点位置的 refine 不等价。
- MaterialX 1.39.5 独立文档能力已验证；MaterialX-enabled USD 与 Storm 只在隔离候选构建通过。正式 SDK EXEC/MX 均 OFF，两个候选分别 ON/OFF 与 OFF/ON；EXEC/MX 联编 NOT_RUN，不能推断组合兼容。
- Phase 0.5：候选 research-exec-v26.11.1-9923c78fa0f0d7af，实际自定义计算注册、同一 Stage/System/request 局部失效、时变、Far 细分、标准 USD bake 双端回读和实际 Storm 图像成立；不变、仅平移等场景缓存收益明显，频繁全部重算/冷启动普通路径较优。仅验证小型固定拓扑矩形，重开不是实时直接刷新。C++ 头显式初始化和 Vdf 模板 visibility 两处候选修复；上游测试非完整套件且有保留诊断。无受支持的目标 ExecUsd Python 请求 API；自定义 Mesh SceneIndex 缺口和产品正式启用后置。
- C49 大几何 bake 是独立未发布产物，不代表通用资产提交权限已经实现；C52 Phase 0.5 空闲三轮、单/双 CPU 后台各一轮通过，原超时根因仍未确认，不是 GPU 物理/渲染压力证明。
- 本次审核基于四份附件、实际仓库 Tag/HEAD、日志及摘要。未重新执行全套原生编译/178 回归及 GUI；下阶段不得将研究通过等同于产品部署通过。
- 当前 SDK ID：usd-v26.11.1-ec284aa60e6c60ce；现有 OpenDCC pin、Qt/PySide6 6.8.3、CPython 3.12.16、Clang 14、C++17、TBB/其他依赖以实际锁和报告为准。保留旧 native SDK、发行安装件与项目副本；不因候选实验更改正式 ABI。
- 既有 Strands/OpenHands/书桌研究原型可以复用，不等于当前产品具备稳定通用 Agent 或安全沙箱。历史 director/prop、shot 字段只作兼容/研究证据。
- 工程源码 Git 自始存在；0.9b 要实现的是用户创作项目的本地 Git 能力，二者不得混淆。

## 3. 目标架构

核心依赖与数据流（箭头表达依赖或数据交换，不要求同进程链接）。模块名称为逻辑职责，避免为了更名重构已验证代码。

```mermaid
flowchart TD
  DCC[DCC Studio / OpenDCC Qt6] --> P[Application Platform / Profiles]
  F[Future Film / Robotics / Physics / Agent World] --> P
  P --> E[First-party Extension Host]
  P --> H[Authoring Harness / OpenHands]
  E --> C[World Core Services]
  H --> C
  C --> USD[Unified USD Core / World / Project / Revision]
  C --> SDK[World SDK / Capability Registry]
  SDK --> GEO[Geometry / Material / Spatial / Animation]
  SDK --> PA[AI Physical Authoring]
  PA --> VALID[World Validation / Evidence / Repair]
  PA --> USD
  SDK --> EX[OpenExec Candidate: pure values]
  SDK --> NUM[Quadrants or Warp Compute Runtime]
  SDK --> SIM[Simulation Runtime: selected provider]
  SDK --> SENS[Sensor SDK]
  SDK --> CTRL[Control Runtime]
  INPUT[Optional World Input Providers: generated / scanned / authored] --> PA
  USD --> SIM
  SIM --> STATE[Runtime Scene State / Clock]
  STATE --> SENS
  SENS --> CTRL
  CTRL --> SIM
  STATE --> BAKE[Validated Snapshot / Bake / Artifact]
  BAKE --> USD
  BAKE --> REN[Cycles Hydra candidate]
  USD --> VIEW[HdStorm]
```

| 层 | 责任 |
|---|---|
| Application Platform / Extension Host | 与 DCC UI 无反向依赖的 Profile、Project Type、Service/Runtime、注册与第一方扩展生命周期。OpenDCC 是首个 UI adapter；不要求现在实现 headless UI framework 或多个新应用 |
| Unified USD Core / World | Stage/Layer/Composition/Resolver/EditTarget、可追踪对象身份、不可变 Revision、事务发布/回退、标准物理与语义，数据不依赖生成模型 |
| World SDK / Capability Registry | 继承原 DCC SDK（Geometry、Material、Spatial、Camera、Animation），拓展 Physics、Sensor、Control、Validation；稳定 ID、单位、数值合同、错误及测试；现有模块可沿用 DCC SDK 名称 |
| World Input Provider（预留） | 程序化/已有 USD/用户授权 Mesh 或将来生成、扫描、Splat 转换等来源；明确输入 representation、能力缺口、授权、尺度/坐标、对象映射、转换损失与来源。先做已有结构化 USD，不建 Atlas SDK |
| AI Physical Authoring | 横跨几何、语义、物理参数、proxy、constraint、验证与受控发布的核心工作流。输入有效对象/目标 Profile，输出版本化候选 patch、Evidence、假设、未解问题和验证结果；可先由确定性工具/人运行，Phase 2 接 AI |
| Compute | 普通 C++/Python 默认；OpenExec Limited 候选负责纯值求值/依赖失效；Quadrants/Warp 专业并行内核按证据采用，算法不要求全部迁移 |
| Physical AI Data Model | 标准 Schema、最少自定义、用途 Profile 和来源/不确定性，不由某个 solver 或领域应用定义通用数据 |
| Simulation Runtime | 选定 provider；只读输入 Revision、model、积分、碰撞、关节、状态、时钟、暂停、重置、取消；不管理 Agent 推理 |
| Runtime Scene State | 版本化位姿、速度、状态序号、sim time、source revision；关节/形变/传感按能力扩展；单位/frame/身份一致，不重造 ovstage |
| Sensor & Control SDK | 感知、观测、动作、控制与时间合同；Beta 最小可用 state observation/contact 及受限 action；高级设备和闭环逐项验证 |
| World Validation / Evidence | 结构、数值物理、感知/控制按 Profile 验证，记录参数来源、置信与未验证项；修正不得未经批准覆盖测量或用户值 |
| Render | RenderJob/Camera/RenderSettings/RenderProduct/RenderVar、AOV 与 snapshot；交互显示、DCC 渲染、感知渲染分责 |
| Project / Asset / Git | 普通项目、资产版本、配方、相对依赖、历史恢复与批准；不依赖 Film 或特定模型 |
| Harness / Coding Adapter | Phase 2 接真实 Agent，管理 Tools/Skills、任务、受控代码执行；Agent 是客户端，不拥有世界状态；即使关闭所有模型，已保存世界仍可沿验证过的本地 SDK 路径操作 |

**两类权威状态必须区分**：持久化世界描述、物理初态及版本以受控 USD 项目为权威；仿真中高频动态状态以该 Simulation Runtime 的当前 State 为权威。通过显式 Snapshot/Bake、验证与短锁 CAS 晋升为新世界 Revision。OpenExec 只返回纯值，不管理 simulation.step、不写 Stage，不隐式读取实时观测。Hydra 管成像，不充当物理引擎。AI 可生成 patch，不可成为唯一状态或拥有不受控写权限。普通场景仍可不开启仿真。

### 3.1 Runtime / IPC

| Runtime | 组成与职责 |
|---|---|
| Studio | DCC Studio 首个 profile，OpenDCC C++、Qt6、PySide6；主线程负责视口、事件、交互与 Undo/Redo，不把 DCC 的 UI 类型扩散至 Core |
| World / DCC Worker | 独立 Python/OpenUSD、原生计算与物理创作；优先复用锁定的同一 SDK 构建 |
| Compute (candidate) | 独立 Exec C++ worker 或 Quadrants/Warp Python worker；锁定设备、内核身份、输入/输出与资源限制 |
| Simulation | 独立 Python/uv，选定 Genesis World + Quadrants 或 Newton + Warp；真实 CPU/GPU、solver、传感及缓存身份 |
| Control | 受限 action、固定周期 PID/状态机（后者按实际阶段选用），可独立执行；默认不引入外部 RL/VLA、ROS2 |
| Render | 独立 C++/Python runtime，单一选定物理渲染器；隔离 ABI、版本和 GPU 资源 |
| Harness | Strands、World/DCC Assistant、Agents as Tools、编排、Skills/Tools 和审计；Phase 2 以后 |
| Coding | OpenHands 受控执行环境，项目脚本、调用 SDK、测试、工作副本与错误修复 |

Python 使用 uv 锁定，C++ 使用有版本的 CMake/Ninja/native manifest；不使用 uv 解决 C++ ABI。跨进程仅传版本化请求/事件与安全 artifact 引用（相对路径、大小、哈希、schema、来源），不传大网格/体缓存于小 JSON-RPC。计算过程禁止长持有项目写锁；通过短时 CAS 和验证发布。异常、超时、取消、资源预算、错误恢复必须明确区分；进程隔离本身不等于安全沙箱。正式产品需真实执行权限隔离及 CPU/GPU/显存预算，防止 Simulation/Render/Viewport/Agent 资源竞争。

Native Build ID（ABI/二进制）、Project Schema Version（数据兼容）、Compute Backend Version（可复现算法）分别治理；不因为更换运行时就默认项目不兼容，也不无条件允许跨版本混用。显式迁移、双版本回读、拒绝不兼容及回退。

### 3.2 Project Type 与第一方 Extension

- Standalone USD：直接打开合法 .usd/.usda/.usdc（按实际支持），查看、基本编辑和明确保存/另存。保留原 Prim、轴/单位、时间采样、相对路径及非目标 Layer；默认不转换、不创建 Git、不写入外部依赖。不确定能安全编辑时使用只读/另存/托管导入。
- Managed General USD Project：用户明确创建/接入，多 Stage/自由目录、入口 stage、工作层、计算结果、稳定版本、本地 Git、代码配方、可选 AGENTS.md。默认不需要 Film 元数据、不硬编码 /World/defaultPrim/固定轴单位帧率；自产实验可规定统一坐标约定，不把实验约定强加给外部场景。
- 专业项目类型（Film、Robotics、Physics 等）：仅保留通用 provider 注册点，未开发的扩展不预先注册自定义目录、schema 或任务状态；缺失扩展时不假装业务可用。只读标准 USD 仍可单独打开。
- 托管项目目录示意（除明确选定的入口和必要托管元数据外均非强制）：

```text
my-project/
  scene.usda
  .hitchcock/project.toml
  .git/                       # 用户明确启用后
  assets/
  materials/
  layers/
  scripts/
  simulations/                # 配置、manifest、缓存引用；大缓存另管理
  renders/
  AGENTS.md
```

`ProjectTypeProvider` 提供识别、加载、创建、验证、迁移、入口解析、专属上下文；扩展元数据按命名空间隔离，保留未知字段。Git 跟踪代码、项目配置、约定的 USD 与用户检查点，不将 Git commit 当作 USD 编辑事务；不自动 commit 其他改动，不将密钥/虚拟环境/大型 cache/渲染输出默默纳入仓库，不自动推远程。恢复经统一 authoring 服务验证并刷新 GUI，避免覆盖 dirty 场景。

扩展 host 负责 manifest、依赖、兼容、注册、启用/禁用和生命周期；Harness 仅管理 Agent/Skill/Tool 子集。UI 扩展走公开内部 Qt Host Adapter，在 GUI 主线程注册菜单、action、toolbar、dock、workspace；耗时工作由 IPC 执行。Capability Registry 与 Tool Registry 不混同，每个底层函数不自动向 Agent 暴露。Runtime/ServiceRegistry、Project Type、UI、Agent、Skill、Tool/Capability、Compute/Render Provider 为参考注册点。World Input、Physical Authoring Workflow、Simulation/Sensor/Controller/Validation Provider 可沿用同一机制，只有真实需求才实装。核心模块无 Film import，无普遍必填 shot 字段。保留历史研究测试而非无差别改名。

第一方扩展允许同一包贡献多类行为。示例：general_usd、modeling、materials、lighting、rendering、simulation；未来 film/robotics/physics/agent-world/generative-renderer 等均为不承诺开发顺序的应用或扩展候选。采用单仓模块化与按产品选择装配，暂不强制拆仓。Beta 仅允许随产品分发的受信 allowlist，拒绝不兼容/未知扩展、重复 ID、依赖错误，允许要求重启生效。**不提供第三方插件市场、动态安装、热卸载或承诺稳定外部 SDK。** 先做真实 Diagnostics Extension 验证 UI、project provider、Tool、Skill 和 worker，而非只建空插件框架。

## 4. 原生 Physical AI 与 AI Physical Authoring 专项设计

### 4.1 数据模型：标准优先，Runtime 不侵入 USD Core

| 层级 | 内容 |
|---|---|
| L1 OpenUSD | UsdGeom、UsdShade、UsdPhysics（Scene/RigidBody/Collision/Mass/Material/Joint/Drive 等实际可用 Schema）、UsdSemantics.LabelsAPI、UsdSkel、UsdLux；核实锁定 SDK 实际可用 API |
| L2 Hitchcock Physical AI | 只补缺口：Sensor、Actuator、Controller、AgentBinding、SoftBody、Simulation 等最小 Schema/关系或显式版本化配置；先验证字段语义，再决定 codeless/compiled schema，不在本专项过早注册全量私有 Schema |
| L3 Runtime Adapter | Genesis World、Newton、可选 PhysX/其他后端。标准字段映射、后端特有参数、明确不支持/损失，不将某个后端私有属性升级为核心必填 |

- 物理材料与视觉 PBR 分离（密度、质量、摩擦、弹性/阻尼、惯量 vs 颜色、roughness、metallic 等）。禁止从外观自动声称真实物理参数。标记估计/实测/用户指定/缺失和来源。语义 taxonomy 可含 category、material、function、affordance、state，标签不等于物理验证。
- SimReady 借鉴 Profile / Feature / Requirement、静态 conformance 和运行验证；普通 USD 可正常打开、建模、保存，不强制 SimReady。Hitchcock 自有最小 Prop/RigidBody、ArticulatedAsset、SoftAsset、SensorRig Profile 按实际需求逐个实现；未完整执行外部规范不得自称官方认证或完全兼容。
- 规范输入单位（内部 SI）；保留 Stage metersPerUnit、upAxis、timeCodesPerSecond、坐标系和转换；验证非 defaultPrim、不同轴/单位、层叠、相对依赖、实例/引用、碰撞 vs 视觉网格、姿态/惯量与 joint axis。
- UsdValidation 作可选验证框架基础；先审查现有版本真实 API。资产验证与仿真验证是不同等级。保留对象与 source prim/entity 的映射及生命周期；不因 Prim 改名、重新导入、重排或修改拓扑静默错误绑定，身份解决机制随真实叠层/引用/实例/rename 用例验证，不急建全球对象 UUID 服务或独立数据库。
- 物理属性的最小证据合同：对象标识及 source revision、字段和单位、值或有依据的范围、来源类型（authored/measured/derived/estimated/unknown）、方法/模型版本、来源 artifact、适用条件、审批状态、验证运行与结果。估计可用作仿真假设；不等同实测。置信度只有经校准或可解释的方法才给数值；否则使用明确的定性不确定性/未知，禁止随意生成精确数值。用户明确的约束和测量不可被不经授权的算法覆盖。通过某个仿真只证明该模型/参数/场景的行为满足对应测试，不证明外部真实物体参数正确。
- 用可命名空间隔离的 USD authored fields + 最小 provenance/manifest/报告引用实现，视真实数据合同再扩展。高频数据与大型附件另存，不建立与 USD 并列的持久世界数据库。

### 4.1A AI Physical Authoring 工作流（正式一级能力）

目标不是黑盒地把所有场景宣布为“物理真实”，而是在明确用途下把缺失物理属性的三维对象，变成可核验、可仿真、可审查的资产。Input Provider 可来自程序化 SDK、现有结构化 USD、授权 Mesh，未来扩展到视觉重建或生成式场景；Beta 不接入 Atlas SDK、不实现任意点云/Splat 自动语义分割或网格重建。

| 环节 | Beta 最小可交付 | 后续可扩展 |
|---|---|---|
| Inspect / Structure | 读取独立 USD Prim、视觉网格、已有层级、尺度和已知属性；列出缺失/不支持与来源 | 单体 Mesh 分割、点云/Splat 转换、对象跟踪、人工纠正 |
| Semantics | 指定或建议固定/可移动、支撑面、用途等有限类别；保留用户原标签 | 语义识别、可抓取/容纳/打开等复杂 affordance |
| Proxy | 简单 box/sphere 等受控碰撞代理，可人工调整、检查覆盖及碰撞；至少一种基础代理自动建议 | 凸分解、多部件动态碰撞、凹形/柔性代理，高复杂度优化 |
| Physical parameters | 质量、密度/重心、摩擦等按已知规格、体积及材料假设建议；未知尺度或关键属性则停在提案/要求确认，不编造 | 校准试验、测量导入、材料识别、反演、概率/参数敏感性 |
| Articulation | Beta 合同预留并可表达已有标准 Joint；简单门/铰链 P1 | 多关节、执行器、约束、机器人/人物 |
| Validate | 结构/单位/质量/碰撞、简单重力接触/稳定性；结果带 revision、参数、限制与失败证据 | 多求解器、精度验证、复杂接触、材料识别、行为验证 |
| Repair / Review | 给出显式候选 patch，有限次重试，只改许可字段，保留原值/来源、按短锁 CAS 提交；失败/未知不可伪装 PASS | 工具驱动的搜索、参数估计与更复杂自动化 |
| Publish | 审批有效绑定输入 revision/patch digest，发布到独立可回退工作层，保留原视觉层；重开、重跑、关闭全部 AI 仍可验证 | 跨项目资产版本、供应链溯源及可协作审阅 |

接口示意：`world.inspect`、`physical_authoring.propose`、`physics.create_collider`、`physics.set_mass_properties`、`validation.validate_asset`、`simulation.run`、`validation.compare_runs`、`physical_authoring.revise`、`world.review_patch`。不得为名字而制造重复 Registry；最终粒度以 0.6B 实际合约决定。区分 SDK（算法）、Tool（窄权限执行）、Skill（可复用流程）、Harness（Agent 编排）。Phase 0 用确定性策略/测试 fixture 验证同一合同，Phase 2 才让真实 Agent 执行。

端到端 flagship：已有结构化、无可靠物理属性的自建房间或厨房。用户声明“这些物体应能被移动、受到重力、落在支撑面上”，系统建议对象物理语义、简单代理、质量与摩擦假设，查缺失、运行碰撞/落地/稳定性测试、指出失败并提出修复，用户确认后发布 USD。门/抽屉铰链和简化控制作为 P1。整间由生成模型产出的未分割场景转换是后续实验，不是 Beta 强制 Gate。

关键反例：自建两件外观完全相同但已知质量不同的物体。系统必须保存不同的可信已知质量；未知真实质量不能从相同外观唯一推断。另做同外力或冲量下不同质量的加速度/速度响应，对照初值和容差；自由落体本身不能证明质量不同。故意注入质心/单位/碰撞代理缺失或无效参数，预期明确识别、修复建议或停在用户确认。对摆放验证成功也不能声称参数为真实测量值。

### 4.2 时钟、状态、感知与动作

- Simulation Session 持有只读 source revision/closure、model/solver/version/settings、run_id、seed、设备、时间和唯一 owner。命令包括 configure/build/reset/start/step/pause/stop/get_state/checkpoint/restore/bake；按后端实证声明 checkpoint 是否可恢复完整求解状态，不能把 pose 快照当完整 checkpoint。
- 固定/配置物理 dt、控制频率、感知频率、视口刷新和记录频率独立；例如 240 Hz 物理、60 Hz 控制、30 Hz 相机、24 Hz bake 仅为示意，不是性能承诺。离线固定步可慢于实时。
- 控制周期：在明确 step 边界读取带时间戳的 observation，控制器生成带有效期、单位、范围限制、来源与目标 actuator ID 的 action，应用并积分，再获取下一状态。LLM 仅提交目标、约束、策略、高层诊断，不能同步阻塞每一步。支持动作过期、传感延迟、丢帧、越界、不可达/超时、暂停和停止，显式安全默认状态。
- 传感器安装位置、内外参、噪声模型配置、frame 与关系存 USD；实时 RGB/depth/segmentation/IMU/contact/raycast 数据用进程内 buffer、有界共享内存（如实际验证）或独立 artifact；不往 USD customData 塞逐帧图像或点云。Manifest 记录 frame_id、timestamp、revision、state_id、单位、shape/dtype、相机内外参、坐标/深度定义、有效性。
- 高低频数据平面与命令平面分开：首先明确可复制的 typed artifact；RPC 小消息传引用、不传大数组。共享内存/跨进程 GPU data interchange、DLPack、零拷贝只在可证明所有权、设备、生命周期和同步时增设；不能从进程内张量共享推出跨进程零拷贝。
- 用适配器把一组选定时刻状态转标准 USD Xform 时间采样和形变 Mesh points + extent，拓扑适用时保持一致；大缓存独立存储。只在批准后提交专用层，不覆盖用户 override。仿真源变更导致旧 run stale；显式重新构建/更新支持的 model 参数，不静默继续旧 run。

### 4.3 技术候选与准入

Genesis World + Quadrants 为优先评测组合：公开接口支持 USD 刚体/关节导入、统一多物理求解和多类感知；Quadrants 上游声明 CUDA、Metal、ROCm、Vulkan、CPU。Newton + Warp 作为对照组合，Newton 公开提供 USD 支持与多种求解器；Warp GPU 主要 CUDA，当前 Apple Silicon macOS 后端 CPU-only。两组均需锁版本、完整依赖/许可证审计、实际运行确认。不强制同时维护两套正式求解器，也不要求 DCC 通用几何改写全部内核。

关键已核实限制：Quadrants 官方 README 表明原 Taichi C-API、AOT 已移除。不能假定可将 Quadrants 编译模块直接链接到 OpenExec C++ computation；优先 Python Worker + 显式 typed data 的组合。候选直接嵌入式桥接只能作为独立研究，必须有真实版本、可维护接口、线程/GIL/上下文/错误/生命周期及 GPU 同步实测证据才可采用。禁止在 OpenExec 调度线程中默认嵌入 Python、阻塞等待外部仿真或每节点 RPC。

Linux RTX 3080 Laptop 16GB 为首验机器；不默认升级主机驱动或更改正式 CUDA/OpenUSD。Windows、macOS Apple Silicon、ROCm 逐能力实测；用户现有 Intel Mac + AMD Radeon 不等同于 Apple Silicon Metal 支持，若条件不具备记录 NOT_RUN/BLOCKED。不得以 CPU 回退冒充 GPU 成功，也不保证各 solver/device 等价。

### 4.4 Beta 原生 Physical AI 能力分级（本版主动收敛）

P0 = Beta 上线必验；P1 = 可显著提升体验，独立 Gate，不默认阻塞 P0；P2 = 在有预算时实验性验证；P3 = 后续独立专项。研究探针与发布门槛分开。

| 能力 | 优先级与边界 |
|---|---|
| 可编辑、可持久化世界与物理数据 | P0：普通 USD/标准刚体字段、语义、单位、质量/摩擦来源和验证 Profile，普通资产不强制 |
| AI 物理创作 | P0：真实 Agent 对结构化独立对象提出物理属性、基础 collider、诊断/有限修正；支持人工确认、显式 unknown、可追溯变更；不是高级视觉理解 |
| 刚体、重力、碰撞、基础物理材料 | P0：简单坠落、堆叠/滑动/接触，自建解析/数值对照及稳定性门槛 |
| Runtime State + 视口同步/烘焙 | P0：持续仿真 states 刷新、状态序号/时间/来源、暂停/重置、停止、结果层、重开与回退。先验证低频有界更新、不要求实时 GPU 共享；仅重开文件不算持续同步 |
| 最小感知、动作、反馈 | P0：可信状态/接触观测（实际支持接口）、一次有边界的力/冲量或等价受控动作、仿真反馈，至少一次基于结果的受控修正/重跑。Agent 能请求实验并读取结果（Phase 2）；不要求 RGB/Depth/IMU 套件或完整控制机器人 |
| 高级碰撞代理与简单关节 | P1：凸分解等、门/抽屉/限位、简化 actuator/PID 或微型车辆控制；单纯展示动画不算物理控制 |
| 感知和控制 SDK 扩展 | P1/P2：实际 RGB/depth、IMU/contact、raycast、时钟与基础闭环；按真实后端能力逐项声明，不将高级传感器当成 P0 阻塞 |
| 生成输入物理化 | P2：用户授权的结构化生成/扫描 Mesh 或原始表示的有损转换 micro-probe，记录物体身份、尺度、拓扑、外观转换损失；Atlas 等专用模型集成非必需 |
| 布料、软体、颗粒、流体 | P2/P3：0.6A 做小型研究探针，Phase 1 可展示布料/简化坐垫，如可维护。Beta 不再强制布料/软体/流体求解产品化；不要求真实老化或工程材料精度 |
| 专业车辆/机器人、RL/VLA、ROS2、工业传感、高精度物理与多场耦合 | P3：未来独立应用或专项。保留 frame/time/obs/action 接口，不提前安装大规模训练依赖 |

### 4.5 四级验证

V1 结构/Schema：必要参数、类型、单位、frame、关系、拓扑、物理/视觉材质分离、依赖闭包；V2 物理数值：重力下落解析对照（碰撞前）、接触及穿透、约束限位、能量/动量按已知条件、软体回弹容差、固定种子复跑和求解器差异；V3 感知与时钟：静态几何距离、已知姿态/运动、frame 校验、同步、相机重投影/深度定义、丢帧/过期观测；V4 控制闭环：同初始状态、目标、动作范围、成功率、稳态误差、停车距离、异常/超时、无控制 vs 控制对照。每次报告含版本、Profile、输入、后端、设备、阈值依据、结果和不支持/跳过项。通过数值玩具场景不代表工程真实性或安全认证。P0 完整执行 V1/V2 与有限状态/动作对应 V3/V4 的适用检查；高级传感器和 PID/机器人专项未实现时为 NOT_RUN/NOT_APPLICABLE，不计入 P0 通过范围。每个 Profile 的测试项、预先阈值和适用条件应随报告公布。

### 4.6 Phase 0.6A — Physical AI architecture & backend assessment（紧接 0.5）

研究范围不是全量产品集成；先锁定证据和真正的计算边界，再冻结 0.6B SDK 合同。独立目录、独立虚拟环境、一次一个 GPU 重负载。所有结果使用自建无外部依赖场景，不改正式 SDK、发布、旧项目、旧 tag。若需网络安装、驱动改变或昂贵长时构建，按环境要求取得授权。

| Gate | 实验 / 验收 |
|---|---|
| A01 基线冻结 | 核对 Phase 0.5 交付、源码/原始日志/失败、原 SDK、历史项目、Git 状态；仅用户批准后选择性冻结 Phase 0.5，禁止混入他人改动 |
| A02 版本与能力 | 锁 Genesis World/Quadrants/Newton/Warp 的 release/commit、Python/uv、PyTorch/原生库、CUDA、设备、安装体积、wheel/JIT 缓存、上游许可/第三方包；文档与实测矩阵分开 |
| A03 Num kernel | 同一几何/FK/点变换纯值小核，普通 NumPy/C++ oracle vs Quadrants CPU/CUDA 与 Warp CPU/CUDA；小/中/大输入、FP32/FP64 支持、全数组数值误差、冷 JIT / 热 p50/p95、传输及同步、异常、显存。不可用路径如实标注；不得因同名类型宣称互通 |
| A04 Standard USD & authoring fixture | 原 Y-up 米制/Z-up 非米制等价物理场景保留，尝试 Genesis 与 Newton 实际 USD 接口，核查 mass/inertia/frame/shape/limits/friction/身份，不暗丢字段。基于同一 fixture 增加去除部分物理字段的工作副本：直接 SDK/确定性测试驱动从独立 Mesh 生成最小 collider 和物理参数提案，显式 unknown/来源/用户值保护；不需要真 Agent 或生成模型，识别能否完成 P0 物理创作管线 |
| A05 Physics A/B | 相同初态/dt/物理材料、可比较配置下做无阻自由落体+接触、堆叠/滑动、简单关节驱动。两组 CPU/GPU 各可行设备实跑；误差阈值在观察结果前声明，采样数/时段/steps、VRAM、吞吐、稳定性、启动时间、失败和恢复；不同 solver 物理近似说明，不要求逐位一致 |
| A06 Deformable（研究项） | 保留同一简化 cloth 悬垂/静态碰撞、小软体压缩/卸载探针，核实 solver/material/mesh constraints；若不可用如实记 BLOCKED/NOT_RUN，区分研发选型加分项和 P0 必需。不能冒充验证真人沙发或工业泡棉，不能因此直接否决能完成 P0 的 solver |
| A07 Sensors / Control | P0 先验证真实状态观测或 contact、一次受限 action、连续 step 及反馈（数值对照、时间戳、限幅/超时/停止）；再按条件评估 RGB/depth、ray/IMU、简化关节 PID 等 P1/P2 micro-probe，不接 LLM；接口缺失、设备不支持或只完成部分明确标注，不伪造 |
| A08 Exec ↔ Quadrants | 复用 Phase 0.5 隔离 Exec C++ candidate；纯值输入快照 → Quadrants Worker 计算同一可验证核 → typed result → 普通 consumer / 可选独立 Exec 纯值派生计算；真实改变相关/无关输入并核依赖/结果键，缓存 scope、拷贝量/延迟/失效/进程退出。A 路径独立任务组合；B 路径直接 native callback 根据锁定版稳定 API 判断，若缺 C-API/AOT 等则 BLOCKED/DEFER，不强行嵌 Python |
| A09 Exec ↔ Genesis | 从相同 USD Rev 在普通路径和可选 Exec 计算几何/边界等输入，用明确 adapter 构建 simulation model；修改影响物理形状的参数重建/受控更新，修改无关标签不误重算/重建（依据声明）。运行 step 独立于 Exec；基于 immutable snapshot 的纯值派生可单独验证。不按每节点调用 simulator |
| A10 State / USD / Render handoff | 保存指定 step 刚体位姿和有条件的软体顶点至标准 USD bake 层，校验 source revision/timeCode/轴/变换/拓扑/回读；原版 OpenDCC/Storm 至少真实打开/播放/看见变化，另查持续仿真状态映射和 owner/发布边界；若只重开文件不得宣称实时同步。固定 camera+light 的 Cycles snapshot fixture；Cycles 未构建记 BLOCKED_BY_0.6R，0.6R 必须实际渲染 |
| A11 Graphics & resource | 调查 Cycles Hydra 源码/版本及 Genesis Nyx/Rasterizer、Quadrants 设备映射；验证分进程资源预算与取消，记录 CPU/GPU/VRAM、冷启动峰、UI 心跳、原 0.4 timeout 根因仍未确认；0.6R 增补 Cycles+仿真并行 |
| A12 Failure / reproducibility | 原 NaN/负质量/非法 joint/依赖/单位/坐标/artifact/revision/崩溃/超时/取消/恢复及回归等负测保留。补同外观不同已知质量的合成反例、未知尺度的拒绝/确认、已有实测值保护和候选 patch 的来源检查；不得把参数估计或仿真通过标为 measured |
| A13 Decision & roadmap | 输出每后端 PASS / FAIL / PARTIAL / BLOCKED / NOT_RUN（能力维度）、热/冷成本、数值正确、平台、成熟度、许可证入口、维护成本、未验证项，标明 P0 必备与探索项的证据区别，建议 Adopt/Limited/Defer；用户选择单一正式求解器，Quadrants/Warp 使用范围；登记进入 0.6R/0.6B 的必需 blockers，不替换正式 SDK |

交付物：PHASE_0_6A_REPORT.md、PHYSICAL_AI_ARCHITECTURE.md、BACKEND_COMPATIBILITY_MATRIX.md、SIMULATION_ADAPTER_CONTRACT.md（候选接口）、最小 PHYSICAL_AUTHORING_CONTRACT.md（试验性提案/来源/验证/修正/发布数据合同，可作为架构文档章节）、ADR、锁定环境、可重放的源码/输入、原始日志与摘要、实图/数值/性能和失败。Gate 完成是研究交付；某候选不具备特定能力必须明确，不能将调查完成等同产品通过。禁止用新演示替代未通过的测试，不开真实 Harness、不集成 Atlas、不做完整私有 Schema、不写新沙发、不开始任何专业产品。

## 5. 渲染器战略与选型

- HdStorm：保留原生交互视口与快速预览；不把 Storm 通过当作路径追踪验收。
- **Cycles Hydra：优先正式 DCC 渲染候选。** 官方仓库明确提供针对 OpenUSD 25.11+ 的 Hydra Render Delegate 构建步骤，当前 26.11.1 符合最低版本条件，不代表与现有 Clang/Qt/TBB/MaterialX/ABI 一定兼容。官方构建说明也报告标准 USD 路径无 OSL/NanoVDB 支持；须以锁定版实测。CPU/OptiX/CUDA、Metal 和支持矩阵分别验证，不能外推 Blender 内置功能。优先隔离原版构建，待选择后才做有针对性的深度改造。
- OVRTX：可选对照和未来高性能 NVIDIA 后端。预发行/版本、独立接口、许可、驱动、ovstage 等重新核实，不设为跨平台核心或默认依赖，非当然 Hydra delegate。若选择 NVIDIA-only 正式后端需用户明确接受。
- Genesis World 的原生 Camera Sensor（含 Rasterizer/Nyx 等实际锁定版本适用的渲染路径）主要负责控制和感知；Nyx 是专门的路径追踪相机传感器候选。它和 Cycles DCC 渲染的职责不同，不要求共享内部渲染数据或维护两个正式 DCC renderer。不将高成本 Cycles 图像设为每个物理时间步的必需输入。
- 0.6R 确认真实 Cycles Hydra 构建与渲染（若必要隔离同版本 USD），验证同一自建 Stage 的 Mesh、实际 0.5 标准 bake、曲线、Subdiv、材质、灯光、实例、相机景深和时间采样；MaterialX Noise/PBR/织物和 AOV 能力不能从现有 Storm 实验推断。
- **Genesis ↔ Cycles**：以 A10 的相同 source revision、step、camera、axis、单位、坐标、拓扑为输入；渲染静止与运动两个时间帧、已验证软体变形（如后端支持）；核对轮廓、相机投影、姿态、depth 语义（z-depth/距离）、有效像素及物体 ID（若可用）、时间与 provenance，比较 Genesis 原生感知与 Cycles 输出，不以跨引擎逐像素一致为门槛。先真实独立 bake + render，实时 shared state/SceneIndex、GPU zero-copy 另作 Limited/Defer，不能将离线文件互换冒充实时直连。
- **Quadrants ↔ Cycles**：验证 Quadrants 生成几何/形变走 typed output → 标准 Mesh → Cycles Hydra 渲染，同一 GPU 中隔离进程顺序和受限并行运行，记录 VRAM/JIT/OptiX 峰、延迟、取消/异常恢复、GUI 响应。不要求直接链接 Quadrants 到 Cycles kernel，不假定 CUDA context 或设备指针共享。不支持实时零拷贝不构成 USD 路线失败。
- **OpenExec ↔ Cycles**：验证 Phase 0.5 的标准 bake 在实际 Cycles delegate 成像；自定义直接 Hydra Mesh 目前已 BLOCKED，不为 Cycles 特殊扩展重复制作私有几何。若需要直连另做 SceneIndex/dirty/time/真实帧研究。
- 输出版本化 RenderJob、场景 revision/hash、camera/sim_step/timeCode、render settings、颜色配置、Beauty linear EXR 或可说明的实际输出、实测 Depth/Normal/Object ID AOV 及单位/空间/映射，预览 PNG、日志、耗时/显存。缺失 pass 明确 unsupported，禁止伪造。
- 0.6R 后在证据和用户批准基础上选择一个正式 DCC 后端。如 Cycles 不满足关键需求，先报告 blocker 和有边界的修复方案；OVRTX 对照仅在有必要并获授权时测试。不得用 Storm 输出冒充最终 renderer 或默默替代。具体版本许可证、二进制依赖、可商业分发性另行审核，开源主仓许可证不等于全依赖具备分发权。

## 6. 阶段路线图及退出门槛

| 阶段 | 核心任务 | 退出门槛 |
|---|---|---|
| **0.5 OpenExec & Compute Architecture（已研究）** | 独立 Exec 候选、实际依赖/cache/失效、Far、标准 USD bake | 之前审核建议验收 Limited；用户批准后选择性冻结；direct Hydra、自定义 Mesh、联合构建及正式启用仍未完成 |
| **0.6A Physical AI Architecture & Backend Assessment（下一步）** | 评测 Genesis World + Quadrants vs Newton + Warp；标准 Physics、最小 Profile、数值及传感/控制 micro-probe、OpenExec 计算边界、状态/文件交接；同一小 fixture 加入物理作者数据缺失、来源、已知/未知质量及简单代理的微型实验 | A01–A13 研究证据齐备；候选选型与用户决定，明确不可用项及修复责任；P0 证据与探索项分列，无正式 SDK 更换，无真 Agent、Atlas 或 Film |
| **0.6R Rendering & Simulator Interop Assessment** | 优先 Cycles Hydra，验证 0.6A 实际物理/Quadrants 网格输出；Genesis Camera/Nyx 感知候选；有理由才测试 OVRTX | 同一 USD 真实成像/逐帧几何、传感/渲染时序、材质/AOV、资源、许可/依赖；选择单一正式 DCC renderer；文件交接不冒充 direct GPU |
| **0.6B World SDK Foundation & Generic Authoring**（原 DCC SDK 任务） | 依据两次选型固化 typed SDK/Capability Registry、迁移历史 ID、Build/Protocol/Backend 身份、通用受控 authoring/发布、Project Type/Extension 最小合同；最小物理提案/证据/验证/状态/感知与动作合同；无需重命名现有包 | 非 Tile/Marker 计算安全发布、冲突/回退/重开/视口，来源及 unknown 可保留。普通计算默认、Exec Limited；MX/Exec 正式联编前全回归；不做真 Harness 或空的通用平台框架 |
| **0.7 Geometry SDK** | 复用历史 portable 能力和 libigl、OSD、Embree；轮廓/放样/扫掠/变形/法线/细分/接缝/UV/空间查询、基础碰撞代理、尺度及拓扑校验；审计 OpenDCC 原生能力和 binding | 旧沙发关键数值合同、非沙发复用、退化/越界/单位/点序/拓扑/简单代理验证、USD reopen；不依赖 bpy |
| **0.8 Material, Lighting & Camera SDK** | MaterialX/UsdShade、程序化纹理、UV、PBR/磨损、光照/相机与 RenderSettings；视觉与物理材质分离 | 正式 runtime 与 Storm/选定 renderer 实际节点/绑定/图像；swatch、相机、单位、支持矩阵、损失与降级 |
| **0.9a General USD Project & Asset** | Standalone/Managed USD、自由目录、引用/资产、稳定身份映射、物理/语义来源与可选 Profile 元数据 | 不同轴/单位/入口/相对依赖的普通 USD 安全保存、托管事务、资产版本/未知字段保留；纯艺术资产无物理强制 |
| **0.9b Local Git & Version Management** | 用户项目 Git、文件/代码/配置差异、checkpoint、回退与 USD Revision/CAS | 本地真实审查/恢复并刷新，保留 dirty/未跟踪、忽略 secrets/cache，无远程 push |
| **0.9c Physical Rendering Runtime** | 单一 renderer 产品化、隔离渲染/取消/资源、实测 AOV/颜色、sim snapshot 合同 | 真实场景/快照渲染、来源/时间明确、错误不污染场景、无 fallback 冒充 |
| **0.9d Physical Authoring Data Model & Simulation Runtime** | P0 标准 Physics、最小 Profile、参数证据/提案及碰撞代理工具、选定 solver、刚体/接触/材料、Runtime State/Clock/bake/暂停停止 | 已有结构化但 physics 不完整的资产在直接 SDK 下形成可审查提案，真实仿真，来源/未知/用户值保护、物理 V1/V2、错误拒绝、状态和 revision 管理；布料/软体仅在已验证的范围内研究 |
| **0.9e Runtime State, Observation & Action**（收敛原完整 Sensor/Control SDK） | 实际状态/接触观测、受限物理 action、时钟/身份/事件、视口有界同步、暂停/重置、记录/烘焙；简单控制器与传感器按候选能力探索 | 最小世界状态-观测-动作-反馈在离线固定步实际运行，至少一个非重开文件的受控视口状态更新路径；不要求完整 RGB/Depth/IMU/Raycast、机器人训练或 PID 全套 |
| **0.9f Physical Authoring Validation & Integration** | 直接 SDK 驱动提案 → 物理验证 → 可解释诊断 → 有界修正 → 重跑 → 批准/回退；真实故障、UI/Render/Sim 共存；最小结构/数值/感知动作相关验证 | 只读原层、未授权拒绝、错误与 stale 不发布、结果及不确定性可回看；关掉模型/网络推理路径仍可手动/确定性运行；保留旧 SDK/发行/项目回归 |
| **Phase 1 Old Sofa Revisited** | Codex 用正式 SDK 重建 2/3/4 人座、程序化磨损材质/渲染/本地 Git；将具有视觉与独立结构的对象物理化（尺度、材料假设、质量/碰撞代理、刚体稳定性）；cloth/简化坐垫实验可选 | 冻结 Blender lab Gold Standard 的视觉/几何证据、真实基本仿真、显式参数来源、可编辑/回读/压制错误和回退；不以完整人体、工业泡棉、全软体或高级传感器阻塞旧沙发 |
| **2.1 DCC Studio Application Shell & Extension Host** | 首个独立 Profile、PySide6 Startup/工作区、复用 OpenDCC Viewport/Timeline/Outliner/属性；第一方 host、任务/物理属性/证据/验证与状态面板 | 真实 Diagnostics Extension 增加 UI、Project Type、Tool/Skill 与 worker；禁用后 Core 可运行；mock 足够；最小必要 C++ binding、上游合并演练 |
| **2.2 Harness & Agent Integration** | Strands/OpenHands、World/DCC Assistant、Agents as Tools、独立运行时、真正模型、权限和项目隔离；受控自建 Tools/Skills | 真 Agent 可调用物理提案/验证、仿真/状态与审查工具；取消/恢复，模型关闭后 Core 仍可用；推理不阻塞 GUI 及物理子步，不越权写入或泄露密钥 |
| **2.3 AI Physical Authoring & Review（核心产品 Gate）** | 真 Agent 对未硬编码的独立对象或已结构化 USD：读场景、识别缺失、赋予/建议物理参数及简单 collider、运行真实实验、诊断/提出修正、审批/版本发布；普通 AI 几何材质编辑保留 | 用户只用 GUI 和自然语言完成完整任务；同外观不同质量/未知参数反例、修改可审查、有证据/允许拒绝、失败不改正式场景；关闭 Agent 后仍能回读并用同一 SDK 仿真 |
| **3.1 Case 2 — Structured World Physicalization（房间/厨房）** | 将自建或用户明确授权、对象已结构化的室内环境从视觉场景物理化，区分固定/可移动、支撑与碰撞、物理参数证据/诊断；P1 门/抽屉关节 | 主力差异化场景：多对象身份及物理准备、真实重力/碰撞/稳定、逐项报告/修正/版本，原视觉模型保留；不要求 Atlas 直接生成或自动切分一体化场景 |
| **3.2 Case 3 — Racing Car / Interactive Proxy（P1/P2 独立研究）** | 原创简化赛车、轮胎/关节/转向、可选视觉/IMU/ray 感知、PID/状态机、目标行驶或停车；可加简化人物代理。非 P0 完整产品前置条件 | 如果执行，按实际 Profile 证明真实物理控制和闭环、误差/感知/动作/风险限制、真实渲染与资产复用；不能宣称专业车辆精度或人体模型精度；若不能完成不阻塞 P0 Beta，明确未开发项 |
| **3.3 Competitive & Physical Authoring Benchmark** | 冻结 SDK 做新任务盲测；程序化 DCC 对照 Blender/bpy+同档 Agent；物理准备对照原生 solver/现有 USD 工具按实际环境；视觉生成对照只在用户授权时、非必须 | 衡量任务完成、有效物理字段、来源覆盖、无效/未知识别、审查返工、交互延迟、token/成本、场景可回读/仿真且模型关闭、失败及恢复；不虚构覆盖率。实验区分生成质量与物理化质量 |
| **Phase 4 Productization & Beta (DCC Studio)** | 在单一首发应用中验证安装/卸载、运行时/allowlist、许可、安全、恢复、迁移、性能、用户任务/文档 | 干净机独立安装，不依赖 Codex/Film/Atlas；通过 P0 创作 + AI Physical Authoring + 最小原生 Physical AI 交互链及真实渲染、审查/回退；批准外测后发布 |

0.6A/R 仍为研究；0.6B 固化基础接口与通用 World Core；0.7–0.9f 最小实装；Phase 1 按既定沙发目标验收，不先做真 Harness。0.9e/f 保留阶段编号和基础合同，收缩完整传感器、控制、软体产品化的强制工作。3.1 将原 v0.4 环境案例提前并明确为物理化旗舰；3.2 由原赛车和人物研究演进为可选进阶项目，不阻塞 Beta。只有以后用户或实际需求决定，才启动 Film/Robotics/Physics/Agent World/Generative Renderer 等应用专项。各阶段按用户验收推进，候选阻塞明确升级/修复/降级，不暗中扩大开发范围。

## 7. Beta 产品范围及验收

| 优先级 | 能力 |
|---|---|
| P0（DCC 创作） | USD 直接打开/编辑/保存、Managed Project、Viewport/Outliner/属性/Transform、程序化 Geometry/Material/PBR、光照/相机、单一实际物理渲染器、资产引用、Git/审查回退、第一方 host、真实 Strands + OpenHands（Phase 2 后）、隔离执行/资源治理 |
| P0（AI Physical Authoring） | 面向结构化独立 Mesh/Prim 的物理字段编辑与 AI 自动建议、真实来源及 unknown/估计/实测区分、最小碰撞代理、用途 Profile、真实重力/刚体/碰撞/材料及 V1/V2 验证、诊断/修正、审批、仿真状态与视口同步和 USD bake/回读 |
| P0（最小交互） | 可信世界状态观测、至少一种受限动作及实际仿真反馈、高层 Agent 能提出实验并读取真实结果，世界在无模型条件下仍可操作 |
| P1 | 高级代理自动化、基础关节与可运动物体、简单控制器、更多传感器 SDK 和资产/几何/材质工具 |
| P2 | 布料/简化软体、基础流体/颗粒实验、结构化生成场景物理化、RGB/depth/IMU/ray 组合、赛车/人物代理与进阶闭环（按实测与预算） |
| P3 / Beta 后 | Film Studio、Robotics Lab、Physics Lab、Agent World 等独立应用，完整生成式渲染、任意生成场景结构化、复杂角色、专业车辆/机器人训练、大规模 RL/VLA/ROS2、工业精度、高级传感、高级 VFX、第三方插件生态 |

Beta 不与成熟 DCC 或机器人平台比较谁具有更多功能。差异化评测一条核心工作流：从已有可编辑的三维资产到有证据、能实际仿真、可复查修订的物理化资产，以可解释物理语义和显式世界状态为中心。生成模型擅长的视觉或空间生成作为潜在来源，非必要的前提条件。对现有产品实际能力只依据获得许可的评测及官方证据，不凭主观评分宣称全面领先。

**Beta 发布 Gate（必须同一个可追溯的世界）**：
1. World：普通 USD 独立对象、物理及语义字段、安全保存/重开、版本化；DCC 核心可编辑与真实渲染。
2. Physical Authoring：真实内置 Agent 为此前没有完整物理属性、非硬编码的已有对象产生参数及 proxy 候选；对缺资料询问用户或标记估计/未知，禁止以外观编造 measured。
3. Physics：实际执行刚体重力与碰撞/接触/稳定性实验，结果有源 revision、方法、阈值及适用条件。
4. Perception/Action/Feedback：可信状态或接触观测、受限动作、实际状态变化与视口同步；Agent 根据物理结果提出修正并可重跑。无需全套相机/IMU/机器人策略训练。
5. Review & Publish：用户审核物理属性、假设、报告、差异；批准后发布，不批准或不通过不改权威世界；可拒绝、撤销、回退、重新仿真。
6. Model-off：退出 LLM/生成服务或禁用其网络推理，用已持久化 USD 和安装好的 SDK/runtime 仍能打开、编辑、真实仿真、渲染、播放；模型不可用时功能明确降级而不是伪装生成成功。
7. Production：干净机独立安装、资源/安全/许可/恢复与用户体验，Linux 首验，其他平台据真实能力；真实用户小规模验证前由用户批准。

成功指标不只视觉质量：非硬编码盲测任务真实成功率、指定 Profile 合格率（明确分母）、物理属性出处/验证记录覆盖、需人工补充的未知值率、模型估计误差（有 ground truth 的合成/实测样本才计算）、修正迭代数/返工、耗时与 token 成本、CPU/GPU 预算、失败拒绝、模型关闭后的完整功能。验证通过不等于真实世界的工程精度或安全认证。高级传感器、生成模型、软体等未达到时诚实标注不支持，不影响已达到且经审核的 P0。

## 8. 研发证据及治理

- 每阶段先审计实际仓库、读 AGENTS.md、前阶段报告/锁/任务状态；保留历史和失败日志。只对已验收的交付选择性提交/tag，不混入其他改动；禁止未经授权 push、破坏性 reset/clean 或移动已有 tag。
- 可复现命令、环境/身份、校验和、退出码、数值表、负测、必要实际截图/渲染、限制和用户决定；大型构建、缓存和密钥不入 Git。阶段状态 PASS/FAIL/BLOCKED/NOT_RUN/PARTIAL 明确。
- Capability ID、单位/坐标/类型、后端支持、版本、错误、副作用和资源预算；历史 Blender tested 状态不冒充 OpenUSD READY。SDK 不 import 案例、UI 或 Film，至少一项非原案例复用验证。SDK ≠ Tool ≠ Skill：Phase 0.6B 起设计结构化 tool 合同，0.9 验证 mock/直接调用，Phase 2 真实注册给 Agent。候选接口如 physics.configure_scene/set_mass_properties/create_collider/create_joint、simulation.start/step/stop/bake_to_usd、sensor.create/capture、controller.bind、validation.validate_asset/physics/control_loop；最终名称及粒度按实测冻结，运行时 step 不交给 LLM 逐调用。未经测试的 Coding Agent 新代码不自动登记为可信能力。
- 原生依赖锁/ABI、候选构建身份、项目 schema、算法版本、许可审计分开记录。世界输入 Provider 对每次导入的来源、representation、尺度、拓扑/分割与材料损失建最小记录；未知与估计不等同实测。已有字段不静默覆盖；不自动引入模型服务或外部资产。上游 OpenDCC subtree 合并能力保留，特殊 C++ 改动只针对实测 Binding 缺口。
- 本文件为 v0.5 独立路线图提案，继承 v0.4 技术选型与实验细节，给 Codex 时需按当前实际仓库历史文档安全更新后续规划（保留历史记录与他人改动），不是批准覆盖现有 ROADMAP.md 或替换旧验收报告。

参考资料/依据：
- 项目：reports/PHASE_0_3_REPORT.md、reports/PHASE_0_4_REPORT.md、docs/architecture/UNIFIED_USD_CORE.md、COMPUTE_CANDIDATE.md、docs/sdk/COMPUTE_DECISIONS.md、旧 HITCHCOCK_DCC_PRODUCT_ROADMAP_V0_2.md。
- Phase 0.5：reports/PHASE_0_5_REPORT.md、docs/architecture/COMPUTE_ARCHITECTURE.md、experiments/compute05/README.md、docs/learning_notes/phase-0-5-openexec.md、docs/decisions/phase05-dcc-platform-boundary.md。
- Genesis World：https://github.com/Genesis-Embodied-AI/genesis-world；安装/平台：https://genesis-world.readthedocs.io/en/latest/user_guide/overview/installation.html；USD import 示例与支持范围：https://genesis-world.readthedocs.io/en/v1.4.4/user_guide/assets/usd_import.html；传感：https://genesis-world.readthedocs.io/en/latest/user_guide/sensing/index.html；Nyx：https://genesis-world.readthedocs.io/en/latest/user_guide/rendering/index.html。
- Quadrants：https://github.com/Genesis-Embodied-AI/quadrants（README 的 Removed components 明列 C-API、AOT）；张量文档：https://genesis-embodied-ai.github.io/quadrants/user_guide/tensor.html。
- Newton：https://github.com/newton-physics/newton，https://newton-physics.github.io/newton/stable/；Warp：https://nvidia.github.io/warp/。
- OpenExec：https://openusd.org/release/intro_to_openexec.html；UsdSemantics：https://openusd.org/release/api/class_usd_semantics_labels_query.html；UsdValidation：https://openusd.org/release/api/md_pxr_2usd_validation_2usd_validation_2_r_e_a_d_m_e.html；SimReady：https://docs.omniverse.nvidia.com/simready/latest/。
- Cycles Hydra 官方构建：https://github.com/blender/cycles/blob/main/BUILDING.md；OVRTX：https://nvidia-omniverse.github.io/ovrtx/。
- 上述为 v0.4 已记录的 2026-12-25 技术调研输入（官方动态文档/仓库），不等于锁定版本规格、商业许可最终结论或本机运行结果。Phase 0.6A/R 必须固定 release/commit 和许可证文本后实测。
- 本次 v0.5 的战略依据：用户随本次会话提供的 Atlas / Generative World Model 与 AI Physical Authoring 比较、平台多应用规划；不重新评估或断言 Atlas 的当前实现能力，不批准引入该模型或其服务。
