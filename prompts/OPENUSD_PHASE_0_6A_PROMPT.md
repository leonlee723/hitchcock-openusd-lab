# Hitchcock — Phase 0.6A
## Physical AI Architecture & Backend Assessment
### AI-Native World Authoring Platform / Physical Authoring Research

版本：v1.0 | 日期：2026-12-26 | 执行者：Codex  
适用仓库：`hitchcock-openusd-lab`  
配套规划：`ROAD_MAP_V0_5.md`（v0.5，2026-12-25）  
首验平台：现有 Ubuntu Linux x86_64 / RTX 3080 Laptop 16GB（实际硬件、驱动和环境以本次探针为准）

**这是一个真实研发、编译、运行及选型实验，不是单纯的技术调研报告。** 必须以源码、锁定的实际组件、独立运行时、确定性实验、物理数值对照、真实 OpenUSD 资产和视口证据验证关键路线。不得用 Mock、自制假物理引擎、静态截图、上游宣传或未经验证的 API 代替实验。允许在有证据的情况下得出 Limited、Defer 或 No-go 的结论；阶段研究完成不等于产品已经集成。

本 Prompt 以 v0.5 优先级为准。Phase 0.6A 不等于 Phase 0.6R（实际正式渲染器评测）、0.6B（World SDK 基础设计/通用 Authoring）或 0.9d–f（Physical AI 产品化）。完成本阶段后停止，等待用户验收和后端选型决定。

---

# 1. 产品目标、研究问题及范围

## 1.1 最新产品定位

Hitchcock 的长期定位从单一 AI-Native DCC 扩展为 **AI-Native World Authoring Platform**：世界具备显式、持久、可编辑、可计算、可验证的状态，AI 能构建、理解、修改和操作世界，但不拥有唯一世界状态。

DCC Studio 是第一个独立应用（Application Profile）。未来 Film Studio、Robotics Lab、Physics Lab、Agent World、Generative Renderer 是平行的应用/扩展/研究候选，不设固定实施顺序；当前不建设这些产品。已验收的代码、仓库名、包名、API 不因战略定位而无意义重命名。保持核心 DCC/World 服务不依赖 Film/Sequence/Shot/剧本等领域类型。

产品不是复制 Blender/Maya/Houdini 的全部功能或 Isaac Sim 的机器人训练全流程。原生 OpenUSD 项目及适配能力为与其他 DCC 协同的接口基础；专业雕刻、精细艺术创作等可在未来通过明确的资产输入/输出工作流协同。本阶段不接入 Blender/bpy/MCP，不做 blend/USD 双向同步，不引入外部资产；保留可移植标准 USD 及来源、轴、单位、对象身份和转换损失作为未来 provider 边界。

**AI Physical Authoring 是一个一级产品能力，而不仅是执行 `simulation.step()`：**

```text
已有独立可编辑 USD 对象 / 程序化 Geometry
  -> 检查结构、尺寸、语义、已有物理属性、缺失项
  -> 候选物理参数、碰撞代理及来源证据
  -> 真实求解与验证
  -> 诊断、有限修正或要求人工确认
  -> 审批、独立结果层、验证报告、版本发布/回退
```

当前只使用 Codex 编写、执行可确定性重放的研发程序，验证未来 Agent 可以复用的算法及数据合同。Phase 1 旧沙发验收之后，Phase 2 才建设真实 Strands Harness 和 OpenHands Coding Agent。本阶段无真实 LLM/生成模型调用，不能声称实现了真实 AI Agent。

## 1.2 需要回答的决策问题

1. 在本机可维护的依赖和许可证条件下，Genesis World + Quadrants、Newton + Warp 各自能否独立安装、构建和实际运行？哪些设备、求解器、传感器实际通过？哪一个优先成为正式物理后端候选？
2. Quadrants 是否适合独立的高性能几何/数值计算 Worker？相比普通 C++/NumPy 与 Warp，有何有效计算优势、JIT 与复制开销？不是用单个性能数字决定整个架构。
3. 两个物理引擎能否消费同一版本的标准 OpenUSD 物理输入？哪些字段直接导入，哪些需要显式 adapter，哪些不可表达？是否能保持单位、质量、对象身份、碰撞体、物理材料及关节语义？
4. 如何利用现有 OpenExec Limited 候选组织纯值计算和依赖更新，与 Quadrants、Genesis World 组合？直接 native callback 是否有真实稳定接口、线程和生命周期保证？不能预设直接集成必须成功。
5. 物理引擎动态状态怎样映射至原版 OpenDCC/HdStorm、标准 USD 持久化结果和后续 Cycles Hydra？区分文件交接、时间轴播放、持续状态更新、直接渲染和 GPU 共享。
6. 是否存在无需模型、无需专用生成资产、可追踪、可验证的最小 Physical Authoring 纵向路径？如何区分测量、用户指定、推导、估计和未知？如何保护用户真实值、拒绝错误/过期提案？
7. 当前分进程、ABI、IPC、资源治理及原生 SDK 锁能否维持？GPU 物理任务是否与现有 GUI 基线共存并可取消？有哪些需要 0.6R、0.6B 或 0.9 专项进一步处理的明确阻塞？

## 1.3 实验范围及优先级

| 层级 | 本阶段要求 |
|---|---|
| P0 路线 | 真实 CPU/GPU 计算小核、刚体/碰撞/接触/物理材料和最小状态观察/受控动作、标准 USD 导入/输出、最小物理属性提案+来源+验证+修正、离线回读/视口、失败保护与候选选型 |
| P1/P2 研究探针 | 简单关节与驱动、cloth/soft body、RGB/depth、contact/ray/IMU、简化确定性控制器；尽力按真实支持范围运行，非 P0 发布强制前提 |
| 后续 0.6R | 原版 Cycles Hydra 实际构建、实际图像/AOV、Genesis/Quadrants/OpenExec 结果的渲染互操作及 GPU 并行；本阶段准备同一 fixture 与证据 |
| 后续 0.6B | 依据实证冻结 World SDK、通用 Authoring、Capability Registry、项目/算法/构建身份、Provider/Contract；不在 0.6A 全量实现 |
| 后续 0.9d–f | 单一选定后端产品化，物理提案、Runtime State、Observation/Action、持续视口同步、完整可审查验证流程 |
| Phase 1 / 2 | 旧沙发重建及基础物理化；其后真实 Agent/Harness、Application Profile 和第一方扩展 |

P0 表示 Beta 的必需路线，0.6A 只验证其研究可行性，不是已实现正式 Beta。P1/P2 不能全部因缺硬件/接口而伪造 PASS；也不能仅因一个进阶 solver 未通过就否决可以满足 P0 的后端。

## 1.4 严格不做

- 不改换正式 OpenUSD/OpenDCC/Qt/PySide6/CPython/TBB/CUDA/驱动/MaterialX/OpenExec 锁，不改变现有已冻结 SDK/发行包；不将 Exec 和 MaterialX 独立候选直接合并。
- Genesis World、Quadrants、Newton、Warp 只在隔离研究环境中引入；不在主 `pyproject.toml`、正式 runtime manifest、正式 SDK、主打包流程全量接入，不强制将两套物理引擎都产品化。
- 不开发自有通用物理引擎、复杂 GPU scene database、长期服务集群、分布式 scheduler、全量 USD Schema、专用 Hydra SceneIndex 插件、真实 Extension Host、真实通用 Capability Registry 或 Agent Tool 系统。
- 不构建完整 Cycles/OVRTX 或深度改造 Cycles，除非用户单独授权提前做本阶段的有限探针；不把未构建的 Cycles 计为通过。0.6R 是正式渲染候选比较专项。
- 不接入 Omniverse/Isaac/ROS2/Gym 全套、真实 robot、VLA/RL、大规模训练、LLM、Atlas/Nyx 以外的任意模型权重或外部生成服务；不运行真实机器人的执行器。
- 不制作完整旧沙发、赛车、人物、整间厨房或 Film 项目。本期仅使用自行生成的微型 primitive/mesh fixture，不下载机器人 URDF/MJCF 模型、纹理、HDRI 或资产集。
- 不安装系统包、使用 sudo、升级驱动、改变全局 Python/CUDA、盲目占满显存/磁盘、接受未明确许可或外传项目数据。普通代码依赖按仓库第三方流程锁定；网络、系统变更、大型构建/下载或许可问题需要用户授权时先请求。授权缺失时记录 BLOCKED 并继续其他独立可行项。
- 不根据 API 的名字/文档声明直接记 PASS，不借其余后端的测试掩盖失败，不偷偷 fallback 到 CPU 或替换 solver/renderer，不更改物理参数以迎合数值结果，不放宽验收断言/随意延长超时。
- 不混入用户已有代码，禁止 git reset --hard、clean、覆盖 tag、无授权 push、批量 add .；不删除失败日志，不把大型构建、缓存和密钥写入 Git。

---

# 2. Task A01 — 进场核对、Phase 0.5 基线保护及选择性冻结

## 2.1 读取真实项目与证据

本机已知源码仓库：`/home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab`。实际执行以 Git 根目录、AGENTS.md、用户当前工作区为准；文档文件夹并非源码仓库。进入错误仓库、前阶段证据缺失或基线冲突时停下说明。

先阅读并盘点（路径以实际存在为准，不制造同名替代品）：

- `AGENTS.md`、README、ROADMAP、ARCHITECTURE、RUNTIME_MANAGEMENT、COMMUNICATION_PROTOCOL、INTEGRATION_GUIDE、THIRD_PARTY、CODING_LAB 等；另外读取用户提供的 `ROAD_MAP_V0_5.md`。若仓库旧文档仍有 Film 或旧任务优先级，将 v0.5 和本 Prompt 作为本阶段最新研发范围，保留历史记录，不全局改写。若 v0.5 不在仓库，使用本 Prompt 的完整范围并记录。
- `reports/PHASE_0_3_REPORT.md`、`reports/PHASE_0_4_REPORT.md`、`reports/PHASE_0_5_REPORT.md`。
- `reports/phase-0-5/delivery`、`checksums.sha256`、`local-files.json`、`freeze.json`、`gates`、`source.sha256`、`candidate.lock.json`（若位于实验目录查实际路径）、`checked.jsonl`、`failures.log`、`bench.json`、`gui.json`、`regression/`，原 Phase 0.4 timeout/失败证据。
- `docs/architecture/UNIFIED_USD_CORE.md`、`COMPUTE_ARCHITECTURE.md`、`COMPUTE_CANDIDATE.md`、`UNIFIED_OPENUSD_SDK.md`、`docs/decisions/phase05-dcc-platform-boundary.md`、`docs/learning_notes/phase-0-5-openexec.md`、既有 capability map/compute decisions。
- `experiments/compute05/README.md`、候选 lock、graph.cpp/plugin.cpp、kernel.cpp、fixture.h、stage.py、普通 C++ 和 Python 对照、bridge/transfer/mesh、viewport/coexist/probes/recheck 脚本、`tests/test_compute05.py`。查明真实 OpenExec 注册、长生命周期、请求和实际 instrumentation 的运行方式。
- 正式 Native SDK、构建/发行/runtime/IPC/SDK identity、原项目 revision/closure/CAS、工作层及 OpenDCC 的读写限制；审计能直接复用的源代码，不重造 Stage/GUI 管理。

以下均为**既往核验值**，不能当作本次新实验：

| 项目 | 历史基线 |
|---|---|
| Git | 已知分支 integration/opendcc-phase0；phase-0.4 commit 6eb427b2fbcf0ccdcffcd41194fea6b8be64419f；tree b5aced86a14bca7dd7b75f00fe621299dd6521f0；annotated tag phase-0.4。最后只读检查时 HEAD 在 0.4，未见 phase-0.5 tag；重新核对 |
| OpenUSD | v26.11.1，source pin 96c1989167d2aaab5bd34627f32a321a6b79866b |
| 正式 SDK | usd-v26.11.1-ec284aa60e6c60ce，EXEC/MX 均 OFF；Clang14/C++17/libstdc++ ABI=1，CPython 3.12.16、Qt/PySide6/Shiboken 6.8.3；TBB/OSD 实际 lock |
| OpenExec research SDK | research-exec-v26.11.1-9923c78fa0f0d7af，EXEC ON / MX OFF；两个局部兼容修复，独立实验根 .lab/compute05；实际库路径由 lock 确认 |
| Phase 0.5 | 研究 Gate 16/16；178 全部回归、7 项实际上游测试；109 交付摘要及 595 本地证据文件已审核匹配；未重跑本次数据 |
| OpenExec 限制 | Limited。真实局部计算/cache/失效与标准 bake 通过；实际定制 Mesh 直接 Hydra 消费 BLOCKED，产品 host 直接路径 BLOCKED；正式 SDK 未替换；ExecUsd Python 请求路径缺口，直接 C++ 注册/请求已实测；不假设联编 MaterialX 可用 |
| Phase 0.4 | Eigen 3.4.0、libigl 2.5.0（以锁和许可证为准）、OpenSubdiv 3.6.1、Embree 3.13.5 有研究证据；MaterialX 1.39.5 独立候选，不等同正式产品实现 |
| 现有 GUI/项目 | 0.3/0.4 受控 Tile/Marker 纵向流程，不代表任意资产通用发布。0.5 C52 CPU 并行压力复测通过但原超时根因未明，不代表 GPU sim/render 并行证据 |

## 2.2 基线核对与冻结策略

1. 记录 Git 根、HEAD/branch/tree、tags、index、`git status --short`、未提交修改及归属。不要展示密钥、完整无关用户文件。
2. 校验 Phase 0.5 delivery 中的受控路径、SHA-256；逐项核对 local-files.json 的大小及摘要（实际条目数可能变化，以冻结清单为准）。对 Phase 0.4/0.3 原生/发行及历史项目按现有清单只读复核。候选环境不可重建到原历史路径覆盖证据。
3. 如 phase-0.5 已正式冻结，校验 tag 是用户认可的正确 commit/tree 以及声明的交付，而非只看名称。若未冻结，**先询问用户是否批准仅选择性提交 Phase 0.5 已审核交付并打 annotated tag phase-0.5**。只有明确获准后才执行；提交前用现有清单白名单、核对 index 与用户改动，既有 staged 内容不能纳入；不得提交 .lab/ 大文件、其他旧项目修改或 Roadmap 草案等无关内容。若无授权或归属不清，记录只读冻结及 PENDING_APPROVAL，保留现存工作，其他无依赖的独立研究可继续；不要凭本 Prompt 擅自提交。若完整性不匹配不能继续使用污染证据，报告 blocker。
4. 新实验只在独立目录、新任务 scope、临时项目副本中运行。保存进场摘要、版本与 dirty state；退出做相同核验，证明没有破坏之前的内容。
5. Phase 0.6A 自身只交付用户审查，不自动 commit/tag/push。

A01 通过必须有实际日志/摘要。Git 未获授权时准确标记冻结子项待批准，不是已经完成正式冻结。

---

# 3. Task A02 — 源码/依赖/平台能力审计与隔离研究 Runtime

## 3.1 先验证版本、源码、许可证，再选择候选组合

依据用户规划：

- 第一优先评测 **Genesis World + Quadrants**。
- 同等可对照的 **Newton + NVIDIA Warp**。
- 现有 OpenExec 为 Limited，不因评测自动启用。
- Cycles Hydra 为优先正式 DCC renderer 候选，OVRTX 可选对照； Nyx/Rasterizer 是 Genesis 感知渲染候选。

必须阅读锁定版本的官方仓库 tag/commit、README、pyproject.toml、实际 Python/C++ API、文档、tests、build scripts、license 文件和相关发行记录，至少确认：

| 研究对象 | 具体调查 |
|---|---|
| Genesis World | 实际包名/模块导入，依赖 Quadrants 的版本区间；CPU/CUDA/Metal/ROCm 后端选择；scene/model/step/state/动作/传感器、USD 输入/关节/质量/材料/碰撞/单位语义；Rigid/cloth/soft 等实际求解器和限制；headless/render API |
| Quadrants | 当前一组真实版本及维护状态；源自 Taichi 但非等价，验证 C-API/AOT、native Runtime/embedding、NumPy/Torch tensor、JIT、设备 context、同步、线程和可重用 ABI 的真实接口。v0.5 记录上游 README 移除 C-API/AOT，必须重新核实锁定版，不能假定 Taichi 老接口仍存在 |
| Newton | 版本 pin、ModelBuilder/Model/State/solver 的实际 API、USD 及扩展 Schema 入口、CPU/GPU/solver 支持、碰撞/关节、力及状态、软体/cloth/传感器可用性 |
| Warp | pin、Python/CPU/CUDA wheel 和驱动约束、JIT cache、tensor/device/同步、CPU/不同 GPU/OS 的官方支持与实际限制 |
| OpenUSD/Exec | 正式 SDK 与独立候选身份，实际 UsdPhysics、UsdSemantics、UsdValidation 可用性；已有纯值计算请求接口与 artifact 路径 |
| Render 候选 | Cycles 独立仓库 Hydra 构建条件、USD/MaterialX/编译/OptiX/AOV 依赖；Genesis Nyx、Rasterizer 的实际可用性。0.6A 不提前正式构建 renderer |

官方起点（仍需锁定版本核对，不能将最新网页语义当作已安装版本）：

- Genesis World: https://github.com/Genesis-Embodied-AI/genesis-world
- Genesis World 文档：https://genesis-world.readthedocs.io/
- Quadrants: https://github.com/Genesis-Embodied-AI/quadrants
- Quadrants 文档：https://genesis-embodied-ai.github.io/quadrants/
- Newton: https://github.com/newton-physics/newton
- Warp: https://github.com/NVIDIA/warp ，https://nvidia.github.io/warp/
- OpenUSD: https://github.com/PixarAnimationStudios/OpenUSD
- Cycles: https://github.com/blender/cycles ，对应版本 BUILDING.md
- SimReady 参考：https://docs.omniverse.nvidia.com/simready/latest/ 。只借鉴 Profile/requirements/validation，不声称官方 conformance。

记录每个候选的 release/commit、源码/归档哈希、官方 URL 与访问日期、wheel 或源码构建、依赖、Python/编译器/CUDA 要求、许可证原文路径及第三方许可证/可分发性风险。不作无证据的最终商业许可保证；无法取得源码或锁不兼容，保留实际失败。不要拿历史 Taichi/Genesis 论文或另一 Newton 版本替代当前实现。从已有官方/仓库 API 解释至少一个新接口写进学习笔记，并通过最小可执行探针确认。

## 3.2 环境拓扑与身份

参考仓库现有 managed Python/uv 和 CMake/Ninja 的规范，按真实冲突分开：

```text
正式 Studio / Native SDK（只读保留）
  + Phase 0.5 Exec C++ 独立 research SDK（只读复用）
  + 0.6A coordinator / fixture generator：正式 pxr，普通 Python/NumPy
  + Genesis + Quadrants candidate worker（独立 uv env）
  + Newton + Warp candidate worker（独立 uv env）
  + 每候选独立 wheel/build/JIT cache/artifact/run 根目录
```

建议实际使用 `.lab/physical06a/` 下隔离环境、source、cache、build、runs。只在小型实验源码、文档和轻量证据目录写入 tracked 文件，不搬运全部上游代码到 Git。uv lock/hash 和解释器身份可复现；C++ 原生构建独立前缀、不可由 uv 假装解决 ABI。遵守当前仓库的第三方登记流程；若采用 wheel，不必无谓从源码重编，但必须验证使用的真实版本/文件和载入路径。

特别注意：

- 若 simulator 依赖自己的 `pxr` / `usd-core` 或 CUDA/PyTorch，与正式 USD 26.11.1 ABI 不同，放在独立进程并明确其支持的文件语义；不得同一进程混装/覆盖 `PYTHONPATH` 或 `LD_LIBRARY_PATH` 让“导入通过”。所有 USD 输入输出由正式 pxr 做独立审查。记录解释器/模块路径、native lib 路径、环境差异、实际运行 device。
- CPU 与 CUDA 分别显式指定；确认不是 GPU 自动 fallback。GPU 实测记录 CUDA 设备标识/能力、真实 kernel/solver 执行的设备证据，必要时结合引擎 runtime diagnostics、张量设备、profiler/驱动统计。仅 nvidia-smi 有显存占用不证明执行了计算。
- 机器平台、CPU/内存/GPU/VRAM/驱动/工具链、系统版本、磁盘空间、JIT/安装体积、冷启动/退出清理测量。先测可用 VRAM，保留 GUI/系统安全余量；设任务预算/超时，逐个后端执行重任务。用户批准前不改变 driver、系统 CUDA 或硬件。
- Linux x86_64/RTX 首验。Windows、Apple Silicon Metal、AMD ROCm/Vulkan、Intel Mac 等不在本机的支持状况分为 UPSTREAM_DECLARED 与 NOT_RUN；不能把 Quadrants 后端声明推断为 Genesis 全求解器可运行，更不能把 Apple Silicon 的支持推断为用户旧 Intel Mac 的支持。
- 在报告中为每候选分别列 `documented`（官方描述）、`installed_verified`、`executed_verified`、`unsupported/blocked/not_run`，注明 backend/solver/device。不得仅按依赖安装或 import 完成打 PASS。
- 主动设合理时间、磁盘和资源预算。大编译、依赖冲突或许可需要扩大范围时暂停该项并请用户批准；可继续不受影响项。保存 stdout/stderr 和失败命令。

A02 最低有真实 candidate 环境和最小 smoke run（至少能实际计算/step 的候选才进入实测矩阵）；若某候选无法启动，保留可诊断失败及后续修复计划，而不是用其他候选代替其结果。

---

# 4. Task A03 — Quadrants / Warp / 普通执行器数值小核

从 CPU 可靠小规模实验开始，再加实际 CUDA。由同一无外部资产的数字 fixture 生成器构造 float arrays、输入参数、seed、单位及变换。选少量可解释、能够传入实际 OpenExec/物理 fixture 的纯值函数，不开发几何 SDK：

1. 一项点变换/批量顶点变形（例如已知旋转、平移和有界位移，输出相同 topology/points；可用于 A08 及 A10）。
2. 一项可解释的空间属性/FK/点距离（如已知小链的变换或点到基准距离）。如资源有限先确保第一核，其余标清范围。

使用实际 `@kernel` 等锁定版本正确接口实现 Quadrants 和 Warp，普通 C++ 同算法 + 独立 NumPy/手工小样本 oracle。不能通过在 NumPy 计算后包装 tensor 假装 GPU kernel。已有几何库继续使用，不重写 Far/libigl/Embree。核仅对声明输入求值，不改 USD、仿真上下文或依赖未记录全局状态。

### 4.1 正确性

- 小型手算输入（含原点、非零、正负坐标、可追溯变换），固定 seed 的中/大数组（从 10^2/10^4/10^6 量级起，按实际显存预算缩放并记录），边界/空数组（合同规定是否允许）、非法 shape/dtype、NaN/Inf、非连续数组的接受/拒绝或显式复制。
- 数值检查不只 checksum：全量 shape/dtype、finite、最大绝对/相对误差、RMS/必要分位；使用符合算法与精度的先验容差、近零绝对容差，明确 FP32/FP64 支持及显式配置。参考计算与被测实现不得复制同一个错误逻辑；手工 oracle 对部分输出真正独立。
- CPU/CUDA 两套显式运行各组合。不支持 FP64/某后端则明确；禁止静默降精度或伪标 GPU。

### 4.2 性能

- 分离新进程启动、JIT 编译冷启动（明确是全新指定 cache 还是进程冷启动）、输入复制/H2D、kernel、GPU 完成等待/sync、结果 D2H、序列化及总 wall time；热循环复用实际已编译 kernel。保留相同输入与设备的数据，记录残留缓存和运行时取样机制。
- 推荐每种有效规模/路径三次独立冷启动，热运行预热后至少十次；不足记录实际次数与原因。输出 median/p50、p95、最小/最大或 raw samples、RSS/VRAM 峰及单位、环境。小样本的 p95 只能作为描述，禁止宣称统计显著；计时工具要实际等待 GPU 完成。
- 分离 end-to-end 和 compute-only；以相同精度/设备/输入/输出及是否传输对照。不同算法实现、库版本与优化级别差异单列。不可将 JIT 编译缓存命中当作 OpenExec 数值结果缓存。
- CUDA 任务串行、资源有界；进程退出后是否释放显存可测。报告何种粒度 GPU 值得采用、哪些小核依然适合原有 C++/NumPy。

A03 交付实际源码、输入、两个候选及 CPU/GPU 的分项状态、全数组误差及 raw timing；不能仅跑官方 benchmark 或展示 import。

---

# 5. Task A04 — 标准 USD 物理场景及最小 Physical Authoring fixture

本任务核心：在正式 pxr SDK 中构造可移植、真实可编辑的标准 USD，消除“一开始在仿真引擎硬编码场景，再导出文件”的倒置。

## 5.1 建立程序化 fixture 与字段字典

使用本仓库原 USD Core/pxr 读取和写入能力，制作小型 Stage，固定无外部贴图/资源的简单材质、相机、灯光，使用独立对象（不是单个合并网格）：

- 地面/固定支撑、两个动态 cuboid/box、额外可选简单 hinged link（P1 关节试探）；明确视觉 Mesh/Xform 与物理碰撞 shape/proxy、静态/动态、质量/惯量/质心、物理材料与摩擦/恢复系数。选择物理引擎共同支持的最小形状作为 P0；不得硬编码只适配某一私有 Schema。
- A 版 Y-up、metersPerUnit=1、合适 kilogramsPerUnit、timeCodesPerSecond；B 版 Z-up、metersPerUnit=0.01 或其他明确非米单位，**构造物理意义等价的场景**。初始世界姿态、长度/质量/惯量、重力、力和速度、joint axis/limits、时间转换经独立 oracle 复核。角度约定、质心/inertia 的 frame、质量单位等按版本官方规范验证，不靠名称猜测。
- 至少一个分层/相对引用或非固定 `/World` 路径的小用例（若确有能力，另测缺 defaultPrim 等）；可区分原 asset layer 和实例/场景 layer 的 edit target。不要在本期编写完整 resolver/通用项目扫描。
- 首选 UsdGeom、UsdPhysics（Scene、RigidBodyAPI、CollisionAPI、MassAPI、MaterialAPI、MeshCollisionAPI、Joint/Drive 等实际存在/API 枚举）、UsdShade、UsdSemantics.LabelsAPI 实际锁定版能力。物理材料与视觉材质独立，不从颜色/roughness 自动推出摩擦。
- 检查 composed Stage 中的属性、schema、单位、API 应用、关系/绑定、prim 路径、默认值/未 authored 区别；`usdchecker`、现有 validation 工具 + 专项断言。Schema 通过不等同于物理正确。
- 导入前生成一份 canonical typed scene projection，包含源 revision/closure/digest、对象标识映射、frame、SI 值、显式/默认/未知字段、视觉/碰撞几何、物理 profile/用途。它是派生快照而非第二个持久化 World DB；源 USD 始终为权威持久数据。

## 5.2 双后端导入与字段交叉检查

优先尝试锁定版本真实 USD importer。直接导入与显式 mapping adapter 分开记：

| 字段 | USD authored/composed | canonical SI | Genesis 实际 consumed | Newton 实际 consumed | 状态、损失、依据 |
|---|---|---|---|---|---|
| object identity/path、type、dynamic/static | | | | | |
| transform/scale/axis、metersPerUnit、mass units、time | | | | | |
| visual Mesh / collision shape / approximation | | | | | |
| mass/density/COM/inertia/frame | | | | | |
| gravity、friction、restitution/物理材质 | | | | | |
| joint/limits/drive（条件项） | | | | | |

实际读取构建后的 model 参数和状态（如有公开 getter）；若某字段不可读，使用独立行为验证并注明局限或 BLOCKED；不能把调用前传入变量当作已消费。明确 importer 的忽略/私有扩展/转换行为。若原生 importer 缺口，允许从正式 USD 的实际 composed 值通过 typed artifact 进入真实物理 API，adapter 中明确每项转换、报错/拒绝/不支持；不得在引擎脚本中偷偷写另一套常量场景。按源对象到 model entity/index 的映射核查，避免重复 visual/collider、重复质量、位置/轴/单位错用。

A/B 等价 fixture 在可支持字段上同一后端分别读取，至少复核 canonical 及动态行为的物理等价（A05）；直接 USD 路径不支持要区分 `DIRECT_IMPORT_BLOCKED` 和 `EXPLICIT_ADAPTER_PASS`。通过其中一个不意味着所有 USD 场景导入无损。

## 5.3 资产物理化：同一 fixture 的独立未完整版本

制作视觉几何一致的 `visual_only` 与 partially-authored 副本，移除指定物理字段而不改变原始视觉对象或已有真实字段。额外构造同外观两件已知不同质量的对象（例如合成标签 2 kg 与 6 kg；这是合成 ground truth，不是现实测量），再加入一个未知质量/未知尺度或不合格 collider 的负例。

实现仅供研究的确定性工作流（不用 Agent，不设计完整 Registry）：

1. `inspect`：读取实际对象、语义、visual bbox 或已知尺寸、composed 属性及 layer 来源；区分 missing / invalid / unknown / unsupported / authored default；没有尺度时不能仅用猜测默认值强行生成可发表物理资产。
2. `propose`：可使用已知尺寸与明确材料密度假设计算示例质量或提供候选范围；质量和相对于真实世界的来源应分清。如尺寸/密度已给定，用相应体积/公式推导，明确实心假设、单位与几何限制，不假设复杂资产是真实均匀实体。至少从 Mesh 边界生成一种可审查的基础 box/sphere collider（验证 local/world transform、尺度、包覆/间隙及合理形状；只支持的形状/transform 范围显式列出）。
3. `evidence`：每个字段至少有 object id/source prim、source revision、property、单位、当前/建议值或范围、来源类型（authored/measured/derived/estimated/unknown）、方法/依赖、合成/测量标识、适用条件、artifact 引用、必要审批、验证指针。不要虚构百分比置信度。现有用户指定/可信测量值要保留，若冲突给修订建议，需专门批准才能改。
4. `preview patch`：输出一个可检查的候选物理层或 patch 及独立 JSON manifest；只写实验工作副本、不给原视觉层写意见；显式 list field changes、冲突与未知。如果原数据缺省值在 USD composition 中有效，不把 schema fallback 当作真实测量。先审核再试验，并允许只在 disposable test snapshot 运行明确标识的假设；不等于批准发布。
5. `validate/repair`：V1 Schema/结构/单位/质量/shape、A05 真实物理行为，生成失败诊断。至少一个故意错误（负质量、明显初始重叠、错误尺寸 proxy，任选支持且可测）应被拒绝或可诊断；修复建议应限制在预授权字段，保留原值、理由、改变前后报告。不可辨识真实物理参数时停在 UNKNOWN/REVIEW_REQUIRED。
6. `review`：本阶段只用明确 test decision 模拟人工审批或由操作者在实验副本显式确认（不冒充实际用户批准），审批绑定 source revision 和 patch digest。验证拒绝、过期基线、错误/unknown 未确认、修改 digest 不能产生已批准产物。完整通用 CAS/发布服务在 0.6B/0.9，当前只验证局部候选合同/既有受控流程能力，不为通过实验修改正式受控 authoring 权限。
7. `persist`：将同意的测试结果写到独立明确命名的标准 USD physics layer + 证据 manifest，复合后读回。保留源视觉层摘要、未目标字段与独立对象，关闭测试进程后用正式 USD 环境重新打开并运行实际仿真。未知字段和来源信息不能因为转换到另一 backend 而悄悄消失。

**关键反例**：相同外观不意味着相同质量。合成已知质量必须保持不同；未知真实质量不能被唯一推断。A05/A07/A12 以相同自由空间的受控力/冲量验证不同质量响应，不能用自由落体的重力加速度证明质量不同。

A04 不是通用 Physical Authoring 产品；仅证明最小数据合同、标准 USD + 两后端适配及属性提案的方向，记清直接路径和显式适配路径各自状态。

---

# 6. Task A05 — Genesis 与 Newton 真实刚体物理 A/B

## 6.1 实验原则和对照集

使用 A04 typed projection/标准 USD 派生模型、相同 SI 物理描述、seed（若适用）、初始姿态、step、重力和预先记录的 solver settings。引擎特有接触、积分算法、迭代次数、substeps 与材料组合规则必须记录；不能随意调整成表面相同结果。按后端实际 capabilities 选择共同支持的最小可比模型，额外 feature 单列，不把一种 solver 与另一种完全不同 API 的结果假装严格等价。

先 CPU、再 CUDA（实际支持的 solver/device）；实际运行上游 solver，记录模型构建、step 调用、状态提取、device。每个子实验输出时间步和状态轨迹、输入来源及校验信息。复用一个小场景族，避免机器人复杂模型和高难度堆叠。

| 用例 | 预期检查 |
|---|---|
| F01 自由落体（未接触时段） | 已知起点与初速度，独立解析 position/velocity 与有限步长误差；重力方向、轴与单位；不是只看“物体掉了” |
| F02 与静态支撑碰撞/静止 | 接触时序、碰撞后最大允许穿透、末段速度/高度、合理反弹（若材料可比）、finite、无爆炸 |
| F03 小型堆叠或已知滑动 | 2–3 物体，稳定性与穿透/静止趋势；若使用滑动及摩擦对照，初始速度/法向支撑/有效摩擦条件明确，非严格理想摩擦模型差异说明 |
| F04 质量反例 | 两外观相同但合成已知质量不同，在无接触且外力/冲量明确（控制或排除重力成分）时验证 a=F/m 或 Δv=J/m 数值关系；独立 baseline 与真实 force/impulse API，不能直接写速度作为施力的成功证据 |
| F05 关节（P1 研究） | 简单 hinge/link 或 slider、轴、limits 和有界驱动；真实约束生效及状态，无接口/solver 则明示。不作为刚体 P0 选型硬阻塞 |
| F06 A/B 单位/轴 | A04 的两个等价 USD 输入得到转换后的等价轨迹/行为；同一测试区间比较，不把坐标不同误判 |

## 6.2 预先定义门槛

**运行正式比较前**将 fixture 哈希、动作/时间区间、容差与物理依据写入 versioned config。建议根据实际 dt、积分方式和 SI 尺度制定：

- 自由落体位置、速度误差结合 analytic reference 与所用离散积分误差（显式/半隐式一阶积分误差量级取决于 dt 与持续时间），不可要求任意 solver 逐位同值；至少有一档缩小 dt 的收敛或合理差异探针。
- 接触/堆叠按物体尺寸给出有限且有解释的穿透容差、末段速度阈值、时间窗及稳定性规则；接触阻尼/恢复系数等实际模型记录。
- 受力响应在隔离条件下按 dt/冲量的已知值给出绝对与相对容差；若 API 将 force 与 impulse 语义不同，先核实调用及积分是否生效。
- 每项 finite、shape、时间单调、对象映射稳定为强制正确性要求。单位错误和未应用引擎字段不能靠放宽容差通过。
- 如果先导实验发现配置不可用，保留原运行记录、原因及事先经说明的第二组测试 config，禁止事后只有重写门槛、丢掉原失败记录。GPU 非确定性按数值统计和容差说明，不承诺跨设备 bitwise deterministic。

建议每有效 CPU/GPU 路径至少三次固定输入重放（不足明确），同等 workload 记录初始构建/冷 JIT、step wall/CPU/GPU（如可测，必须 sync）、状态复制、实时因子、RSS/VRAM、停止与重置成本及失败。稳定性与数值正确优先于吞吐。禁止以 API 直接设定最终姿态模拟 solver step。

A05 输出 per-fixture、per-engine、solver、device 及重复数的状态矩阵、轨迹 CSV/JSON、数值汇总、实际输入 model 映射、失败日志及选择理由。只要存在真实 blocker，应停止该路径、报告，不以无模拟 fallback 冒充其 PASS。

---

# 7. Task A06 — 基础布料/软体研究探针（P2/P3）

按真实支持范围尽力开展，不扩展为完整软体工程。先完成 P0 路径。

- Cloth：自行生成粗分辨率规则网格（小尺寸、有限顶点），根据锁定版本的布料/粒子 solver 合同确定质量/刚度/阻尼/厚度、边界条件。可选固定端布片或覆在简单 box 上，真实重力下垂及静态碰撞，记录变形点/有限性、穿透趋势/约束、拓扑、初始与变形帧。对照无支撑/有支撑或固定端变化。
- Soft body：小方块/粗粒度体积网格（如实际 API 需要 tetra，从简单程序化几何生成；不下载资产），小型受控压缩/卸载（真实施力/约束），采样形变量、形变方向及恢复趋势。记录材料模型、参数单位、时间步、solver 耦合限制。不得把动画 mesh deformation 当成物理求解。
- 尽可能对同一几何/相近合理参数对照 Genesis/Newton，但不同 solver 真实模型未必可比，不能宣称统一材料精度。若只提供一种求解器/设备或无法完成，记录明确的 source/API/测试失败。
- 若存在可用形变，保留 A10 需要的顶点、拓扑、extent 和时间采样；若返回拓扑变化，标出不能按固定 topology 输出的限制。

布料/软体失败不得隐藏，亦不自动阻止满足 P0 的刚体后端。不上旧沙发材料模型，不做高精织物、流体、工业 FEM。必须区分 实际运行 PASS / PARTIAL / BLOCKED / NOT_RUN / 只读调查。

---

# 8. Task A07 — 最小 Observation / Action / Feedback（无 LLM）

目标：不要用“有 physics step”冒充 Physical AI；验证可观察、可受控、可反馈的状态最小闭环。

## 8.1 强制最小链路（P0 研究）

复用小动态体或简单可控装置：

```text
immutable source revision + verified model identity
  -> Simulation Session / monotonic integer step
  -> real state observation (pose, velocity, optional contact)
  -> bounded action (force / impulse / equivalent physically applied actuation)
  -> actual step and new state
  -> compare expected response / validation diagnosis
  -> direct deterministic test driver proposes bounded change or stops
```

- 用实际 solver 的 state/velocity/contact getter 或锁定接口输出真实值。不允许由预期轨迹生成传感器读数。记录 reference frame、物体 ID、shape/dtype、单位、source revision、run_id、step/time、observation valid flag。明确动作对象 ID、action type、frame/单位、大小/有效期、目标 step 和限制。
- 按 fixed dt 推进多步；将控制/观测/视口/记录时间与 sim clock 区别（运行 wall time 不等于 sim time；不要求实时）。控制任务由独立确定性测试驱动执行，禁止需要真实 LLM 才能步进。
- 至少一次真实受限动作和数值响应验证（可复用 F04），动作前后状态可证明；至少一次依据物理结果触发有界修改/重跑，如错误碰撞初态修正后重新 build、对已明示合法参数的对照重试（不修改合成 ground truth）；保留无动作对照。
- 测动作为非法对象、NaN、越界、过期或不匹配 source revision；明确拒绝/限幅策略，不能把拒绝默默当成功。验证正常 pause/stop/reset 或 backend 的等效能力；如 checkpoint 仅 pose 不是完整 solver 状态，明确不叫完整恢复。

## 8.2 感知、关节和控制进阶探针（P1/P2）

在明确支持、时间/显存许可下，优先简单可解释 micro-probe：

- contact/force、ray 距离、IMU 或实际 camera RGB/depth 中支持的类型。用自行生成的已知几何/相机姿态/距离，验证时间同步、frame、量纲、图像像素尺寸、depth 定义（视线距离或 z-depth）、是否有对象 ID/有效值；保存真实图、原始 tensor 和对照。
- 如果 Genesis 的原生 Rasterizer/Nyx 等确可安装使用，只做小分辨率单帧感知路径，不将其选成正式 DCC renderer，不下载外部权重/资产；Newton 传感器按锁定版真实能力，不假设完整支持。
- 若真实关节驱动可行，简单 PID 或状态机（例如目标角度/有界动作、预先阈值、限幅、停止条件）测试有反馈/无反馈对照，不做车或机器人全套。动作必须经真实 solver，不能直接设置最终 transform。
- 没有某 sensor 的真实设备、功能或依赖时标 BLOCKED/NOT_RUN。用 pose getter 观察不等于独立 RGB、depth、IMU 或工业传感器通过。

提出最小 Observation / Action / Frame / Clock 合同供 0.6B；不实现 ROS2、实时控制平台、传感器数据训练 pipeline。

---

# 9. Task A08 — OpenExec ↔ Quadrants：组合计算与直接调用分别评估

沿用 Phase 0.5 的结论：普通执行器是正式基线，Exec 为 Limited 候选。OpenExec 管纯值依赖、失效与复用；Quadrants/Warp 是具体并行计算运行环境。**不将计算图求值与 GPU 模型的时间演化混为一体。**

## 9.1 Route A：独立 Runtime 的真实可组合路径（必须实测）

使用 Phase 0.5 已锁定的 Exec C++ 研究环境、实际 C++ Stage/System/request/注册插件和缓存 instrumentation。优先复用真实代码，必要时将极小的 driver 修改或新 computation 放在 0.6A 新目录/候选构建，保护 0.5 文件与库。不能创建假 Python cache 代替 Exec。

建议纵向流程：

```text
USD parameters + revision
  -> ordinary Python/C++ or real Exec C++ computed pure points/transform
  -> typed input artifact + declared dependencies and semantic input hash
  -> isolated Quadrants CPU/CUDA worker
  -> actual computed result artifact
  -> consumer: validate arrays / standard Mesh bake / optional Exec pure derivation
```

- 至少让实际 Exec computation 输出 A03 小核所需的一组真实输入/派生值，真正交给 Quadrants 运算，并由独立 consumer 读取正确的实际结果；不得只分别跑两个 demo 声称互操作。普通路径执行同一输入和相同 kernel，做结果 oracle。
- 使用现有版本的受控 artifact 文件/IPC 引用（路径白名单、相对、安全解析、schema/version、shape/dtype、endianness、单位/坐标、checksum、大小、source revision、algorithm/device identity）。RPC 不传大数组，不传 pxr、C++ 对象或 process-local GPU 指针。
- 保持实际 Exec Stage/System/request 的长生命周期，明确指标来自现有插件真实 computation count、失效记录、request id、stage identity。新增 worker instrumentation 记录真实 kernel dispatch、输入输出复制及进程生命周期。
- 预先定义测试序列：S0 初算；S1 同请求重复；S2 修改会影响结果的相关尺度/顶点参数；S3 改明确无关 label/独立对象；S4 时间改变（仅对声明 time-dependent 输入）；S5 关闭 worker/重启或取消。先验写出 expected dirty/recompute 与无关节点 reuse。
- 独立 artifact worker 可以依据**显式的**值依赖 key 实现简单编排/缓存，若实际有该机制就单独计数；若没有则重复执行并记录真实成本。不得把外部 job skip/cache 或 JIT code cache 当作 OpenExec 内部 value cache。真实 Exec 复用与 Quadrants 调度/复制分列。
- 区分 immutable provenance（源 revision/closure/digest）和语义依赖 key。无关变更可证明派生值相同并显式复用计算 artifact，但结果仍关联其原始 revision，不因为语义键相同就越过审批或允许旧 revision 无声发布；重新关联/验证须记录。进程退出不假定跨进程保留内部缓存。
- 对相同场景和输入测 ordinary C++/NumPy 路径、Exec+worker 路径，真实冷/热、复制/IPC、失效及取消/释放；可以得出对小核不划算的结论。

如因正式 API 或候选故障无法完成实际链路，保留可重放失败，不用自建假 OpenExec 流程补齐。

## 9.2 Route B：OpenExec native callback 直接调用 Quadrants（独立研究）

查锁定 Quadrants 源码、正式 native 接口、C-API/AOT 状态、Python embedding 相关限制（GIL、线程亲和、初始化/销毁、上下文、安全异常传播）、GPU stream/context、同步、内存所有权和 ABI。**不默认在 OpenExec C++ 调度线程中嵌 Python 或每节点发阻塞 IPC。**

仅当有真实维护的稳定接口、明确生命周期与用户授权的有界研究时，才实现最小 native callback probe；否则输出可定位的原因和 BLOCKED/DEFER，不为强制直连写大量私有 patch，不调用 Taichi 已移除接口。若实测 native callback，必须真正计算并验证多次请求、错误、线程/GIL/device 同步、关闭和负测；编译/链接通过不等于正确运行。

两条 Route 独立判定，直接路径未通过不否定已实测的独立 Runtime 组合，但不能把 Route A 称为 direct integration、GPU zero-copy 或稳定生产 API。

---

# 10. Task A09 — OpenExec ↔ Genesis World 模型建立与时序边界

从 A04 的一个小参数场景和 A08 的真实纯值路径出发，构建实际物理 model：

1. 正式 USD 的参数/几何是持久来源，读取 source revision/closure。路径 Normal 使用普通 C++/Python 计算派生 collider 或 bounds/points；路径 Exec 使用真实候选计算同一派生值（如仅支持 phase05 的固定拓扑，按支持范围组合，不扩展全量算法）。使用数值对照确认两路 **同一物理投影**。
2. 明确 adapter 把派生几何/尺度/边界、已有 mass/COM/material 等映射到 Genesis model。不是把所有从 Exec 得到的 mesh 都假称 collision shape 支持；选择真实可表达的 box/mesh 路径。通过构建后参数、状态和物理行为验证。
3. 固定输入运行真实 `scene.step()` 等实际 API，观察状态、碰撞/受力；由 Simulation Runtime/测试 driver 管时间与唯一 owner，OpenExec 请求只返回纯值，不负责求解时间推进。
4. 编辑相关 source parameter（如 box width/size、实际依赖的 topology/碰撞投影；质量参数按显式依赖定义），证实真实计算失效及物理模型显式 rebuild 或锁定版支持的受控 update；不继续使用旧模型/旧状态移花接木。记录 model generation/id、源 revision、派生输入及状态映射；变化是否应该影响物理质量取决于明示的质量/密度来源及规则，不能擅自重算用户已知质量。
5. 编辑不影响物理 projection 的无关 label：测真实 Exec 纯值是否保持缓存；说明是否需要重新验证/绑定新 Revision 或重建 model。只有实际证明物理 schema 投影和 owner/时间语义完全兼容才可显式复用物理 model，不允许静默让旧 run 变成新 source revision。区分世界新版本、数值缓存复用、动态状态历史。
6. 可选：基于不可变 simulation snapshot 的纯值后处理（bounds、距离等），显式 state_id/time 为输入；不是让计算图节点持有外部 solver state 或随求值次数步进。若测试 Newton 对称路径有价值，可复用 adapter contract 做小 probe，不额外建设整套生产接口。

产出 A/B actual result、变化前后的真实求值计数、model build/update 证据、状态序列、普通路径 fallback 的明确状态。分别标记 OpenExec ↔ Genesis 的数据组合可行性、直接链接是否实际存在（若非必要标 DEFER）。不要为了复用 OpenExec 而牺牲时步稳定性。

---

# 11. Task A10 — Runtime Scene State、标准 USD、OpenDCC 和后续 Cycles handoff

## 11.1 Runtime state 最小合同

根据真实 A05/A07/A09 状态设计并实现有限样例的 typed snapshot：

- source revision/closure/digest、project/asset scope、run id、model/backend/algorithm/device/solver settings、seed（适用时）、state sequence、dt、simulation time s、对应 timeCode/framesPerSecond、object id ↔ USD path、frame/axis/单位、position/orientation（quaternion 顺序及 frame 明确）、velocity、可选 contacts/joints、可选 deformation index/topology/hash。
- 请求/响应错误、是否 complete、stale/invalid、状态 owner、有效时间窗及 artifact 引用。只读 source、仿真 state、可发布 bake layer 分开，不把动态数组逐物理子步写入源 USD customData。
- 只在独立任务目录输出经过验证的 snapshot。若源 revision 发生变化，拒绝错误发布/误配对象。无权修改 source 的项目保持不可写；不能通过试验扩大原有正式 CAS 权限。

时钟策略：physics 固定步、控制/观测、视口/记录独立频率；示意值不是性能承诺。定义可有限队列、宁可丢过期展示帧不能丢实际求解步的策略。先用拷贝和 artifact，经确认才考虑共享内存；DLPack/同名 tensor 不证明跨进程 GPU 零拷贝。

## 11.2 标准 USD bake + 实际回读/视口

- 选取 t0、运动中、接触后等至少两个不同的实际刚体状态（推荐三帧）作为样例；如 A06 有真实网格形变，保存一组变形 Mesh points、拓扑与 extent。严格将 simulation object/frame 映射回 USD xform/time samples，处理父子变换、upAxis/metersPerUnit、时间转换，保持视觉与碰撞形状可审查。
- 使用正式 pxr 在独立 layer 输出标准 UsdGeom/Xform/Mesh 时间采样（不需要 simulator/Exec 插件才能读最终标准字段）；附带 source revision / run / 索引映射的 manifest。依赖路径可移植，相对路径、闭包完整，不吞掉用户 override。
- 正式 SDK 和相应候选消费环境中的实际 USD API 重开验证（若候选不能读某种格式如实记录），`usdchecker` 与独立数值对照，核查变换、bbox/点范围、时间采样、拓扑、材质和非目标属性；不以自写 JSON 代替 USD 结果。重新打开后不要重新实现假物理动画。
- 使用**原版 OpenDCC 正式运行时/HdStorm**通过允许的实验项目/workbench 真实打开、切换至少两帧/播放非零变化并人工或实际图像检查（能看到位置/形变差异）；记录 render delegate、实际 frame/time、camera、尺寸、可核对截图、日志、返回值。截图必须来自此次实际运行。若图形会话不可用给出 BLOCKED，不以生成静态图片/仿真 viewer 或仅 usdchecker 冒充 OpenDCC。
- 单独调查、在不改写正式 GUI/API 前提下尽力尝试最小有界持续状态镜像（现有 session layer/受控 preview/事件接口可用才尝试），从运行中的独立模拟连续接收多帧状态，证明实际刷新、时间与状态序号一致，记录延迟/丢帧。若仅能重开/播放 bake，记录 `BAKE_VIEWPORT_PASS` 与 `LIVE_VIEWPORT_NOT_RUN/BLOCKED` 分开；持续同步产品 Gate 在 0.9e。不得声称 Hydra 能直接消费 OpenExec custom mesh 或动态 GPU state。
- 真实关闭 simulator/研究 worker 后重开 USD 播放；使用已锁定 Runtime 重新仿真确定性输入（明确容差与局限）；不使用 Agent/网络推理。模型关闭或退出不影响持久化文件读取及普通物理路径。

## 11.3 为 0.6R 准备同一实际 fixture，不提前宣布 Cycles 成功

输出一个居中、相机/灯光可复现、自行生成材质的 render-ready USD；保持实际 t0 与运动 t1 / deformation sample（如有）。必须对应 source revision、run_id、state step/timeCode、camera transform、lens/intrinsics（可验证）、resolution、axis/units、坐标、object mapping、拓扑/extent/点数组、材质信息、同一 asset closure 与 SHA-256。从 A08 保留一个真实 Quadrants 几何输出；从 Phase 0.5 复用真实标准 Exec bake 的原始输入/证据（不改历史文件）。明确 renderer compatibility 前置条件。

拟定后续 0.6R 验证矩阵（不是本次 PASS）：

| 路径 | 0.6A 任务 | 0.6R 必须实际验证 |
|---|---|---|
| Genesis / Newton → standard USD → Cycles Hydra | 选定实际 simulator snapshot、姿态/形变 bake、标准场景及相机 | 锁定实际 Cycles delegate 渲染 t0/t1、轮廓/位置/材质、实际光照及 AOV |
| Quadrants → standard Mesh → Cycles | 真实计算 geometry artifact，验证写入及回读 | 同一几何数据的实际渲染，资源/设备/指针边界 |
| OpenExec → standard bake → Cycles | 保留真实 0.5/0.6A bake，区别 direct custom mesh blocker | Cycles 实际消费标准 Mesh，直接 Hydra 扩展单独研究 |
| Genesis Camera / Nyx ↔ Cycles Camera | 尽力保存原生 sensor 的实际 camera/time/pose/depth/ID 与定义（如有） | 同源 snapshot，同一相机参数，验证 pose/投影/depth 语义；不可用 pass 明确不支持；不要求跨引擎像素完全一致 |
| 物理计算 / Quadrants + Cycles 并行 | 独立进程、预算/取消、资源证据与测试计划 | 实际 renderer 与物理 GPU 任务共存，VRAM/JIT/OptiX、延迟/UI、恢复 |

若机器本来就有隔离、版本确认的 Cycles Hydra，可以在不改变正式环境、无需额外重大构建的情况下经允许增加小型实际渲染 probe（明确路径及其非完整性）。否则将 Cycles 实渲染相关状态记录 BLOCKED_BY_0.6R / NOT_RUN；本阶段不能把 Storm、Genesis 内置 rasterizer/Nyx、图片文件视为 Cycles 已通过。正式 renderer 选型、材质/AOV、ABI/资源并行在 0.6R，不做直接 GPU zero-copy、私有 SceneIndex 或大规模 Cycles 改造。

---

# 12. Task A11 — 图形、资源调度、IPC 与 GUI 共存

目标是研究能否在本机一边编辑/观察世界，后台计算仍然可控，而不是测试跑满 GPU 的极限。上一阶段 C52 的旧 GUI 超时原因未确认，CPU 并行复测不代表 GPU 压力已解决。

1. 查实际 device mapping（CUDA/CPU 等）、Genesis 内置摄像机 renderer 与正式 DCC renderer 的职责边界。调查 Cycles 官方独立 Hydra 构建支持的 USD、编译器、依赖、MaterialX/OSL/NanoVDB、后端、实际目标 ABI；版本随实际锁定源码，不盲信 Blender 内置渲染能力。OVRTX 只记录必要的对照/限制。0.6A 不替换现有 renderer。
2. 复用 Phase 0.5 coexist 基础方法和原 timeout 值，先 GUI/CPU/GPU 空闲基线。实际测试原版 OpenDCC + 独立 Quadrants 或 Genesis GPU 工作（先后、再受限并行，必要时 Newton 对照），只对新任务/实验副本；记录进程设备、CPU、wall、RSS、显存峰、JIT 峰、GPU 负载、UI pulse/交互延迟（有实际测量定义）和实际结果。尽量至少三轮空闲基线、每一种可运行负载的独立共存轮；明确样本数，资源有限可缩小场景不替换测试目标。
3. 验证启停/取消、超时、crash/EOF、断开 GUI 时的任务 owner、worker 回收、安全内存/文件清理、重新启动后的新任务，并核对既有 GUI 读写/冲突/回退（现有固定 fixture）。仅进程级取消时不宣称单个 GPU kernel 可抢占。若 GUI 出现异常，保留时间线、各段耗时、原超时值，拒绝增加超时掩盖。
4. 传输：小消息传 job/event/artifact references；大 arrays 使用独立文件或明确经过验证 buffer。记录 hash、size/budget、schema、路径、锁与短时持有，不在 project write lock 内加载模型/step/JIT/render。不要把 same-GPU pointer 存入 JSON。分进程是 ABI/故障隔离，非恶意代码安全沙箱。
5. 明确一个新 Runtime/worker 仍应独立 uv 管理，选择正式后端仅待用户批准。提取 0.6B 需要的 Job/Request/Artifact/Build ID、Backend Identity、Revision Identity 三种身份与 provider 的最小合同，不提前构建完整通用 RPC 服务。
6. 若实际 GPU 共存阻塞，保留 Linux 实测失败和可重放隔离方案，选择离线/顺序作为明确限制而非默默 fallback。完整 Cycles + physics 共同 GPU 实测在 0.6R。

---

# 13. Task A12 — 负测、可重放、历史回归与证据完整性

至少覆盖以下真实测试或在客观前置阻塞时给出逐项证据。负测不应故意让系统 OOM/破坏真实项目，使用小规模预算触发受控异常。

## 13.1 计算及物理

- NaN/Inf、空/非法 shape/dtype、越界数组/畸变、非 finite 状态、负值/无效质量与惯量、非法 joint（适用）、不合规/缺失碰撞、错误/未知单位与 frame、时间步为零/负/超预算、同外观不同已知质量及力响应、未知真实质量不可编造。
- 缺依赖、设备不可用、导入不支持字段：错误明确、无 GPU→CPU 静默 fallback，真实 importer 失败不伪造模型。
- 物理属性 evidence：估计/推导/合成 ground truth 非测量；用户 authored/measured 保护；修复前后数值中无权修改的字段保持；无来源/错误 schema 不晋升。
- 支持的 action：非法 ID、过期、超出限制、错误 frame/revision、NaN；应拒绝或按明确策略 limit 并真实反馈。
- 负测后至少一轮干净可行新任务通过，证明异常不会污染共享状态。所有被拒绝输出标 invalid/failed/partial，不可发布。

## 13.2 Artifact / authoring / runtime

- 源 revision/closure、project identity、backend identity、artifact hash/shape/dtype/size不匹配；路径越界/符号链接风险按现有受控实验边界测试；过期源、patch digest 改变或未审批。
- 导入/仿真/worker 内部异常、取消、超时、子进程退出、错误响应、半写 artifact；没有有效完整 manifest 就不能 consume 或实施 mock approval/publish；重开 source 文件仍一致。
- 验证物理结果层/视觉源层分离，用户既有 override 不被覆盖，失败与未批准不会修改正式项目源文件。仅在 test fixture 的审批/回退验证，不新增通用发布权限。
- 不依赖真实 AI 模型、Agent 或外部生成服务：在新进程使用已批准的合成测试世界与锁定环境读取、编辑一个基本属性、重新 step 与 bake；无模型时仍可做此已验证工作。不承诺无所有运行时依赖。

## 13.3 已有基线回归与 ABI

- 先查历史 `experiments/compute05/recheck.sh`、`reports/phase-0-5/regression/commands`、正式 Runtime launch/pytest 入口；不要以系统 pxr 跑另一环境的测试。
- 现有完整 pytest（历史 178；按当前实际内容报告 fail/skip/xfail/total）、旧 0.3 受控 project/history/IPC/Build ID rejection、old geometry/MaterialX 候选测试、原 Exec 研究实测关键路径（可用的实际重放命令、新的运行目录）、必要正式 workbench/GUI、原生绑定和发行检查。若原生构建未改动，无需重编所有 SDK；必须确认实际版本/动态库未被候选污染。对既有完整套件无法运行的项保留明确 BLOCKED 和影响，不能以新小测试替代。
- 逐项核对原 Phase 0.5/0.4 交付摘要、local evidence、历史输入/release/lock、Git 状态。不要用“回归历史日志已经通过”冒充本次运行。
- Phase 0.6A 自己的测试覆盖：A03 oracle、A04 schema/单位/identity/evidence 与双引擎导入 mapping、A05 数值及时间、A07 observation/action、A08/09 actual composition & invalidation（区分 mock）、A10 readback & stale、A11/12 负测与恢复。各实际探针脚本加返回码；不能把测试 mock 数算入真实 native/solver 对照。

A12 必须提供 fail/blocked 日志辅助可复现诊断；禁止删除失败、改现有断言以凑通过数。

---

# 14. Task A13 — Architecture / SDK Contract / Backend decision

## 14.1 输出基于实测的明确职责及依赖

画出研究验证后的运行拓扑和数据流，不为未来功能预先构建大型空架构。至少区分：

| 层 | 职责和非职责 |
|---|---|
| World USD Core | 持久权威源、Stage/Composition/Layer/Revision、现有字段、语义与来源、受控发布与回退；不存全部 GPU 子步状态 |
| World Authoring / Physical Authoring | inspection、proposal、物理语义/代理/属性来源、验证/修正/审批；未来 Agent 使用，不依赖特定 LLM |
| OpenExec candidate | 纯值 computation、依赖/缓存，在同一受控系统生命周期中使用；不修改 Stage、不运行 stateful solver step、不每节点阻塞跨 Runtime 请求 |
| Ordinary compute + Quadrants / Warp | 专业数值能力、CPU/GPU kernel；真实 dtype/backend/版本，不能因库存在就默认迁移现有 C++ 算法 |
| Simulation Runtime | 单个选定 backend 的 model/state、时间推进、生命周期、owner、取消、复现与观察/动作；只读 source，独立 state |
| Runtime Scene State / Sensor / Control | 明确单位、时钟、对象映射、观测与动作契约；低层控制独立于 LLM；按未来产品阶段实现 |
| World Validation | V1 Schema/来源/完整性，V2 物理数值，V3 时序/感知，V4 动作/反馈（适用 Profile）；仿真有效不等于现实参数准确或安全认证 |
| Render / Viewport | Hydra/OpenDCC/标准 USD bake，DCC renderer 与传感器成像分开；不改变 world 状态所有权 |
| Application Profile / First-party Extension | 长期边界，仅预留未来领域扩展/Provider 的独立依赖方向；不实现真 Harness、UI 或插件体系 |

说明与其他 DCC/未来生成模型的合作边界：标准 USD/授权资产可成为外部 provider 的输入，保留 representation、对象身份、层/来源/转换损失；solver 不直接依赖外部工具的私有内存。当前不接 MCP、不引入外源模型，不许诺无损任意交换。

## 14.2 最小候选合同（以实际接口为准）

提供 `SIMULATION_ADAPTER_CONTRACT.md` 和 `PHYSICAL_AUTHORING_CONTRACT.md`（也可为架构文档独立章节，索引清楚），用实际 typed JSON/schema 示意与至少一个真实实验样本对应：

- World/SceneSource：revision、closure、digest、prim/entity identity、unit/axis/time、resolved projection、profile。
- SimulationModelSpec / SessionSpec：backend、solver/device、model/initial state、dt、配置、run_id/owner、limits、能力声明、来源。
- StateSnapshot / Observation / Action：state id/step/time/valid、单位与 frame、对象路径索引、dtype/shape、期限与动作边界、artifact references。
- PhysicsPropertyEvidence：field/unit/value or explicit unknown/range、source type、source ref/method/version/assumptions、approval state；支持 authored/estimated/derived/measured/unknown，合成数据明示。
- PhysicalAuthoringProposal / ValidationReport / RepairProposal：输入与变更前后、原值保护、适用约束、preconditions、目标独立 layer、验证类别/阈值/原始 run、诊断、错误/未知、有限修订、审批与 stale。
- BakeArtifact / RenderHandoff：源 world/revision/run/step/timeCode/camera、保存位置、类型/大小/hash、目标层、验证状态；不承诺直接共享 GPU pointer。
- API 示意 `inspect`、`propose`、`validate`、`build`、`reset`、`step`、`observe`、`apply_action`、`pause/stop`、`snapshot`、`bake`、`review`；记录哪些真实使用、哪些仅 future contract。checkpoint/restore 必须区分完整 solver state 与 pose snapshot。

说明数据、ABI、schema、算法及设备 identity 的不同意义；缓存键、source revision、审批 digest、失效区别；IPC 小控制面与 typed artifact 数据面。避免 SDK/Tool/Skill/Registry 混为一体，不注册大量空 capability，不创建第二个持久权威 world DB。任何字段缺口先审计 UsdPhysics/UsdGeom/UsdSemantics/UsdValidation 真实锁定 SDK，若无 API 才最小命名空间 metadata/manifest 试验，0.6B 再决策。

## 14.3 Backend 选型矩阵（必须填实测，不预定赢家）

对 Genesis World + Quadrants 与 Newton + Warp 分别给出以下证据。不得只给总分或凭社区热度选择，不用虚构功能覆盖率：

| 维度 | Genesis + Quadrants | Newton + Warp | 证据/限制 |
|---|---|---|---|
| release/pin/lock、依赖/许可证、可维护性 | | | |
| CPU / CUDA 实际安装与运行，其他平台官方声明/未运行 | | | |
| bounded array compute correctness / cold/hot/copy/VRAM | | | |
| 标准 USD direct import / explicit adapter / field loss | | | |
| P0 rigid/contact/mass/material、状态、受控动作 | | | |
| Physical Authoring 提案/evidence/validation/repair 等可消费性 | | | |
| P1 关节/基础感知控制；P2/P3 cloth/soft/sensors | | | |
| Exec 数据组合 / direct native callback / model invalidation | | | |
| USD state bake、正式 OpenDCC、live state、Cycles 交接 | | | |
| GUI/worker/resource/cancellation/recovery/ABI | | | |
| 开发复杂度、可测试性、后续升级/维护、用户风险与未知 | | | |

对每条明确 PASS/FAIL/PARTIAL/BLOCKED/NOT_RUN/NOT_APPLICABLE（后者只在确实不适用且解释时使用）。区分实际结论和上游宣传；P0、P1/P2、后续 0.6R/0.9 的门槛独立。性能数据需同机器同任务同精度/条件，否则附差异不做唯一胜负依据。

输出至少三个决策：

1. **Simulation backend**：建议选哪一个作为下一阶段的优先正式候选（Adopt / Limited / Defer / No-go），给出证据、P0 缺口、替代路径、版本/平台限制。Adopt 是研究建议，不是上线动作。两者都无法满足 P0 或不可合法维护时明确 No-go/需要修复，不能假装完成选型。
2. **Quadrants/Warp 的计算使用范围**：独立通用 compute 候选还是仅随 solver，适合哪些粒度，保留现有普通计算与已验专业库。OpenExec 保持 Limited/根据证据提出调整；直接调用缺接口不妨碍明确的文件/IPC 组合。
3. **0.6R → 0.6B 的入口**：已准备的 render-ready snapshot fixture，Cycles/Genesis/Quadrants/Exec 交接待验内容，未决 ABI/许可证、需要的候选版本、SDK/Physical Authoring 数据合同及有限风险。用户确认一个正式 solver与一个 DCC renderer 的开发路线，后续不默认维护所有候选。

记录 ADR：为什么选择、为什么不选、支持矩阵、独立 Runtime/插件边界、可移植性、退出/回退和重新评估条件。报告如实区分 Phase 0.6A 物理化研究和 Phase 2 真实 AI 自动化、0.6R 实际 renderer、0.6B/0.9 产品化，以及 Beta 可交付范围。

---

# 15. 13 项 Gate（必须逐项验收及提供证据位置）

研究 Gate 评估工作是否真实执行、证据是否足够及结论是否可审查。**能力成功与调查完成必须分列。** 不因研究发现某 API 不支持就假造能力 PASS；非 P0 研究分项未实际执行可以 BLOCKED/NOT_RUN，写明影响。P0 缺口不可用进阶演示或策划文档替代。

| ID | 必须核对的研究交付 | 能力状态特别说明 |
|---|---|---|
| A01 | 真实仓库、已验收源码/证据/正式 SDK/发行摘要复核，新旧隔离、Git 归属与经批准冻结或待审批 | 冻结状态和实验状态分列；未获授权不宣称已打 tag |
| A02 | 锁两个候选组合、设备/依赖/许可/实际安装与真实 smoke | 环境/solver/CPU/CUDA/其他平台分别，不以 import 记 solver PASS |
| A03 | 同一数值小核、普通 C++/NumPy 与 Quadrants/Warp，真实 CPU/CUDA 路径、误差及冷/热/复制测量 | JIT code cache ≠ value cache；不支持 FP64/GPU 明示 |
| A04 | 等价标准 USD、直接 importer/显式 adapter 字段表；视觉资产最小物理提案、来源与用户值保护 | 普通 USD 不要求物理化；直接导入/adapter/未知属性分别 |
| A05 | 真实刚体、重力碰撞/接触稳定、同外观不同质量/力响应、元数据等价，预先门槛与轨迹 | 关节独立 P1；CPU/GPU/solver 单列 |
| A06 | cloth/soft 小探针、真实求解或可复现不支持/阻塞及影响 | P2/P3，不强制所有 solver 或 Beta 产品化 |
| A07 | 真实最小状态观察、受限动作及反馈验证，异常与时间；可行传感/控制探针 | P0 状态/动作必要；RGB/depth/IMU/ray/PID 等单列探索项 |
| A08 | 真实 Exec → typed data → Quadrants Worker → 结果消费；相关/无关失效、缓存和生命周期；direct C++ separate | A 独立任务组合必须尝试，B 直连可 BLOCKED/DEFER，不冒充两者皆过 |
| A09 | 普通/真实 Exec 派生输入 → 真实 Genesis model → step；参数变更、显式 rebuild/update、源身份与状态边界 | 不将 step 写入 Exec computation；如 Genesis 阻塞，记真实 blocker，另一 solver 成功不是此路径成功 |
| A10 | actual snapshot + 标准 USD bake、正式回读/校验/实际 OpenDCC/Storm、Cycles 同源 fixture | bake 与连续 UI refresh、direct Hydra、Cycles 实渲染严格区分；0.6R 延后项 |
| A11 | 版本/图形边界调查、实际 CPU/GPU+GUI 资源/心跳与取消恢复，资源数据和历史风险 | 不宣称已测 Cycles+physics 并行，若条件已有实测单列 |
| A12 | 负测、过期/审批/参数来源、取消/失败后重试、旧回归/证据摘要、source 不污染 | 历史通过不冒充新试；失败未解决不得写全通过 |
| A13 | ADR/两候选实证矩阵、P0 与进阶状态、接口草案、推荐/阻塞、下一阶段计划 | 无用户决定不变更正式依赖、不继续 0.6R |

最终报告每个 Gate 包括：研究状态、能力分项状态、验收要求、真实 command 与 exit code、证据相对路径及摘要、实验条件、实际输出、限制、失败原因/下一步。汇总须有正确分母和未验项；例如 A06 调查完成但 soft body BLOCKED 时，不能声称“13/13 所有功能已经成功”。重要 blocker 必须显式列出用户需要决策的项目。

---

# 16. 交付文件、目录、复现命令及结束条件

按项目真实结构与 AGENTS.md 选择最小新增路径，以下为建议且报告要提供实际路径索引。不要覆盖历史报告、已审核数据或现有用户草稿。

```text
experiments/physical06a/
  README.md                         # 从空隔离环境安装/锁、每个实际探针和重放命令
  fixtures/                         # 小型自建 scene spec / generation code
  ...                               # 真 kernel、backend adapters、driver、negative tests
  ...                               # versioned configs/schema、backend lock/manifest
reports/
  PHASE_0_6A_REPORT.md
  phase-0-6a/
    delivery                        # 精确的新增/修改白名单
    checksums.sha256                # 小型交付摘要，不自哈希
    local-files.json                # 大型证据：路径、bytes、sha256
    gates                           # Gate 及能力矩阵索引，含真实命令/退出值
    ...                             # raw logs/metrics/sample state/screenshot/index/失败
docs/
  architecture/
    PHYSICAL_AI_ARCHITECTURE.md
    SIMULATION_ADAPTER_CONTRACT.md
    PHYSICAL_AUTHORING_CONTRACT.md  # 或明确章节及索引
  decisions/
    phase06a-physical-backend-assessment.md
  learning_notes/
    phase-0-6a-physical-ai.md
  ...                               # BACKEND_COMPATIBILITY_MATRIX.md（按实际合理位置）
tests/
  test_physical06a.py                # 建议，实际按仓库惯例
.lab/physical06a/
  ...                               # 独立实验解释器环境、source/JIT、build、runs
```

完整交付至少包含：

1. **PHASE_0_6A_REPORT.md**：摘要与阶段结论、13 Gate 逐项证据表、P0 vs 进阶、实验结果/独立可验证数据、候选选择、未验/阻塞、变更及风险。
2. **PHYSICAL_AI_ARCHITECTURE.md**：基于实证的 World/Physical Authoring、USD/Exec/Quadrants/Genesis/Newton/Cycles、进程、状态、时钟、数据/控制面及生命周期；不能把规划画成已实现。
3. **BACKEND_COMPATIBILITY_MATRIX.md**：两个候选按功能/设备/平台/版本及直接/显式路线标状态、出处与下一步（对应 A02–A13）。
4. **SIMULATION_ADAPTER_CONTRACT.md、PHYSICAL_AUTHORING_CONTRACT.md、ADR**：候选最小接口/数据 schema、字段级 provenance 与审核修复、模型/状态/观察/动作/bake/错误、选择理由、退出条件；只冻结已验证事实，其余明确 PROPOSED。
5. **完整小型实验源码和锁**：可复制的 fixture generator、普通/Quad/Warp 小核、真实 backend probes/adapters、OpenExec 真实组合 driver、验证与负测；每个具体 run 都有输入、输出、命令、pin、device、seed、参数、阈值、返回码、日志路径及摘要。
6. **标准 USD + render handoff**：同源 A/B 物理 Stage、视觉资产物理提案/测试同意与结果层、独立 manifest、真实刚体时间采样、可选形变、相机/灯光及 Quadrants 实际 mesh、Phase 0.5 Exec bake 指向；源文件、确认前/后、拒绝/过期状态均可复核。不需要外部模型即可用安装的运行时重开和仿真。
7. **Raw evidence**：真实 CPU/GPU 计时原始数据、物理轨迹、导入字段矩阵及 oracle、GPU/device/sys diagnostics、失败/异常/资源与 UI heartbeats、真实图片与 frame/solver/backend 元数据；保留每轮样本，区分调用计数、graph cache、JIT cache 和 job cache。大文件置于独立 ignored artifact 根并记定位/hash/size，不入 Git。
8. **学习笔记**：锁定版本真实 API、必要最小例子、为什么选择/不选（包含 C-API/AOT、UsdPhysics、Nyx/Cycles 接口等）、失败原因与限制。清楚区分官方描述、源码审计、实际运行和推断。

README 必须写出**本次实际成功或失败过的可复制命令**，不要编造尚未存在的脚本或声称一条虚构命令可以运行所有 Gate。给出干净环境至实际 probe、fit/replay、数值核验、回读/视口、回归、摘要核验的顺序；明确系统前置、所需真实 GUI/GPU、预计资源、网络及需要授权的项目。新的日志/结果目录不能覆盖历史 runs；不可访问硬件时准确支持处理 BLOCKED。

## 16.1 结束前最终核对

- 真实基线、Phase 0.5 是否经授权冻结及 tag、Phase 0.6A 新文件范围、原正式 Native SDK/历史证据/原发行/用户工作完整性；禁止把其他修改纳入本阶段交付。
- 所有实际命令、环境、异常、退出码、数值/原始证据、图像及校验和一致；不能因路径/容量原因假装原始数据已保存。
- 实现/研究状态分别汇总：普通 compute、Quadrants、Warp、Genesis、Newton、OpenExec combination/direct、物理 source/proposal、rigid/P1/P2、state/bake/live、Storm、Cycles 待验、权限和回归。
- 如后端实际可用，给出明确推荐；如主线阻塞，报告缺口、建议最小修复及其成本，不在未获得批准时降低要求、改变正式 SDK 或继续下一阶段。

**停止点**：完成 0.6A 交付并向用户提交报告、Gate 矩阵与选型建议后停止。等用户审核并决定候选和限制；不自动推进 0.6R，不提交 0.6A、不替换正式 backend、不开始 0.6B/0.9/Phase 1、不启动真正 Strands/OpenHands 或任何专业应用。

