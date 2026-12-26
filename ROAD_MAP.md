# Hitchcock AI-Native DCC — ROAD MAP

版本：v0.3 | 日期：2026-12-25 | 状态：用户确认的研发方向、分阶段实施与验收计划  
适用项目：`hitchcock-openusd-lab`（首验 Linux x86_64；开发机 RTX 3080 Laptop 16GB）

> 本版综合此前 Phase 0.0–0.4 验收、独立 DCC 产品规划 v0.2、Film 解耦、第一方扩展、Physical AI 和渲染器选型决策。替代旧规划中的后续阶段顺序和产品目标，不重写已经验收的历史事实。所有后续交付均按实际证据验收，不能将计划或候选通过写成已完成。

## 1. 产品愿景与边界

**首个独立产品：Hitchcock DCC。** 以自然语言、Agent、程序化专业计算、物理模拟和原生 OpenUSD 为核心的三维创作软件。用户能够创建、编辑、预览、渲染真实三维场景，并持续复用资产；Agent 的修改始终可检查、可拒绝、可撤销、可回退。

- Hitchcock Film：后续专业应用/第一方扩展，可通过独立 Application Profile 组成另一个产品。Film 依赖 DCC 平台；DCC Core 不知道 Film、Sequence、Shot、剧本、角色 Agent 的存在。普通场景不要求影视项目数据。
- Hitchcock Generative Renderer（HGR）：独立可并行研究的渲染方向，复用确定性物理渲染及 AOV 合同，不阻塞 DCC Beta 或旧沙发。本期不要求生成式渲染。
- Physical AI：Beta 必须具备一定基础物理模拟及 Agent 调用能力，优先真实重力、碰撞、刚体、布料、物理结果烘焙。首期不承诺机器人训练平台、通用可微物理或复杂科学仿真。
- DCC 不是 Blender/Maya/Houdini 的界面仿制项目。优先通过专业 SDK 和程序化计算创造内容，手工交互用于检查与控制；不求第一版覆盖全量传统 DCC 功能。
- 现阶段由 VS Code + Codex 开发并完成 Phase 1 旧沙发；其后再正式产品化 Strands Harness 和 OpenHands Coding Agent（不是 OpenCode）。
- 优先程序化生成几何、材质、动画和模拟数据；确需引入外部模型、贴图、扫描、骨骼等资产时先解释必要性、授权及替代方案并取得用户同意。不依赖 Blender/bpy 作为正式 OpenUSD 后端，不做双向 Blender/USD 同步。
- 一次只选择一个正式物理渲染后端；允许短期隔离候选对照，不维护两个正式渲染器。HdStorm 是交互视口基线，与最终物理渲染职责不同。

## 2. 当前证据与冻结基线

| 阶段 | 当前状态与主要成果 |
|---|---|
| Phase 0.0 | 已完成：仓库、来源、历史 Blender SDK 证据审计 |
| Phase 0.1 | 已完成：OpenDCC 源码集成、统一 OpenUSD 基线和纵向试验 |
| Phase 0.2 | 已完成：Qt6/PySide6、OpenUSD 26.11.1、ABI/Runtime、构建和包分发验证 |
| Phase 0.3 | 已完成：受控 Unified USD Core、工作层、CAS、冲突、发布、回退、GUI/Worker 刷新。Git commit fe905c865604aa75e00caf66b7fc770806de498e，tag phase-0.3 |
| Phase 0.4 | 已完成研究范围审核：14/14 Gate，报告 167/167 回归测试，97 历史能力 ID、61 Gap，110 交付摘要经复核；待选择性提交/打 tag phase-0.4 |
| Phase 0.5 | 下一研发阶段：OpenExec & Compute Architecture |

重要边界：

- 现有 Stage/Layer/Revision 管理仅为受控 Tile/Marker fixture 纵向实验，并非已支持任意第三方场景的通用 Authoring。
- Eigen 3.4.0、libigl 2.5.0、OpenSubdiv 3.6.1、Embree 3.13.5 已有实际数值/几何/空间查询验证。正式 SDK 的通用接口和全面质量验证仍未完成。Catmull-Clark 与历史保留点序、点位置的 refine 不等价。
- MaterialX 1.39.5 独立文档能力已验证；MaterialX-enabled USD 与 Storm 只在隔离候选构建通过，尚未正式接入 OpenDCC 产品基线。OpenExec 当前 PXR_BUILD_EXEC=OFF。
- C49 大几何 bake 是独立未发布产物，不代表通用资产提交权限已经实现；C52 GUI 超时复测通过但根因未确认。
- 当前 SDK ID：usd-v26.11.1-ec284aa60e6c60ce；现有 OpenDCC pin、Qt/PySide6 6.8.3、CPython 3.12.16、Clang 14、C++17、TBB/其他依赖以实际锁和报告为准。保留旧 native SDK、发行安装件与项目副本；不因候选实验更改正式 ABI。
- 既有 Strands/OpenHands/书桌研究原型可以复用，不等于当前产品具备稳定通用 Agent 或安全沙箱。历史 director/prop、shot 字段只作兼容/研究证据。
- 工程源码 Git 自始存在；0.9b 要实现的是用户创作项目的本地 Git 能力，二者不得混淆。

## 3. 目标架构

依赖方向（箭头为依赖；计算数据流不等同于代码依赖）：

```mermaid
flowchart TD
  DCC[Hitchcock DCC Profile] --> P[Application Platform]
  F[Future Hitchcock Film Profile / Extension] --> P
  P --> E[First-party Extension Host]
  P --> H[Strands Harness / OpenHands Adapter]
  P --> U[OpenDCC UI Adapter]
  E --> C[Hitchcock Core Services]
  H --> C
  U --> C
  C --> USD[Unified USD Core / Project / Asset / Git]
  C --> SDK[DCC Capability SDK]
  SDK --> CPU[Geometry + Material Compute]
  SDK --> EX[OpenExec Candidate]
  SDK --> SIM[Simulation Runtime: Newton + Warp]
  C --> REN[Render Runtime: One selected backend]
  CPU --> DATA[Typed data / validated artifacts]
  EX --> DATA
  SIM --> DATA
  DATA --> USD
  USD --> REN
  USD --> VIEW[OpenDCC / HdStorm]
```

| 层 | 责任 |
|---|---|
| Unified USD Core | Stage、Layer、Composition、Resolver、EditTarget、不可变 Revision、事务发布/回退、版本和依赖闭包 |
| DCC SDK | 通用 Geometry、Material、Spatial、Lighting、Camera、Physics、Animation 等能力，稳定 Capability ID，输入输出、单位、错误、算法版本、测试和 Backend readiness |
| Compute | 普通函数执行器 + 经证据选择的 OpenExec 依赖求值；几何库独立于 GUI、Harness；纯计算与写入分离 |
| Physics | USD Physics/明确命名空间的专属参数 → Newton 模型/状态/solver；Warp 内核；输出标准 USD 可读取的运动/形变/缓存及诊断 |
| Render | 独立 RenderJob/Camera/RenderSettings/RenderProduct/RenderVar 合同，实际后端和 AOV 能力声明，输出 artifact |
| Project / Asset / Git | 普通项目、资产发布、代码配方、场景及文件历史、相对路径、恢复、用户审批 |
| Application Platform | Application Profile、Extension Manager、菜单/面板/工作区、统一项目与任务管理、用户审查、Harness |
| 第一方扩展 | Project Type、Tool、Agent、Skill、Runtime、UI、领域 schema/metadata，按 manifest 注册 |
| Film | 未来独立扩展：Film IR、剧本、Sequence/Shot、导演/角色 Agent、影视 UI/工作流；只通过平台合同依赖 DCC |

权威状态只有受控 USD 场景及其版本化项目记录。Newton、OpenExec、ovstage（若采用 OVRTX）、Hydra、渲染缓存均为计算/呈现的派生状态，不得替代项目权威数据；禁止把一个运行时对象跨不兼容 ABI 传递。USD 是世界描述，OpenExec 是候选计算依赖求值系统，专业类库执行算法，Newton 求解时间演化的物理状态，Warp 提供部分高性能计算基础，渲染器计算像素，各自职责不同。

### 3.1 Runtime / IPC

| Runtime | 组成与职责 |
|---|---|
| Studio | OpenDCC C++、Qt6、PySide6，主线程负责视口、事件、交互与 Undo/Redo |
| DCC Worker | 独立 Python/OpenUSD 及原生计算；优先复用锁定的同一 SDK 构建 |
| Simulation | 独立 Python/uv、Newton、Warp、合适的 CUDA/CPU 资源与缓存 |
| Render | 独立 C++/Python runtime，单一选定物理渲染器；隔离 ABI、版本和 GPU 资源 |
| Harness | Strands、主 DCC Assistant、Agents as Tools、编排、Skills/Tools 和审计 |
| Coding | OpenHands 受控执行环境，项目脚本、调用 SDK、测试、工作副本与错误修复 |

Python 使用 uv 锁定，C++ 使用有版本的 CMake/Ninja/native manifest；不使用 uv 解决 C++ ABI。跨进程仅传版本化请求/事件与安全 artifact 引用（相对路径、大小、哈希、schema、来源），不传大网格/体缓存于小 JSON-RPC。计算过程禁止长持有项目写锁；通过短时 CAS 和验证发布。异常、超时、取消、资源预算、错误恢复必须明确区分；进程隔离本身不等于安全沙箱。正式产品需真实执行权限隔离及 CPU/GPU/显存预算，防止 Simulation/Render/Viewport/Agent 资源竞争。

Native Build ID（ABI/二进制）、Project Schema Version（数据兼容）、Compute Backend Version（可复现算法）分别治理；不因为更换运行时就默认项目不兼容，也不无条件允许跨版本混用。显式迁移、双版本回读、拒绝不兼容及回退。

### 3.2 Project Type 与第一方 Extension

- Standalone USD：直接打开合法 .usd/.usda/.usdc（按实际支持），查看、基本编辑和明确保存/另存。保留原 Prim、轴/单位、时间采样、相对路径及非目标 Layer；默认不转换、不创建 Git、不写入外部依赖。不确定能安全编辑时使用只读/另存/托管导入。
- Managed General USD Project：用户明确创建/接入，多 Stage/自由目录、入口 stage、工作层、计算结果、稳定版本、本地 Git、代码配方、可选 AGENTS.md。默认不需要 Film 元数据、不硬编码 /World/defaultPrim/固定轴单位帧率；自产实验可规定统一坐标约定，不把实验约定强加给外部场景。
- Film Project：只保留 provider 注册点，后续由 Film 扩展提供，缺失扩展时不假装业务可用。只读标准 USD 仍可单独打开。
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

扩展 host 负责 manifest、依赖、兼容、注册、启用/禁用和生命周期；Harness 仅管理 Agent/Skill/Tool 子集。UI 扩展走公开内部 Qt Host Adapter，在 GUI 主线程注册菜单、action、toolbar、dock、workspace；耗时工作由 IPC 执行。Capability Registry 与 Tool Registry 不混同，每个底层函数不自动向 Agent 暴露。Runtime/ServiceRegistry、Project Type、UI、Agent、Skill、Tool/Capability、Compute/Render Provider 为参考注册点。核心模块无 Film import，无普遍必填 shot 字段。保留历史研究测试而非无差别改名。

第一方扩展允许同一包贡献多类行为。示例：general_usd、modeling、materials、lighting、rendering、simulation；未来 film/hgr。采用单仓模块化与按产品选择装配，暂不强制拆仓。Beta 仅允许随产品分发的受信 allowlist，拒绝不兼容/未知扩展、重复 ID、依赖错误，允许要求重启生效。**不提供第三方插件市场、动态安装、热卸载或承诺稳定外部 SDK。** 先做真实 Diagnostics Extension 验证 UI、project provider、Tool、Skill 和 worker，而非只建空插件框架。

## 4. 物理模拟专项设计（Beta 必选）

目标：用户通过自然语言配置场景物理特性、发起计算、回看结果、调整再计算，场景不依赖真实 Agent 也可程序化复现。

| 能力 | 优先级 |
|---|---|
| 重力、刚体、碰撞、质量、摩擦、恢复系数、稳定摆放/堆叠 | P0 |
| 基础布料、与静态物体碰撞、重力悬垂 | P0 |
| 物理参数、初始状态、时步/时间单位、固定种子（适用时）、solver/version 证据 | P0 |
| 烘焙结果到可回读 USD 时间采样/独立缓存层与视口时间轴 | P0 |
| Agent 使用受控工具配置、启动、取消、检查、修改、审核发布 | P0（Phase 2） |
| 基础软体、简单关节/机械运动 | P1（尽量在 Phase 3 实验，不以车辆专业动力学为条件） |
| 流体、烟雾、复杂破碎、柔性接触、多求解器耦合、机器人训练、可微分学习 | 后续 |

Newton + Warp 主体为 Apache 2.0 开源候选，实际选定版本、CUDA/solver 依赖、许可和平台验证另做。CPU 可用不等于全部 GPU solver 有 CPU 等价；macOS/非 NVIDIA 的物理能力按实测能力声明，Linux RTX 3080 16GB 首验。不得未经批准升级驱动或安装系统依赖。

首期采用独立进程：
1. 从明确 Revision 读取并验证 USD Physics 属性、几何、单位、时间、碰撞层与 solver 参数；对 USD Physics 未定义的布料等参数使用显式版本化扩展配置，不伪称全部标准互通。
2. 构造 Newton Model/State；运行 Warp/solver，记录 CUDA/CPU、步长、误差、性能、内存和失败。
3. 输出独立 simulation artifact + manifest，先验证 finite、碰撞/穿透、约束、时间、物体路径及来源；计算过程中不改权威 Stage。
4. 通过通用事务发布 Bake Layer，重新打开/播放/回退；输入 Revision 改变后废弃或显式重算；缓存身份包含 solver/版本/设置/输入，不将不可确定的 GPU 运算宣称逐 bit 可复现。
5. 在旧沙发阶段对照真实布料下垂与既有程序生成方案。基础布料是必验，完整软包泡棉、织物微结构及长时真实老化不是本期必需；旧沙发可使用已经验收的程序化造型，不因一个复杂求解问题否定所有 DCC 能力。

## 5. 渲染器战略与选型

- HdStorm：保留原生交互视口与快速预览；不把 Storm 通过当作最终路径追踪验收。
- OVRTX：短期优先验证的候选，利用独立 C/Python SDK 读取 USD，验证物理实时/离线路径追踪及 MaterialX。现有版本为预发行且依赖 NVIDIA RTX；ovstage 是派生 runtime（若选定版本使用），不替代 USD Core。禁止假定 OVRTX 就是可直接加载至 OpenDCC 的 Hydra delegate。
- Cycles (Hydra)：长期优先正式候选。独立 Cycles 仓库（Apache 2.0 主体）可构建 Hydra Render Delegate；优先原版锁定源码、现有 OpenUSD 26.11.1 和依赖隔离构建，确认点/面、曲线、MaterialX/UsdShade、OptiX/CPU、AOV 等实际特性，不把 Blender 内置 Cycles 的所有能力视为 Hydra 端自动可用。
- 0.6R 先做短期 A/B，再选定一个正式后端；优先保持 Cycles 自主定制和跨平台潜力。若实测 OVRTX 对首版有明显优势、确切授权允许商业分发、用户接受 NVIDIA-only 限制，可经批准选其为 Beta 后端。若都失败，报告真实 blocker，用户决定修复/替代，不默默 fallback 或继续宣称高质量渲染已完成。未经批准不大改 Cycles 内核，不同时维护多正式后端。
- 评估 API、依赖、关键数据结构、稳定性、平台、启动时间、延迟、内存/VRAM、画质、可分发性和维护成本。必须在 Material SDK 范围冻结之前完成选择；候选不污染主原生 SDK。
- 同一自行生成的小型场景 suite：标准 Mesh、细分/已 bake 网格、曲线、实例、MaterialX Noise/基本 PBR/织物方向/粗糙/凹凸/透射、灯/相机/景深、时间采样；一致相机与颜色管理，固定分辨率/种子和合理采样，分别记录 shader 支持/损失与实际图像。不以跨引擎逐像素相同为门槛。
- 输出约定：版本化 RenderJob、场景 revision/hash、camera/timeCode、render settings、颜色配置、Beauty linear EXR 或可信可说明的输出、Depth/Normal/Object ID 等实测 AOV（空间/单位/语义说明），预览 PNG、日志、耗时/显存；HGR 后续可加运动向量、材质/遮罩等，不伪造缺失 pass。
- 许可、闭源分发、第三方依赖及平台必须按选定版本官方文本/真实包核实，最终商业政策另审。Quick prototype 不等于已取得分发权。

## 6. 阶段路线图及退出门槛

| 阶段 | 核心任务 | 退出门槛 |
|---|---|---|
| **0.5 OpenExec & Compute Architecture** | 冻结 0.4；独立 Exec 候选、真实自定义计算、依赖、缓存与失效；普通 Python/C++ 对照；一项真实专业库接入；标准 USD bake 与视口；独立查直接 Hydra 消费；更新产品边界 ADR | 可复现执行计数和数值、失效方向、缓存命中、负测、运行时隔离、无旧项目污染；形成 adoption/no-go 建议。OpenExec 不保证通过，需用户决定 |
| **0.6 DCC SDK Foundation & Generic Authoring** | 统一 typed SDK/Capability Registry、迁移历史 ID、项目/运行时/算法身份分离、通用受控生成 Layer 与发布、Project Type/Extension 最小合同、Render/Physics Job/Artifact 合同 | 非固定 Tile/Marker 场景可以安全计算及发布、冲突/回退/重开/视口；旧协议兼容复测。按 0.4/0.5 决策验证正式构建，合并 MaterialX/Exec 后单独全量回归；不提前做真 Harness |
| **0.6R Render Backend Selection** | OVRTX 小型隔离 probe、原版 Cycles Hydra 兼容构建及同场景 A/B；确定优先后端和材质支持矩阵 | 实际渲染图像/AOV、许可/依赖/平台/性能证据；用户确认选择单一正式后端或 blocker 处理方案 |
| **0.7 Geometry SDK** | 移植 portable 算法和适配成熟库：截面/轮廓/放样/扫掠/局部变形/法线/细分/接缝/UV/空间查询；必要 OpenDCC 复用 | 旧沙发关键数值合同、非沙发微型复用示例、退化/越界/单位/点序/拓扑负测、USD reopen，不依赖 bpy |
| **0.8 Material, Lighting & Camera SDK** | MaterialX/UsdShade、程序化纹理、UV、PBR/磨损及光照、相机、RenderSettings；针对 0.6R 选择 | 正式运行时与 Storm/目标渲染器真实节点/绑定/图像；swatch 数值及支持矩阵，明确降级和差异；不要求全节点编辑器 |
| **0.9a General USD Project & Asset** | Standalone USD / Managed General USD、自由目录/多入口、资产引用/复用、导入/移植、元数据边界 | 非 fixture 普通文件打开/保存或另存，非 /World、不同单位/轴、相对依赖与轮转；托管事务真实运行 |
| **0.9b Local Git & Version Management** | 用户项目 Git 初始化/接入、文件/代码/配置差异、checkpoint、回退与 USD revision/CAS 联动 | 本地可审查/恢复并刷新，保留 dirty/未跟踪文件，排除 secrets/cache；无自动远程上传；工程源码 Git 与用户项目 Git 分离 |
| **0.9c Physical Rendering Runtime** | 选定后端产品化适配、独立渲染任务、输出/取消/资源预算、必要 AOV 与色彩合同 | 真实同一 USD Stage 物理渲染，结果可检查与可复现、错误不污染场景。无 fallback 冒充成功 |
| **0.9d Newton + Warp Simulation Runtime** | 版本锁/CUDA CPU 实测、USD Physics、刚体/接触/布料、时间采样及缓存、独立 worker、受控 Bake | 自产坠落/堆叠/布料碰撞悬垂探针，数值误差和稳定性、时间轴播放/回读、取消/故障/过期结果拒绝、GPU 预算及跨平台 capability 声明 |
| **Phase 1 Old Sofa Revisited** | Codex 使用正式 SDK 从零构建旧沙发 2/3/4 人座与程序化材质、老化、纹理、光照、相机、物理渲染，本地 Git。增加简单布料真实模拟对照 | 冻结 Blender Lab 已批准 Gold Standard、数值几何及视觉差异有据、无 bpy/未经批准外部资产、维持手工 override；可重建/修改/回退/回读；独立非沙发能力复用；用户验收 |
| **2.1 Application Shell & Extension Host** | 独立 Profile、PySide6 Startup/默认工作区、OpenDCC 原生 Viewport/Timeline/Outliner、第一方 manifest/registries/生命周期、任务审查 UI | 实际 Diagnostics Extension 增加菜单/面板/Project Type/Tool/Skill/worker，禁用后 DCC 可独立运行。Mock/test client 即可；上游合并演练与最小必要 C++ bindings |
| **2.2 Harness & Agent Integration** | 复用 Strands/OpenHands 原型、DCC Assistant、Agents as Tools、通用 Modeling/Material/Physics Skills、独立 runtime、模型/凭据、任务事件、受控代码执行 | 真模型/真正 Agent 调用 SDK/Physics Tool、取消、故障恢复、权限与安全隔离、资源限制；UI 不被推理阻塞、插件发现与停用，密钥/发布层保护 |
| **2.3 AI Authoring & Review** | 自然语言创建/迭代、选区/场景上下文、独立工作副本、差异/图像审查、批准/拒绝/撤销与 Git checkpoint | 内置 Agent 独立完成至少一项未硬编码的新任务及沙发修改，能够明确调用模拟、合规发布，错误或拒绝不改变当前场景；无需 IDE/Codex、Film |
| **3.1 DCC Case 2 — Racing Car** | 原创赛车/产品造型、尺寸、组件、程序曲面、材质与渲染；基础刚体/关节实证（不要求专业动力学） | 资产可复用与局部编辑；自然语言任务、物理/几何/渲染证据，新增通用 SDK 而非写死 |
| **3.2 DCC Case 3 — Environment** | 原创室内外/街道场景、多资产、灯相机、引用/实例、基础动画、物体稳定摆放 | 普通项目，无 Film；场景组合、物理感知、可复用资产、实际高质量渲染和局部修改 |
| **3.3 Competitive Benchmark** | 冻结 SDK 用新任务盲测，DCC 与 Blender+bpy+Coding Agent 对照；Houdini/Maya/C4D 对标功能与任务（有授权实际环境才做实测） | 同任务/模型档位/输入约束/硬件，记录质量、用时、token、成本、成功率、失败、可控性和维护性。不用虚构百分比；说明无法测量项 |
| **Phase 4 Productization & Beta** | 安装/卸载、内置 runtime/allowlist、权限隔离、崩溃/恢复、升级/项目迁移、安全、许可、资源、可用性、示例和文档 | 干净机独立安装运行，不依赖 Codex/Film；核心创作/物理/渲染/审查/回退全链路；真实用户小规模测试前人工发布批准 |

阶段编号保持 0.0–0.4 原有历史；0.6R 为渲染选型独立子 Gate，0.9d 为物理模拟新增子阶段。Phase 0.5 不引入 OVRTX/Cycles/Newton/Warp 正式依赖，只定义边界和未来决策输入；Phase 0.6 不是全量扩展系统，Phase 2.1 才实装第一方插件 host。阶段之间必须等待用户验收；任何未验收例外需明确记录并批准。

## 7. Beta 产品范围及验收

| 优先级 | 能力 |
|---|---|
| P0 | USD 直接打开与基本编辑/保存、Managed General Project、视口、Outliner/属性/Transform、SDK 程序化几何、MaterialX/PBR、光照/相机、单一可用实际物理渲染、资产引用/复用、本地 Git、审查回退、真实 Strands+OpenHands、第一方扩展、独立代码执行安全、刚体/重力/碰撞/基础布料及 USD bake、Agent 调用物理模拟 |
| P1 | 基础软体/简单关节、基础动画、增强资产管理、进一步几何和材质工具；不阻塞验收已明确的 P0 |
| Beta 后 | 完整 Film、HGR 产品化、复杂角色/面部/骨骼、流体/烟雾/复杂 VFX、专业车辆/机器人模拟、完整节点/雕刻/绘画、第三方插件生态 |

实际竞争差距：Hitchcock **不是** 成熟 Blender/Maya/Houdini/Cinema 4D 的完整替代；综合工具、精细手工建模/雕刻/重拓扑、角色/面部、动画系统、复杂模拟、第三方生态及长期生产验证有明显差距。Houdini 程序化/物理/Solaris、Blender 综合 SDK 与 Cycles、Maya 角色动画、Cinema 4D 设计/运动图形是对标参照。差异化目标是可审查的 Agent 驱动通用资产与场景创作、原生 USD 持久状态、真实物理验证、可复用 SDK 和 Git 历史；不宣称已经超越，不凭主观打分给出功能覆盖百分比。

Beta Gate：无 Film 的真实独立安装；普通 USD/托管项目可安全往返；用户只用 GUI+自然语言能完成新对象创建及多轮局部编辑；输出真实高质量物理渲染；Agent 可执行刚体/布料基础实验且回读可检查；未批准/失败无项目污染；支持拒绝、撤销、回退、重开与恢复；SDK 测试、盲测、成本/资源/稳定性、许可证与安全证据均达到约定等级。首发 Linux 优先、Windows 独立验证、macOS 根据 OpenDCC/renderer/solver 实测可行性决定，不承诺未测试平台或非 NVIDIA 的相同能力。

## 8. 研发证据及治理

- 每阶段先审计实际仓库、读 AGENTS.md、前阶段报告/锁/任务状态；保留历史和失败日志。只对已验收的交付选择性提交/tag，不混入其他改动；禁止未经授权 push、破坏性 reset/clean 或移动已有 tag。
- 可复现命令、环境/身份、校验和、退出码、数值表、负测、必要实际截图/渲染、限制和用户决定；大型构建、缓存和密钥不入 Git。阶段状态 PASS/FAIL/BLOCKED/NOT_RUN/PARTIAL 明确。
- Capability ID、单位/坐标/类型、后端支持、版本、错误、副作用和资源预算；历史 Blender tested 状态不冒充 OpenUSD READY。SDK 不 import 案例、UI 或 Film，至少一项非原案例复用验证。
- 原生依赖锁/ABI、候选构建身份、项目 schema、算法版本、许可审计分开记录。上游 OpenDCC subtree 合并能力保留，特殊 C++ 改动只针对实测 Binding 缺口。
- 本文件是新独立路线图，给 Codex 时需按当前实际仓库历史文档安全更新后续规划（保留历史记录与他人改动），不是批准覆盖现有 ROADMAP.md 或替换旧验收报告。

参考资料/依据：
- 项目：reports/PHASE_0_3_REPORT.md、reports/PHASE_0_4_REPORT.md、docs/architecture/UNIFIED_USD_CORE.md、COMPUTE_CANDIDATE.md、docs/sdk/COMPUTE_DECISIONS.md、旧 HITCHCOCK_DCC_PRODUCT_ROADMAP_V0_2.md。
- Newton 官方文档：https://newton-physics.github.io/newton/stable/；Warp：https://nvidia.github.io/warp/。
- OVRTX：https://nvidia-omniverse.github.io/ovrtx/；Cycles：https://github.com/blender/cycles 和 BUILDING.md。以上仅为选型研究输入，具体版本和实际许可须在专项重新核验。
