# Hitchcock — Phase 0.6R
## Rendering & Simulator Interop Assessment
### AI-Native World Authoring Platform / Native USD Rendering Research

版本：v1.1 | 日期：2026-12-26 | 执行者：Codex  
适用仓库：`hitchcock-openusd-lab`  
前置：Phase 0.6A Limited Acceptance + 0.6A.1 源码已合入、研究限定验收（6 PASS / 3 PARTIAL；旧缓存偏差须经用户明确接受/关闭后才可复用运行环境）  
规划：`ROAD_MAP_V0_5.md` + Phase 0.6A.1 增补，不恢复 Film 优先路线。本文完整替代 0.6R v1.0；无需同时执行两份 Prompt。  
首验平台：现有 Ubuntu 22.04 Linux x86_64 / RTX 3080 Laptop 16 GiB / CUDA 12.8.1，实际环境以新探针为准。

**这是一项真实源码编译、独立渲染运行时建设、物理/计算数据互操作及渲染器选型研究。不是编写调研文档、下载二进制或截图演示。** 以实际加载的 Cycles Hydra Delegate、正确的设备、真实输入、可审查的渲染像素、原始数组及源场景身份、可重放证据验收。允许实证结论为 Limited、Defer 或 No-go；不能将研究 Gate 状态冒充产品能力状态。

## 1. 战略目标、前置判断及不做事项

### 1.1 产品与渲染器职责

长期目标：AI-Native World Authoring Platform。第一个产品是 DCC Studio；Film Studio、Robotics Lab、Physics Lab、Agent World 和 Generative Renderer 是可选未来应用，不要求固定顺序。AI 不拥有唯一世界状态，用户关闭 Agent 后仍能编辑、求值、仿真、渲染可持久化 USD 场景。Physical Authoring、物理语义、验证及可控世界状态是原生能力。

本期验证：
- OpenUSD：唯一权威持久化场景描述。标准 Layer、Reference、TimeSample、Schema、材质绑定、灯光和相机；物理运行时高频状态独立保存。
- OpenDCC + HdStorm：现有编辑界面和交互预览；不将 Storm 成像冒充 Cycles 路径追踪。
- Cycles Hydra：首选正式 DCC 路径追踪渲染器候选。先独立构建锁定的原版源码，不提前深度定制。
- Genesis World + Quadrants：首选物理后端及数值计算候选（Limited），0.6A.1 已以 Git Subtree 合入研发分支。主研究使用受校验的本地原版构建 SOURCE_PRISTINE，而非官方 wheel；SOURCE_CUSTOM 用于最小定制兼容对照。Newton + Warp：备选及既有布料/轨迹交接证据来源。不得在本阶段暗中选定两套正式产品求解器。
- Genesis Camera（实际可用 Rasterizer；Nyx 为可选探索）：传感器感知后端候选，与 DCC 高质量渲染是不同职责；不强制每个 physics step 运行 Cycles。
- OpenExec：纯值求值与依赖失效，普通计算为可靠基线；不承担仿真循环、直接写 Stage 或渲染任务调度。Quadrants 只在独立进程、实际收益适用时采用。
- Runtime Scene State / Simulation Runtime：时间推进、观察、动作、设备资源、状态所有权。正常控制循环不依赖 LLM。

架构目标：

```text
OpenUSD source + immutable revision
    |-- ordinary / OpenExec pure evaluation --> typed derived data
    |                                           |-- Quadrants worker (if useful)
    |                                           +-- standard USD mesh/bake
    |-- explicit SI projection --> Genesis / Newton worker
    |                              +-- immutable step snapshot / sensor output
    |                                  +-- validated standard USD result layer
    +-- source + approved result/snapshot layer --> Hydra --> Storm / Cycles
                                                +-- render artifacts, provenance
```

物理仿真/render 的交接是标准 USD 和带身份的不可变数据，本期不要求 direct C++、GPU pointer 共享、实时 SceneIndex、零拷贝或跨进程共享 CUDA context。仅当上述基础可靠，后续才优化直接渲染集成。

### 1.2 Phase 0.6A / 0.6A.1 已复核事实（进场重新核对，禁止冒充新实测）

报告：`reports/PHASE_0_6A_REPORT.md`、`reports/PHASE_0_6A_1_REPORT.md`；架构：`docs/architecture/PHYSICAL_AI_ARCHITECTURE.md`、`BACKEND_COMPATIBILITY_MATRIX.md`、`PHYSICAL_AUTHORING_CONTRACT.md`、`SIMULATION_ADAPTER_CONTRACT.md`、`PHYSICAL_AI_SOURCE_INTEGRATION.md`、`PHYSICAL_BACKEND_BUILD_AND_RUNTIME_IDENTITY.md`；ADR：`docs/decisions/phase06a-physical-backend-assessment.md`、`phase06a1-physical-source-integration.md`；重放：`experiments/physical06a1/README.md`；`PATCH_CATALOG.md`（同目录）。

**v1.1 修改原因：** 0.6A.1 已完成第一方管理的 Genesis/Quadrants 源码集成、实际 CPU/CUDA 本地构建、版本身份、定制/回退和 Genesis 自身 USD + Storm 小闭环。0.6R 不再重新实施整套物理源码接入，也不再以 Newton 或官方 wheel 作为主线物理渲染输入；必须基于已经校验的本地构建版本闭合 Cycles Hydra 链路。

- 0.4/0.5/0.6A/0.6A.1 审核时 checksum 条目 110/109/401/176; local-files 105/595/784/1676; delivery 含 checksum 自身分别 111/110/402/177。共 796 项摘要、3160 个本地证据均独立校验；0.6A.1 本地索引 2,338,479,865 bytes。每次以本机实际文件和锁为准。
- 原 `phase-0.5`、`phase-0.6A` 已冻结。0.6A 冻结 commit `802acabfd19e3e77734f7910ed9e389a0cd3db95`，tag 对象 `95452192616c5db5f799b462b9285902d0c21afd`；研发分支 `integration/opendcc-phase0` 的合并 commit `30663d40421544fa5e55001f892226e2c14ec07b`，父提交 802acab 与 b9c0fbd，合并树与第二父提交一致。审核时 HEAD `5d6b516c3c28b1f5dd869c39afef1fdc75eea225`。原工作区仍含用户的历史 tracked/untracked 变更。0.6A.1 尚无独立阶段 tag，不能自动重新冻结 0.6A。
- 实际 `third_party/quadrants` 1349 个 Git 跟踪文件；`third_party/genesis-world` 424 个；两个筛选后的 Subtree 已合入主研发分支，原版树可从 `1816ff6e11d1ae09da854d452439160d150baab6` 恢复，当前源码树含 50d198e / c2fb93f 两个独立诊断补丁（只读 native marker / step count）。保持不修改；不为消除诊断而改主分支，是否常驻由用户后续决定。
- Genesis 1.7.0 上游 `1b0fa6340ec76f0b711b880cb9fc2cf4925807a6`，Quadrants 1.6.0 上游 `fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc`。原版筛选树分别 ddeac3b5e3f459f3dd3b53b7a5610ce5f8ab2e93 / d8e70db689ececc0f3c6b375d3f649a29f956ae8，当前两棵 custom 树分别 1e6126864a0d06ed0226f51d1443e54c5bf94a3a / 3793db8d6c4d7ac07726f2ad382d18baf0091709。与正式运行依赖的选择分开。
- 0.6A.1 的实验实际根 `.lab/physical061`（`.lab/physical06a1` 为本机别名）。三个版本的 manifest 在 `.lab/physical061/manifests/`；锁 `experiments/physical06a1/locks/`；报告 `reports/phase-0-6a-1/build-manifests/` 与 `runtime-manifests/`。全量字段与摘要以真实清单为准。SOURCE_PRISTINE build ID `5e45ce7c589e5812804c7ea50c262dc1d1325f4b2a4f4fa0763a1fde88bbe18f`，native sha256 `a4cf4858fa5d9631f763d16677785cdc2c41cc14b10be23ea1258efd746c857d`；SOURCE_CUSTOM build ID `16776615241558588a20366da513b6644d1a1142cca08dd8b00984d49c56d2d0`，native digest 前缀 8cebd86da448；WHEEL_REF build ID `99cae47ef06bb445e9ee48d85b16e533ab63f2160a43d93ad8eccc786ae6526e`，native digest 前缀 44f54ea3cb89。数字并非通用身份，若新环境合法重建则独立登记新的身份及对应输入，不篡改旧清单。
- 0.6A.1 三套运行环境、63/63 主实验 worker、18/18 CUDA 扩展复测、21/21 选中上游测试、合并后 222 pytest passed（202+20）。审查独立读取了十个工况各三版本共 30 份 states.npy，按工况字节哈希三者一致；三个 motion.usda 同摘要，每个新版 handoff 10 个文件全部独立校验。原始记录、资源波动、未测项不能被新报告覆盖。
- 当前本地 Quadrants 的原生组合 clang++ 22.1.8 / libstdc++ / LLVM 静态链接 / C++17 / Release -O2 / driver JIT；CUDA runtime feature ON 而 CUDA Toolkit 编译选项 OFF 不表示未使用 CUDA。Torch 2.8.0+cu128 / 本机 Toolkit 12.8.1 / driver 580.196.07 / sm86。实际库、ABI、device/flags 必须复核；不将 LLVM 22.1.8 强制用于 Cycles，也不把本地 solver 环境的动态库注入 native USD/Cycles host。Newton/Warp +cu12 仍自报 CUDA 12.9，只用作限定历史参考。
- 两后端 P0 均质刚体（受控盒体）和显式 SI adapter 具有实证；直接 USD 导入对非米制惯量等未验证。Genesis 穿透约 19.92 mm（240 Hz CUDA）及 13.57 mm（480 Hz CPU）、Newton 原 4.79/2.03 mm，仅本试验条件。布料、软体、关节、高级传感、跨平台、商业分发仍有限。OpenExec→typed files→Quadrants→实际 Genesis 模型已验证，C++ 直连 BLOCKED，JIT/值缓存/状态缓存不得混同。
- **R07b 已有真正的本地 Genesis handoff**：`.lab/physical061/jobs/SOURCE_PRISTINE/gs4`、同根 `motion.usda`、`snap.json`、`handoff.json` 已存在。源自 481×2×13 状态，49 帧、240 Hz 步进/24 fps。SOURCE_CUSTOM 已有真实 Storm 0/8/24/48 帧，三版本 motion 同 SHA（见 R07）。原 0.6A Newton nt4 仍保留对照；不可将后者当 Genesis。
- **三个版本的原生 Genesis Camera 静态标靶 RGB/Depth/ID 最低数值验证均通过，但附加严格边缘对齐 147/14400 像素不一致，三者均复现。** 尚未验证同场景动态相机与 Cycles、传感器光轴/分割对齐。R09 必须分别验证数值、单位、时间与边界；不能用调参、默默放宽旧阈值或伪 AOV 消除该限制。
- **保护例外（S01/S07/S09）：** 官方对照相机在旧 `.lab/physical06a/gen` 的源旁缓存新增 4 个 Numba .nbc、替换 2 个 .nbi；历史登记文件摘要未改，该偏差未逆转，旧索引无可信备份。修复 NUMBA_CACHE_DIR + NUMBA_CACHE_LOCATOR_CLASSES=UserProvidedCacheLocator 后三环境相机复跑通过，108174 条旧路径 size/mtime 比较无新增变化。但这不能证明旧环境从未写入或提供真正写保护。保留首次事故记录，不删除或修改旧缓存去伪造还原。R01 有强制先验写保护 Gate。
- 0.6A.1 研究 6 PASS/3 PARTIAL，源码治理已通过但正式运行时/solver 未切换。正式产品选型、诊断补丁长驻、正式 Cycle 源码合入、系统/商业操作、0.6B 均须单独审批。用户批准本阶段研究不等于授权其他变更。

### 1.3 P0 / P1 / 非目标

P0：锁定原版 Cycles Hydra 实际构建/真实成像，明确 CPU 和本机 CUDA/OptiX 能力；同一 USD Mesh/材质/相机/时间输入；实际 Phase 0.5 Exec bake、Phase 0.6A.1 本地源码版 Quadrants mesh、Newton 与本地 Genesis 各自真实刚体轨迹，独立标准 USD 重开及渲染；源身份/单位/时间/物体/输出证据；独立 Render Worker、资源治理、失败与回归；renderer 选型和维护风险。

P1：Subdiv、曲线/毛发基础、实例、MaterialX、DOF、AOV、运动模糊、Genesis 原生传感器的动态对齐、已通过的 Newton cloth/soft 的实际 Mesh 变形渲染、有限 UI native delegate 探针、受限 GPU 并行。真实尝试，而非为清单创建假结果。具体能力不满足时记 BLOCKED/FAIL/NOT_RUN、影响和后续决策；不能把能渲染普通 Mesh 等价于所有功能。

P2：Nyx、先进光学、直接 GPU 共享、复杂体积、多 renderer、外部生成场景适配，均不要求落地。OVRTX 仅 Cycles 被实证阻塞或需求明确且用户单独批准时验证。当前不开发电影专项、Generative Renderer、机器人训练、ROS2、RL、真实 Agent/Harness/OpenHands、完整 Extension Host。不开旧沙发制作，也不改已有案例生成器以迎合渲染结果。

禁止：
- 使用 Blender/bpy 生成主线资产或渲染来替代独立 Cycles Hydra；不实现 blend/USD 双向同步。不引入外部模型、贴图、HDRI、预训练权重、第三方素材（除用户另行审批）。自建 fixture，可程序生成小纹理并记录生成器。
- 不升级驱动、系统 CUDA、全局 Python/Qt/TBB/编译器，不 sudo、不盲目下载庞大库、不接受商业条款、不开外部服务或传输用户资产；需额外资源、网络或系统授权先请求。
- 不改变正式 Native SDK/发行、原版 OpenDCC 上游集成、历史 tag、旧版本锁。MaterialX ON 和 OpenExec ON 的独立候选不直接合并成正式 SDK；不能因 Cycles 需求悄悄开启两个选项。
- 不在主 pyproject/runtime manifest、release bundler 注册候选，不先全面改造 Cycles、不 vendoring 无来源的大量代码、不创建空接口体系。独立进程不等于安全沙箱。
- 无用户授权不 commit/tag/push；不清理用户目录或旧证据、不 reset --hard、不 git clean、不 add .；不删除失败日志、不扩大旧超时或更改门槛掩盖失败。
- 不按文档声称功能通过；不让 Storm、独立 Cycles CLI、CPU fallback、不同 backend、人工截图、由脚本伪造的 AOV 或未加载真实 delegate 的 usdview 冒充此阶段 P0。

## 2. R01 — 基线、版本、Git 与物理运行环境先验写保护（P0）

1. 读取 AGENTS.md、README、当前 ROADMAP/ROAD_MAP v0.5 + 0.6A.1 增补、ARCHITECTURE、RUNTIME_MANAGEMENT、COMMUNICATION_PROTOCOL、THIRD_PARTY、VERSIONS、EXPERIMENTS 和 0.4/0.5/0.6A/0.6A.1 报告、上述重放手册及诊断 patch 目录；确认当前 repo、Git branch/HEAD/tag/merge tree、用户 dirty/untracked/staged、source lock，不重写历史计划。
2. 复查四阶段 checksum/delivery/local-files（bytes+SHA-256、完整分母、链接/路径约束）、既有 Native SDK/release/ABI 与三个旧 SDK Subtree，不让 0.6R 混入其他用户内容。复核本地 Genesis/Quadrants 真实 Git tree、upstream→split→local commit→patch→build→artifact→runtime manifest，必要用已审 verify_source.py 的只读树核对路径；原生子依赖如需额外写操作只能在新副本执行。不能只看包名/版本。验证原 Newton 14 文件 handoff 和新 Genesis 三个版本各 10 文件 handoff、gs4 states/session/verified receipt、source closure、typed bridge 文件。当前主线优先 SOURCE_PRISTINE 旧锁本地 wheel，而非从当前 custom 源树误构建后宣称 pristine。
3. **先验写保护（必验，先于任何新相机、JIT、渲染或 solver 运行）**：先向用户明确披露上一阶段 6 个旧 Numba 缓存路径保护偏差，保留原历史报告及摘要，用户需确认历史例外可接受（不是要求伪造还原）。任何新运行必须使用只读挂载的已验证源/环境，或从批准的本地 wheel + 锁恢复一次性完整独立可写 venv，或经严格校验的完整环境副本；环境不能通过 soft/hardlink、shebang、sys.path、native lib 搜索路径、cache 或旧 launcher 隐性写回原环境。优先新独立 venv + wheelhouse；保持正式 SDK 只读、旧运行时与证据绝不作为可写工作目录。不要把 -B/-I、独立 HOME 或设置环境变量当成文件系统写保护。
   - 新 boot/launcher 要从本地 SOURCE_PRISTINE artifacts 安装且核对实际 build/manifest digest、Python/native hash、实际 GPU、依赖 closure；保留 source tree 身份，禁止 uv/pip fallback 官方 wheel。若重建出不同 bytes 的 artifact，记录新的 build/manifest 及与原身份等价的证据，不复用旧 ID 伪称相同产物。SOURCE_CUSTOM 仅用对应独立版本做最小对照；WHEEL_REF 非本期主线，只有排查需要才使用同样隔离的副本。
   - 显式设置独立 HOME、TMP、XDG cache、JIT/cache、NUMBA_CACHE_DIR 和 NUMBA_CACHE_LOCATOR_CLASSES=UserProvidedCacheLocator（先核实锁定 Numba API 与实际输出）、CUDA_CACHE_PATH、其他 renderer/LLVM/Python cache，使用 per-build/device/job 目录。移植既有 guard.py/launch.py 合同但勿直接使用对旧路径有写入、固定 job path 或缓存 mutation 的脚本。不要在旧 .lab/physical061 或 .lab/physical06a 生成文件；调用旧脚本前先审查所有路径。
   - 预先快照旧两个实验目录的 relevant path inventory（size/mtime、已有缓存的 hash、关键源码/证据/SDK 全清单 SHA）；在新独立环境做一次真实小型 Genesis rasterizer camera/JIT 及 Quadrants kernel/device smoke，实际缓存写入只在新目录，有 realpath/进程映射/guard receipt；复核旧目录无新增/变化，特别原六路径；失败立即中止相关运行并保留证据。若有只读挂载，以受控独立夹具验证写入会失败，不实际破坏旧目录。没有可靠隔离或未获接受历史例外：相关运行 Gate BLOCKED，仍可继续独立 Cycles 源码审计/编译等不会触及旧物理环境的任务。最终全量复核；禁止事后删文件或修改旧清单“过关”。
4. **Git 冻结**：0.6A 已冻结，0.6A.1 已合入研发分支且报告后续提交 5d6b516。检查是否已经创建阶段 tag；如无，可提议在对应真实验收 commit 上创建 annotated tag `phase-0.6A.1`（实际命名惯例优先）；仅用户明确同意才执行，记下 Limited 范围和 tag target，不重复提交已冻结清单、覆盖历史 tag 或提交未授权 dirty 用户内容。Cycles 若需要独立 Git 集成演练，在干净隔离 worktree 操作，不能改当前 dirty 工作树。不得先批量导入第三套正式组件。
5. 资源计划：原 0.6A.1 新目录约 46 GiB，已有实验/依赖/构建目录须保留；检查当前 free disk/RAM/VRAM，先复用已审 toolchain/工件（只读）、明确新构建、可写环境、下载/缓存/清理预算、并行数及中止条件，不盲目复制几十 GiB、多套 Torch/LLVM/Cycles。昂贵长时间构建和额外网络/系统操作按授权。所有实验仅写新 job root，copy 经过验证的 source closure，禁止覆盖旧产物。

证据：entry、refs、dirty、baseline、sources/manifest digests、history-hashes、handoff-checks、protection-plan/preflight/old-cache-inventory、写入路径/所用隔离方式/实装 identity、资源计划、freeze/approval、真实命令及 exit code。R01 未建立先验保护，不运行旧物理环境。被允许的独立研究可继续；不得将历史缓存例外标为从未发生。

## 3. R02 — 官方 Cycles 源码、构建依赖与许可证评估

先看 0.6A 保存的官方源码快照 `.lab/physical06a/src/cycles.*` 和 `reports/phase-0-6a/sources`：先前审计 Cycles commit `7c48cb71e997a022595910549ab6c5a8bb6c0e8d`。优先同 commit；若需切换给出上游 commit/tag、差异、原因、版本和用户确认（重要变更）。验证镜像/正式源一致、子模块/LFS/依赖下载源。源码锁不等于本次编译产物。

按当前实际 commit 查官方 BUILDING.md/CMakeLists、src/hydra、render device / plugin registration、依赖 manifest 和对应源码/测试。已有快照的说明：OpenUSD 源码路径要求 25.11+，原版此路径不含 OSL/NanoVDB，C++20，依赖 OIIO、TBB 等，CUDA/OptiX 有最低要求。这里只是版本调查输入；逐项重新核验，不把上游说明当实测。

建立版本/ABI 表：
- 现有正式 OpenUSD 26.11.1（具体 release、源码 commit、pxr namespace、USD library layout、Python 3.12 ABI、CXX ABI、编译器/stdlib、TBB、Boost 等以实际 Phase 0.2 锁为准）。
- 原版 Cycles CMake 真实选项名、版本、依赖闭包、C++ 标准、OIIO/OpenEXR/Imath/OCIO/TBB/Embree/OSD、MaterialX、OpenImageDenoise、CUDA/OptiX（可选项显式 ON/OFF/缺失，不凭猜测）。
- 宿主 Qt6/PySide6、GL/Vulkan/图形上下文要求；独立 worker 与官方 OpenDCC 的 ABI 关系。headless 不需 Qt 不意味着可在 GUI in-process 加载。
- NVIDIA driver 580.196.07、sm86、本机 CUDA 12.8.1（重新探针）；CPU/CUDA/OptiX 编译、加载、device selection 分列。Windows/macOS ARM/Intel、Metal/HIP 等上游声明及部署风险分列，非在本机实测。
- 审查主源码许可、第三方二进制的再分发/NOTICE、OptiX/CUDA、预编译库、OCIO 配置及资源来源。仅列事实/证据/待专业审查，不将 Apache 或源码可见等价为所有依赖可商用闭源打包。未获批准不得接受新协议。优先合理复用本机已锁源码/依赖；记录源码下载和构建预算。

输出 dependency inventory（版本/commit/SHA、路径、是否系统/随包/可选/许可、冲突、平台）、source refs、build plan、可重现脚本。登记 unresolved 缺项，明确哪些是 CPU blocker、哪些只 GPU/MX blocker、哪些正式分发 blocker。参照 0.6A.1 的源码治理合同为 Cycles 保存确切上游源码 tree、必需依赖 closure、build ID、原生工件和更新方式；本期在新隔离目录真实源码构建，不强制先把 Cycles Subtree 合入研发分支。选型通过后提交建议的 third_party/cycles 导入范围、锁、许可、patch 策略和合并验证任务，等用户批准再正式纳入。若用户本期另行批准源码合入，原版导入与定制 patch 独立提交，不能以合入代替实际渲染。

## 4. R03 — 真实 Cycles Hydra 隔离构建与设备确认

### 4.1 路线选择

Route A：优先利用正式 SDK 的只读 USD install 前缀构建独立 Cycles Hydra install；不改原有 bundle、CMakeCache、插件注册目录、系统环境、包锁；仅在新子进程中显式设置候选所需环境。若不兼容，保留原始编译/链接失败。

Route B：独立同一锁定 OpenUSD release/commit 的 SDK 和 Cycles 前缀（必要 CMake flags 为候选独立记录）；同版本不是同 ABI，必须核对依赖图及实际 mappings。可采用已审计 SDK 候选构建方法，不偷换正式版本。若须不同 USD release 或修改关键上游源码才能继续，先报告并请求批准；即使批准也只能单列独立对照，不能称原 26.11.1 路线通过。

先构建最小 Hydra CPU delegate（如果 upstream 构建安排 CPU/GPU 一体可一起编译但分别验证），再按实际条件验证本机 CUDA 和 OptiX。用独立 build/install 目录，固定 CMake toolchain、flags、日志、binary hash、编译/链接命令、pluginInfo 和依赖。不要自行编造上游 CMake 参数。维护单一可重放 build manifest；不允许把 CPU build 的成功扩展为 GPU 成功。

### 4.2 真正插件与真实渲染

- 检查 pxr.__file__、Usd.GetVersion、Build ID、pluginInfo.json 注册的真实 id 和库路径、renderer supported list、实际 dlopen；ldd/readelf/必要时 LD_DEBUG 和 /proc/PID/maps 捕捉已加载库，检查未混用两个 USD、TBB、libstdc++、OIIO、MaterialX 或错误 driver/toolkit。明确 system-driver libcuda 与工具包区别。
- 按锁定 API 使用实际 `usdrecord`、`usdview` 或最小 C++/Python Hydra host；确切运行参数由当前二进制 --help 和源码确认。只允许真实 Cycles delegate；如果现有 host 无法保存所需 AOV，可新建小型 C++ Hydra host，走真实 render index/driver/render buffers、等待 convergence，明确 host 不支持的项。
- 固定程序化 Box/Plane/Sphere、UsdPreviewSurface、灯、Camera；至少真实生成一张非空、有物体轮廓、可验证光照和阴影的 Beauty，包含真实日志、实际 renderer id、render settings、时间、尺寸和 linear 输出，PNG 仅预览。Storm 同场景基线比较。
- CPU、CUDA、OptiX 分开请求、发现、render 及验证结果。用户指定 GPU 时必须验证实际 device、kernel 工作（结合日志、加载库、设备活动/独立 PID 采样），不允许 silent CPU fallback；无法证实 GPU 计算则标 PARTIAL。不可用设备请求必须明确失败。默认生产设备另行决策。
- 不将 plugin discovery、源码编译、独立非 Hydra Cycles 渲染、单次 GUI 打开算作 Hydra 图像验收。后者可作为诊断但不能替代。

若 Cycles CPU delegate 无法加载/成像，在限时定位与最小有证据修复后停止依赖 Cycles 的 Gate，标 BLOCKED 或 FAIL，同时完成 handoff、源核对、传感器独立项；提交 blocker 和修复方案。不要自动安装 OVRTX、引入 Blender 或将 Storm 更名。OVRTX 需单独决策。

## 5. R04 — 标准 USD 渲染能力 fixture 与实际视觉/数值验证

构建小型自有标准 USD fixture（programmatic first），共用固定默认 y-up、m、24fps、可移植相对引用、稳定 prim 路径、默认 prim。每个子 fixture 只改变一个因素，有真 composed value、拓扑/边界/坐标 oracle 与 PNG 视觉检查。根据版本实际支持分别记录：
1. Mesh：quad/tri、normal（vertex/faceVarying）、UV、双面、法线方向、材质 assignment，实测通过或缺失。
2. UsdGeom primitive（Cube/Sphere等）和 Mesh 对照；不要为掩盖 renderer 不支持 silently conversion。若显式 tessellation adapter 则另记输入、损失及代价。
3. Subdiv Mesh：catmullClark 与 none 同 control cage，检查轮廓、边界和 crease；若库支持程度不明看实际 delegate sync。不得把 CPU 预细分当原生 Subdiv，除非作为明确可选路径单列。
4. BasisCurves：少量直线/曲线、width、不同控制点；确认实际可见而非 Mesh 替代。hair/material 专用能力不要求全部实现。
5. 引用实例/instanceable 或 PointInstancer：真实实例数、pose、prototype 映射，同一材质与有差异的情况；核查 ID 语义不能完全依赖不稳定 index。
6. UsdShade/UsdPreviewSurface：基础颜色、roughness、metallic、normal 等按实支持；导出不同粗糙度下光斑展宽、金属/非金属、基本阴影与受光对照，不追求某一艺术 reference 的像素完全一致。
7. UsdLux：Distant、Sphere/Rect 或实际支持类型，改变强度与位置；保留 camera、geometry，判断阴影和亮度变化。注明曝光强度/归一化/光源尺寸。
8. 动态形状及变换：至少两个 timeCode 不同的 xform/mesh points，渲染位置分别与解析投影 oracle 一致；sample interpolation 和真正 motion blur 分列试验。

测试采用低分辨率（如 320×180 或 512×288）和固定 seed/samples，至少一组 960×540 handoff 实际渲染。不得渲染海量帧，先小后大。提前固定 tolerance、有效像素 mask、采样数量/随机性、归一化方法和对照项；不根据结果回头降低门槛。对每个 scene 记录真实 renderer、frame、camera、color、设备、输出文件和结构 oracle。PNG 实际查看画面，不能只验尺寸/哈希。单一 PBR fixture 成功不宣称完整 Arnold 级功能。

## 6. R05 — MaterialX 与正式渲染材质路线

保护 0.4 的真实 MaterialX 候选示例、版本、网络、校验和视觉证据。正式 SDK 当前 Feature OFF 状态及分别独立 MX ON、Exec ON 的候选以已有锁为准。Cycles 的 MaterialX 查找与 Shader translation 需读源码。分开三条路径：
A. 原生标准 USD + UsdPreviewSurface：作为最低可交付材质基线，真实成像。
B. 锁定 MaterialX enabled 的候选 SDK（或 Cycles 独立构建中的实际 MX 依赖，ABI 一致）；使用同一 USD/UsdShade 材质网络，检查 NodeDef、Sdr discovery、RenderContext、输入输出、实际 Cycles shader 转译、受支持节点。若缺失、静默灰材质/常量、GPU 编译报错，明确不通过。
C. 仅用于未来能力探针：最小程序化 noise、roughness/metallic、织物级细节（procedural weave/noise或纹理生成器），同一几何下以颜色/法线/粗糙度变化与光照对照、有可见小尺度细节。先确认实际节点支持； unsupported 明示，不伪装成全 MaterialX 支持。

不引入真实织物外部贴图。若需 texture 则代码产生、保存 seed 和色彩空间、纹理引用、程序来源；将「烘焙程序纹理」与「实时/原生 MaterialX 求值」的结果独立。适配损失/分辨率/设备/成本记录清楚。既有 Storm 材质成功不等价于 Cycles 成功。若 MaterialX 候选需要 Feature 组合编译，不改变正式 SDK；独立联合实验仅有明确利益和批准时作单列，完整回归留后续。

## 7. R06 — Camera、AOV、线性色彩与渲染验证合同

### 7.1 统一 camera / light / color

固定实际 USD Camera 的 world transform、投影、focalLength、horizontal/vertical aperture、clipping range、分辨率与 pixel aspect、conform policy、timeCode、exposure/DOF/motion shutter。确认 USD 中 focalLength/aperture 的单位和物理转换，不凭 Blender camera 参数猜测。解析算出已知标靶点的投影位置，与图像轮廓/物体中心验证；变换与相机的 basis/handedness 要在实际组合 Stage 回读。

先有 pinhole / DOF off 的投影基准，再真实测试不同 fStop/focusDistance 下前/后标靶模糊（焦平面相对更清晰，记录 edge contrast 或 PSF 近似）。运动模糊与仅渲染不同时间点区别；如可用，按固定 velocity / shutter 试验，缺失不伪造。

保存原始 linear HDR 输出（prefer EXR；选择实际 host 支持格式并说明数值精度、单位、通道；8-bit preview 不能冒充 linear EXR），OCIO 配置路径/版本/hash、display/view transform、exposure、premultiplied alpha、tone mapping、gamma。PNG 作为同一 linear image 的派生预览，记录转换。不能用后期人工修图通过门槛。明确 denoise ON/OFF，并保留至少一份未降噪参照。

### 7.2 AOV 能力与独立 oracle

从真实 delegate 列举支持的 AOV/descriptor/format/输出设置与渲染 buffer；实际请求并保存：
- Beauty / color：HDR 有限值、背景/alpha/物体覆盖、非全黑/全常量、光照响应。
- Depth：线性 camera z、欧氏 ray distance 或 normalized depth 的具体定义、metersPerUnit、clip/background 和 invalid mask。用正面平面中央/偏轴、已知距离和第二深度平面解析区分 z 与 ray distance；不可从 RGB 估计深度。
- Normal：world/view space、正/反面、归一化、背景定义；用轴对齐和倾斜平面解析验证。不得以 mesh normal 数组冒充真实 AOV。
- Object / prim / instance ID（实际支持名）：背景/无效值、稳定映射至 prim path/instance id、相同对象跨帧映射；不得以手写 segmentation mask 冒充实际 renderer pass。
- 可用的其他 pass（如 albedo、motion vectors、cryptomatte）：P1/P2，如实。无实际 AOV 支持时记录 unsupported/blocked 及影响，必要的小 Hydra host 单独诊断区分 host 与 delegate 限制。

保存原始数组、EXR channel listing、值域/有效像素、映射、统计、可视化预览和数值 oracle。对 AOV 分项给出实际 pixel/plane tolerance（例如无 DOF 低噪声场景有效内部像素位置误差约 1–2 px、深度误差以场景尺度为基础预先设定；不以边缘抗锯齿要求分割完全一致）。所有阈值在首次正式测试之前落盘。跨 renderer 颜色与 sampling algorithm 不同，不要求逐像素匹配，重点为对象身份、几何、单位、可见性、投影和语义。

## 8. R07 — 真物理轨迹 → 标准 USD → Cycles / Storm（P0 必验）

### 8.1 审核通过的两期真实输入及首选版本

原始根 `.lab/physical06a/world.BTGVLpa2`，精选交付 `reports/phase-0-6a/world/`。现有 `handoff.json`：
- run nt4 (Newton CUDA)，revision `65e5f037afc66247f731b7c1ae4d667798d52e853a873903bc5754d1165a8923`，camera `/World/Cameras/Front`、960×540、focalLength 45、aperture 27×15.1875，published=false。
- `A.usda`、`APatch.usda`、`APartial.usda`、`AVisual.usda`、`A.json`、`A.review.json` 原始闭包；`motion.usda`、`snap.json` 来自 nt4，实际 481×2×13 FP32 状态、dt=1/240s、24 fps、frame 0–48、step 0–480，每 10 step 取样。
- `quadrants.usda`、`q-exec-cuda-2.bin`、`cloth.usda`、`cloth.json`、`softstiffdrag.usda`、`softstiffdrag.json` 全部按旧 handoff + local-files SHA 核对。
- Newton 原 0.6A 的旧 Genesis 轨迹仅为历史证据，不重做它的 bake 作为主线。
- **0.6A.1 主线 Genesis 输入**：`.lab/physical061/jobs/SOURCE_PRISTINE/` 下 `handoff.json` 的 10 项实际文件（A.usda/APatch.usda/APartial.usda/AVisual.usda/motion.usda/snap.json/A.json/gs4/session.json/gs4/states.npy/gs4/verified.json）；同时核对 `A.review.json` 与本期完整 source/receipt、原 local-files.json/manifest。revision 与 Newton 相同但 run/solver/build identity 不同。真实 gs4 状态 SHA `380e56dd2fd042d53b84c8b075ae789b8919918f9df6709c9b7d93bedbce5de4`；motion.usda SHA `19c0233bb0eda0946fe3756c3b2ee480eeae2e2871774e71f6844567d2a8c54d`；三套已测版本均一致。SOURCE_CUSTOM 的 Storm 四帧为已知真实历史对照（`reports/phase-0-6a-1/comparison/viewport/`）。不可仅从相同 motion SHA 推断 backend identity 相同。
- 本期真实导入时复制经过核验的 stage closure 到新目录，记录 original root/variant/project/revision/build/run/step/timeCode/hash，并显式映射新工作目录；旧 snapshot validator 可能校验 project==root.name、父路径 manifest 和固定 gs4/481 shape。不能通过编辑冻结 manifest、伪造 project name 或跳过校验改名；先在原始只读 context 验证完整 receipt，再用明确的新 wrapper/搬移 manifest 记录复制及独立 oracle。若本地证据缺失或不符，须按 R01 保护和本地锁重跑新 job 并重新出 manifest，不冒充旧 SHA。

### 8.2 R07a：Newton 对照（实际旧轨迹）

同一 `motion.usda`/source closure，至少 timeCode 0、8、24、48（旧 Storm 已有四帧）。真实读取每个 pose/velocity/quaternion/原始状态对应 step 和时间，验证矩阵、orientation、物体 path、geometry bounds/相机投影、接触后位置合理；使用 actual Cycles Hydra 输出关键帧并与原 Storm 对照。不修改相机去掩盖映射错误。必要新增可移植 render settings layer，不能改原场景或运动样本。至少检查两个 movement frame 和接触后 frame，排除静态重复图。记录渲染器是否消费 guide/proxy（应按 purpose 排除 collision guide）。

### 8.3 R07b：本地源码版 Genesis → 同一标准 USD → 真实 Cycles（P0）

0.6A.1 已经完成真实 Genesis gs4→snapshot→motion.usda→USD 独立回读以及 SOURCE_CUSTOM 的 4 帧 Storm 验证。**本期优先复用已经验证且冻结的数据，不重复源码编译、不借用旧 Newton pose、不人为生成运动。** R07b 以 SOURCE_PRISTINE 的真实 0.6A.1 handoff 为主，额外验证 SOURCE_CUSTOM 的 manifest 与 motion 同 SHA，实际渲染至少一组定制版代表帧（不能把相同文件字节但不符合 identity 的产物当定制版；可用完全相同 render 参数，比较可见性/geometry/pose，不将噪声差异当物理变化）。WHEEL_REF 可用于对照，不代替本地版本。避免三版本全量重复 render。

- 独立复核原始 gs4 session + states.npy + verified.json + snapshot-v1：source revision、build ID、backend/runtime/device/solver identity、run_id、projection/hash、step/seconds/timeCode、stable path、position/orientation/velocities、contact metadata、shape/dtype/bytes/hash。0.6A.1 snapshot 固定 481×2×13、49 帧、4 个浮点四元数、240 Hz、24 fps。检查 SI Z-up → A stage Y-up、wxyz/xyzw、quaternion basis 四元数归一、角速度单位、source closure、test-only approval；源状态无副作用。
- 在新 fixture root 用标准 pxr 读回复制的 motion.usda，验证 composed attributes、source identity、时间样本与 49 帧原数组一致；已经有独立 USD bake 的证据，不强制重做整个 bake。若新增层只用于 render settings，相机/灯与 render 设置明确，不能改原 geometry/pose 来掩盖 renderer 缺口。实际同一 source closure 在独立 OpenDCC/Storm 读回代表帧（如 0/8/24/48），并以真正 Cycles Hydra 渲染同源动作的 0/8/24/48（至少初始、运动、接触后有实际成像及解析投影 oracle）。实际 camera `/World/Cameras/Front` / 960×540 / 45 / 27×15.1875 按 USD 回读，不能仅照搬 Newton 元数据而不验证。
- 至少一次实际 solver 已关闭后独立渲染，证明标准 USD scene 不依赖模型、solver/GPU context、JIT 或 AI 服务仍可执行。若主线新 worker 需生成新的状态，仅在 R01 通过的隔离本地原版环境，核对 true source/build/device，产生新 run_id、bytes/hash/new bake、同一新数据做渲染。
- 关注 source/camera/时间偏一帧、stage frame vs step、物体 path/ID、背景/遮挡、collision guide/proxy 排除、材料/法线和实际碰撞 pose，不能通过不同场景替换掉真实数据。对齐结果为渲染消费与投影正确性，不代表 Genesis 碰撞穿透已改善或工程精度。
- P0 Gate 必须在本地 Genesis → 标准 USD → 真实 Cycles 关闭；Newton 仅作跨后端对照、已有 Storm 仅作原生预览。未能证明实际本地后端来源时不能算通过。

### 8.4 R07c：变形探索

实际 Newton cloth 和较硬带阻尼 softstiffdrag 已有研究数据，选择 rest、load/deform、unload/recovery 有明显变化的真实样本，核对 points、faceVertexCounts、faceVertexIndices、extent、时间、双面、法线及保持 topology 的原始数组。对原真实 USD 路径渲染不少于两帧，避免用人工变形 mesh 替代。仅表示 renderer 能消费该变形；不声称 Genesis 实现了同等软体功能或材质已标定。Genesis PBD/FEM NOT_RUN 保持，非本期重做全部 solver 的任务。

## 9. R08 — OpenExec / Quadrants → Cycles 实际渲染组合

### 9.1 OpenExec 普通 baked USD（不是 direct Hydra）

复查 Phase 0.5 frozen inputs/outputs，原始 `.lab/compute05/run.vhcwc2lu/S0.usdc`、`S2.usdc`，必要时 S3 或 marker 对照和普通路径 base-S0/base-S2；读取 0.5 output manifest 和 0.6A `local-files.json`，验证真实 Exec 来源。相同 closure、camera/灯、固定 render settings（若无 camera/灯，只用独立 test layer 加相同相机和光，不更改原 geometry）。

至少实际渲染 S0/S2 变化，对 composed geometry、点/extent/轮廓、真实 width 与投影变化做 oracle；无关参数场景若同 geometry 则 render 几何一致（非逐像素随机值）。明确这是 Exec→标准 USD bake→Hydra→Cycles；0.5 direct Hydra custom computation BLOCKED 未因 Cycles 渲染而变成 PASS。普通 path 优先保持可用对照。

### 9.2 Quadrants typed output → standard Mesh

核验 0.6A 的实际 `exec.json`、bridge-*.json、`q-exec-cuda-2.bin`、`quadrants.usda` 及 source/closure，保留原 wheel 来源对照。**主线用 0.6A.1 SOURCE_PRISTINE 的实际输出**：`.lab/physical061/jobs/SOURCE_PRISTINE/` 的 `exec.json`、`bridge-cuda-warm.json` 及 `bridge-*.json`、 `q-ordinary-cuda-0.bin`、`q-ordinary-cuda-2.bin`、`q-exec-cuda-0.bin`、`q-exec-cuda-2.bin` 等已登记 bytes、实际相关 worker receipt 与 source/build manifest。按实际文件格式/端序/单位/shape/source 独立解包，与原点和解析公式验证。从真实 output points/indices 生成新标准 USD Mesh 或按原正式 bake 方法适配（0.6A.1 不要求已存在同名 quadrants.usda），检查 topology、extent、法线、材质、宽度和投影。必要加入相同相机/灯。真实 Cycles 渲染至少两个有效参数版本及 plain/Exec 对照；不得误称旧 0.6A 的 Mesh 为本地原版产品。可取 SOURCE_CUSTOM 同一小输入作来源/输出对照；如原 Mesh shape 不同，明确提取/映射规则。

至少在资源可控时用 R01 通过的独立 SOURCE_PRISTINE 环境执行一个实际 q worker 输入，核验新 build/manifest/cache/receipt，再与对应旧真实数据的渲染对照。保存冷/热 JIT、分配/上传/算子/同步/复制/打包/USD bake/加载/render 各时段，注明哪些为既有证据、哪些为新测量。小数据不以 GPU 更快为预设。分开说明 Exec computation cache、JIT cache、typed result identity、renderer resource cache，禁止跨 revision 无校验复用状态。无直接 C++ API、零拷贝/shared GPU buffer 不阻塞标准 USD 路线。

## 10. R09 — Genesis Camera 感知与 Cycles 对齐（P1 研究）

先复核 0.6A static 和 0.6A.1 三版本实际 `sensor/sensor.npz`、`sensor.png`、`isolated-camera/`、camera.py、depth/ID 原数组/receipt；不能沿用原图称动态同步。0.6A.1 附加严格边缘对齐三版本 147/14400 不一致为已知 FAIL，最低中心/偏轴深度与 ID 检查通过。先重现/分析原严格测试（使用新隔离环境，不重新写旧缓存），报告该历史门槛的状态；定位是对相机投影、render pixel coverage、边缘 mask/抗锯齿、depth/ID 定义还是其它原因，不能凭结果猜测。新跨渲染器对齐测试须**事前声明**共同有效区域、mask/边缘容差、相机内外参、深度 oracle、对象 ID 映射、同时间对照的验收门槛；旧严格结果和新用途相关结果始终并列，不能事后修改标准制造“147 个像素已修好”。

用当前锁定 Genesis camera API/实际 renderer（Rasterizer/Nyx capabilities），在经过 R01 写保护及来源核验的 SOURCE_PRISTINE 独立 worker 使用 R07 同一物理 fixture/投影、真实 step 和相机：
- 用相同源 camera world pose（含 Y-up↔Z-up 变换、lookAt/up、forward、near/far、aspect/vertical or horizontal FOV、lens sensor、pixel center、row direction）、同分辨率（先 160×90/320×180），相同 source revision、step/seconds/timeCode。若 Genesis camera 的模型无法精确对应，记录 projection limitation，不制造吻合。
- 保存真正 camera render RGB/depth/segmentation buffers。先静态已知平面（中心/偏轴解析值），然后至少一个初始与运动/接触后真实 step；必须证明是在物理 scene state 的对应时刻采集，不能将 renderer frame 与另一个任意 solver 状态比较。重新跑锁定 scene 时输出新 run_id/实际轨迹；其 USD bake 用同一 runtime snapshot 做 Cycles 对照。
- 对齐 camera projection、轮廓/遮挡、物体 ID 到 stable USD path、depth type (camera z / ray distance)、单位、有效 mask、背景值及时间。使用实际 Cycles AOV（若 R06 unsupported 则明确缺对应 pass，仅比较可验证轮廓/投影）；不要求 RGB 像素相同，光照/材质/传感器 rasterization 与 path tracing 不同。
- 不将单镜头相机实验宣称完整传感控制闭环。Cycles 只作为可选高质量感知/成像数据提供者；控制 loop 使用实际能够满足频率的 sensor 后端，camera data 不写 USD customData。记录数据存储与 timestamp/provenance 合同。

Nyx 为可选研究；先核实实际锁定接口、额外依赖/许可/预算，不自动下载安装。明确 Rasterizer 与 Nyx 的真实能力区别。IMU/Contact/Raycast/ROS2/Gym/工业 LiDAR 不在本阶段重做；记录接口未来兼容问题。

## 11. R10 — Runtime/GUI、Render Job 及 GPU 资源共存

### 11.1 最小独立 Worker，不替换正式 host

独立 Render Worker（实验脚本/小程序，不全量引入 Provider）与现有 managed runtime/IPC 方式兼容；只读 USD closure → job → artifacts。GUI 主线程不执行 Cycles/Genesis 模型推理或长时间渲染。新脚本使用明确 argv、不拼接不可信 shell、受控路径/环境、独占 job root、stdout/stderr 区分。Artifact manifest 原子完成标志，不完整输出不可作为成功产物。无通用恶意沙箱保证。

验证独立 worker 在正式 GUI 开启时执行实际 render，原生 Stage/Viewport/Timeline 保持响应，能打开回读同一 USD、展示经过校验结果；不是要求正式 OpenDCC 内嵌 Cycles。若 ABI 真匹配且风险有限，可在隔离的临时 OpenDCC 环境探测原生 delegate 列表/实际 draw（不修改正式安装），分列 in-process 成功/BLOCKED/NOT_RUN 与独立渲染成功。用户不需要本期制作完整 UI、render panel 或产品插件系统。

提出 0.6B 可复用的最小合同，先以实测 JSON/typed dataclass/schema 支撑：
- RenderBackend identity: backend ID、version/commit、Build ID、USD SDK ABI、device type/index、driver/toolkit、supported capabilities & version、settings schema。
- RenderJob: request/job ID、project/revision、source closure digest、physics/compute source variant、真实 source/build/manifest digest 与 snapshot receipt（静态无 backend 标 N/A）、snapshot/run/step/timeCode（或静态）、source/snapshot file refs、camera path/policy、resolution、settings、samples/seed、requested passes、color config hash、device、resource budget、deadline、cancellation、owner、policy、output schema。
- RenderArtifact: job & render backend identity、physics/compute backend build identity 及实际输入 receipt、source closure/revision、actual device、camera/time metadata、completed/error/cancelled、effective settings、actual passes/unsupported、channels/semantic/units/pixel mask/orientation、images/arrays/logs URI+sha256+size、elapsed wall/CPU/GPU/peak RAM&VRAM、provenance/publish flag。
- Error examples: INVALID_REQUEST, STALE_REVISION, INVALID_ARTIFACT, UNSUPPORTED_PASS, UNAVAILABLE_DEVICE, ABI_MISMATCH, CANCELLED, DEADLINE_EXCEEDED, BACKEND_LOST, RESOURCE_EXHAUSTED。实际代码不必使用固定候选名字；区分由 host 检测与 backend 提供。不能将失效 job/partial 暴露为可发布结果。

### 11.2 资源实验计划

先单独 baseline（GUI/idle、无其它负载的 SOURCE_PRISTINE solver/Quadrants、Cycles CPU/GPU，各重复若干次），再有界顺序执行受校验的本地 Genesis/Quadrants 与渲染：同 source 不同 job 独立进程，实际 GPU 负载、释放、后续 worker 启动。**顺序共存稳定是 P0；并行属于明确受限能力**。先估计 VRAM/系统资源，预留桌面 GUI 和驱动 headroom，用户已有 GPU 任务优先；阈值与最大运行/并行时间事前写入 limits。不要刻意制造 VRAM OOM 或影响桌面。

有设备证据且余量足够，再运行短小并行实验：本地 SOURCE_PRISTINE actual Genesis CUDA rigid stepping 和 actual Cycles GPU render 同 GPU 不同 PID，另测本地 Quadrants 批量 GPU kernel + Cycles GPU，明确其 LLVM/Driver JIT/Torch 动态库、Cycles CUDA/OptiX/其他库的隔离、各自 manifest、实际 device 与子进程清理。两者独立设备选择与正确性检验；同时开进程不等于同时执行 GPU kernel，要有重叠采样/时间戳。另测试 GUI 心跳、事件处理和基础 IPC（旧命令/原超时门槛），记录 frame/update latency、响应、CPU、RSS、进程组和全卡显存/利用率；可用 per-PID 显存优先，区分整卡峰与进程峰。保留冷 start/JIT/compile 和热重复，不将冷缓存等价于完全未编译。

中止、有限超时、异常退出后显存/进程回收、GUI 仍响应、独立资源 owner；仅取消/终止本期 worker 进程组，不杀用户进程、不 reset GPU、不改系统 daemon。不承诺不可抢占 kernel 可即时停止。测试 renderer 缺失、设备不支持、stale/bad input、子进程消失、输出未完成，重新运行成功后保留首失败。若并行显著影响 GUI、资源无法保证或不可用，推荐顺序策略并给实际数据；不能靠延长旧 IPC timeout 得出通过。完整租约接管/GUI 先断开、全场景并发压力与正式 scheduler 留后续，仍保留 0.6A PARTIAL 的风险。

## 12. R11 — 验证、失败、历史回归与性能证据

预先声明 limits、fixture specs、测试清单、预期 exit/status；每个测试保留 command、版本、输入输出 digest、真实返回码、stderr、原始数组、性能与视觉证据；失败留存首次与修复后的独立 job。不要用无限重试、放宽阈值、替换 scene 或只看图去掩盖错误。遵循项目 E01–E12 分类。

最低新增负测：
1. 可控环境无 Cycles plugin / 错 renderer id / 错 ABI 前缀，拒绝并识别错误，不 fallback。
2. 请求不存在 GPU、unsupported render pass、缺数据依赖/错误格式，检测并返回独立状态。
3. source revision 不匹配、错误 step/timeCode、错 camera、wrong object identity、source closure 改动、错误 sha256/截断 shape、非法路径/不完整 artifacts；拒绝旧结果消费。仅测试本期安全受控夹具，不能将 path guard 称为完整沙箱。
4. cancel/timeout/worker lost，确认未发布未完成产物、无残留该 job 子进程，重跑成功、源无污染。
5. 复用不同 scene 或后端的输出，拒绝错误缓存。真实负测用同版本官方/本地原版/定制版 manifest 对换或错误 snapshot receipt、错误 build ID/缓存来源（不污染冻结环境）。即使三者 motion.usda SHA 完全一致，也不能默默互换 provenance；明确有授权的内容等价对照与错误身份输入区别。固定 settings 重复渲染（考虑随机噪声/非位精确）、控制样本变动验证，不把同一张图片当作所有帧。

回归：
- 按仓库实际方式运行原 pytest（0.6A 日志 202 passed、0.6A.1 合并后 222 passed 为历史证据，不能当本次新结果）；新增真实输入/合同/验证测试独立统计，独立 GPU 探针不计作 pytest。
- 重跑已有 Phase0.2 原生 build/release/ABI 检查、Phase0.3 IPC/GUI、Phase0.4 Geometry/MaterialX（正式环境 feature OFF 的预期 exit 和候选正常分别）、Phase0.5 Exec 熔断/求值/标准 USD、0.6A/0.6A.1 的模型/物理/桥接/本地源码身份要点；优先已有 recheck 脚本且在新目录输出。对本期无变更的本地源码构建不要求重新编译三套 wheel，不重复 63+18 全矩阵；至少实际来源守卫及对应关键新 job，源/历史清单全量校验。若本期改变 solver 或计算适配层、runtime lock/ABI，则相应全量回归，不能用未修改源码为理由忽略真实改动。保留 0.6A 限定范围，不误报所有进阶物理经过新实测。
- 若时间/硬件导致未能完整重跑，明确已跑/未跑、原始日志、剩余 Gate 的阻塞，不得复写旧脚本来跳过失败。若中断，记录实际退出与补齐续跑清单（保证全分母）。
- 所有四期历史清单在结束前重算 SHA-256、交付路径与原始 evidence index，正式 release / Native SDK binary hashes，两棵源码树与进场 git dirty 比较，复核旧 0.6A 与 0.6A.1 环境和证据的 path inventory、cache hashes/size/mtime，确认未新增保护偏差。保留历史六缓存例外的接受状态；不得生成新摘要来适应旧文件变化。
- 性能报告分为 build time/disk、cold startup/compile/JIT、warm generation/render、GPU upload/readback、resolution/samples、CPU/GPU device 和 renderer、solver/device/step、传感/渲染同步、GUI。报告样本数，少量样本不可泛化稳定排名；相同 workload 才可比较。必要指标标“不支持测量”而非猜测。

## 13. R12 — 架构决策与 0.6B handoff

交付对照矩阵，研究完成与产品能力分列，按 CPU/CUDA/OptiX、实际 Hydra、native GUI 与独立进程、Mesh/Subdiv/Curves/instance、PBR/MaterialX、DOF/time/blur、Beauty/Depth/Normal/ID、Genesis/ Newton trajectory、OpenExec/Quadrants、传感器对齐、资源、部署许可、其他平台与维护成本逐项列 PASS/FAIL/PARTIAL/BLOCKED/NOT_RUN。每项附可复查 evidence、条件、限制、影响。不要只列「Cycles 支持 USD」。

ADR 给出 Adopt / Limited / Defer / No-go 推荐，至少回答：
- 是否选择 Cycles Hydra 为正式 DCC renderer 候选？以何 commit、SDK、device、必要 features、分进程和 ABI 关系？是否仅 CPU 暂过/GPU 待修，是否可维护/发行，哪些必须先解决？若选用，提出独立 third_party/cycles Subtree 源码集成/锁/构建与最小定制任务（参照 0.6A.1 的已验证路径），由用户决定是否在 0.6R 后、0.6B 前安排短小源码整合。不要在未经批准时自动合入/切换正式依赖。
- Storm 继续交互预览，Cycles 负责高质量 DCC 成像，Genesis Camera 供传感；是否确实需要 OVRTX？只有已证明需求或 blocker 才提出独立审批。不推荐正式同时维护多个 DCC renderer。renderer-specific settings 与标准 USD 权威源如何解耦？
- 0.6A.1 本地 SOURCE_PRISTINE Genesis World + Quadrants 是否完成其自身的状态→USD→Cycles/Storm？是否仍为首选 Limited？SOURCE_CUSTOM 是否与其兼容、两项诊断补丁是否需要长期保留？旧缓存例外是否已批准、实际隔离/来源守卫是否满足？Newton 为备选且带有 0.6A 已验证的实验范围；明确接触穿透、启动成本、许可、其他平台、关节/软体的补验与风险。不得静默改变求解器。
- OpenExec → Quadrants → USD → Cycles 的有效边界、普通算法优先、文件拷贝代价与未来是否值得做 SceneIndex / direct GPU / compute batching（根据实测，而非强需求）。
- 0.6B 的 World SDK/Capability Registry/Provider/Backend/Build ID/Artifact/物理 authoring contracts 所需最小字段；SDK 不依赖 renderer/Film/GUI 类型。真实 sensor/action/time/publish/revision 边界、项目自由 USD 结构与后续内部插件扩展接口，仅写可由实验支撑的合同。不预建完整 registry/Agent。
- 必须补验的 P0 blockers、有界降级与用户选择。0.6B 前由用户确认选择单一正式 solver 和 renderer（或明确 Limited/暂缓某后端的方案；不能用未知能力当 READY）；尚无足够证据则先提交修复/候选批准请求，不自动进行下一 Phase。

## 14. 研究 Gate 与退出标准

| Gate | 研究交付最低要求 | 能力边界 |
|---|---|---|
| R01 | 四期基线、两棵 Subtree/实际 build identity、新旧 handoff、Git/SDK/证据完整性、先验运行环境保护 | 旧缓存事故如实保留；未经认可/未验证写保护不运行旧物理环境；不越权冻结 |
| R02 | 真实锁定源码、依赖/许可/ABI、资源计划 | 其他平台、分发条件分别 |
| R03 | 实际 Cycles Hydra 构建、加载、真实 Beauty；CPU/GPU 分开 | GPU fallback 不算 GPU PASS；全路径失败则 P0 blocker |
| R04 | 同一真实 USD 几何/材质/灯光/实例/时序矩阵、像素对照 | Subdiv/Curves/instance 分项，不把 conversion 当原生 |
| R05 | PreviewSurface 基线、MaterialX/程序化材质实际尝试 | MX 未通过明确；不换正式锁 |
| R06 | camera/time/color、DOF、真实 AOV 与数值语义 | 缺失 pass 不伪造；AOV 不能仅据文档 |
| R07 | 0.6A Newton 原 bake + 0.6A.1 SOURCE_PRISTINE 自身真实状态→USD→Storm→Cycles，SOURCE_CUSTOM 代表帧；变形探索 | 本地源身份必验；Newton/官方轮子/Storm 不替代 Cycles 成像 |
| R08 | 真 Exec bake、0.6A.1 本地 Quadrants typed output mesh 的 Hydra 实际渲染与变化对照 | 旧官方轮子结果仅对照；bake ≠ direct SceneIndex，更不等于零拷贝 |
| R09 | 本地 Genesis 原生传感器和同相机/时间对照尝试、旧 147 像素边界限制定位 | 不改旧门槛；动态/静态、RGB/depth/ID 分开；Nyx 可 NOT_RUN |
| R10 | 独立 worker+GUI 响应、顺序设备共存、受限并行试验及回收 | 并行受阻推荐顺序；无正式产品 IPC/沙箱承诺 |
| R11 | 负测、历史回归、新旧源保护、性能和证据摘要 | 如有中断准确列分母，旧日志不是新实测 |
| R12 | 决策矩阵/ADR/接口 handoff、用户审批路径 | 研究不等于单一正式 backend 已冻结 |

验收：每 Gate 必须表示研究执行状态 + 实际能力状态＋真实命令/返回码＋证据＋条件＋限制＋下一步。P0 关键链路未测/失败不能给无条件通过；可完成研究并建议 Limited/Defer，但必须清楚标 P0 blocker，不能自动进入 0.6B。P1/P2 未通过不是自动否决所有 renderer/solver。所有输出以日志和真实文件为准，不承诺未实测的跨平台能力、工业级传感器或物理真实性。

## 15. 目录、交付、复现与结束条件

按实际仓库结构最小新增，不覆盖 0.6A.1/0.6A/0.5 交付。建议：

```text
experiments/render06r/
  README.md                    # 入口、依赖锁、实际构建/运行/重放
  locks/                       # source refs、依赖、ABI、toolkit、CMake
  limits.json                  # 先于实测确定预算/验收
  fixtures/                    # 程序化生成器及 spec，不含外部资产
  ...                          # real render host/worker、转换、验证、资源探针
tests/test_render06r.py         # 实际新增可重复验证，不把 mock 计为成像
.lab/render06r/
  <unique-run-id>/              # 新独立 job root，编译/原始结果/日志
reports/PHASE_0_6R_REPORT.md
reports/phase-0-6r/
  entry, refs, dirty, freeze
  inputs.sha256, gates, platform, sources
  protection/                  # 旧缓存例外、先验隔离/旧路径 before-after/真实新缓存
  backend-identities/          # 本地物理/compute 与 Cycles source/build/receipt
  *.log, *.time
  fixtures/                    # 精选可移植输入闭包或清晰本地索引
  renders/                     # 实际关键帧、缩略图、必要小 EXR/AOV及 manifests
  comparison/                  # oracle、真实数值、性能、可比图
  regression/
  local-files.json             # 原始本地证据尺寸+SHA-256，避免索引缓存
  delivery                     # 受控 Git 白名单，含 checksum 自身
  checksums.sha256             # 保护其他交付内容，不递归自哈希
docs/architecture/RENDER_BACKEND_COMPATIBILITY_MATRIX.md
docs/architecture/RENDER_JOB_AND_ARTIFACT_CONTRACT.md
docs/architecture/RENDER_SIMULATION_INTEROP.md
docs/decisions/phase06r-renderer-assessment.md
docs/learning_notes/phase-0-6r-rendering.md
```

报告必须包含：
- 汇总研究 Gate 及 P0 blocker；能力分项完整分母和真实失败、限制，不把源码调研、import 或 plugin discovery 冒充成像。
- 构建 command/lock/实际 binary 和 mappings，真实 renderer/device 身份、环境/资源；明确校验的其他平台仅为声明。
- Cycles CPU/GPU 独立 Beauty 暖/冷数据和 AOV 支持表；同场景逐项图像/解析数值对照；关键帧 visual contact sheet 可追溯原 PNG/EXR。
- **本地 SOURCE_PRISTINE Genesis 与 Newton 自身真实轨迹各自完整链路、SOURCE_CUSTOM 代表对照、OpenExec bake、本地 Quadrants output、传感器相机与时间、来源/缓存保护**；旧 147 像素边界和旧 Numba 缓存偏差分列，未做项明确，不能混用名称。
- 进场/退出 checksum、当前 Git 状态、冻结授权，生成物文件路径与可重复执行入口（从新 job root、不修改历史）、本地证据索引及精确版本。
- 对后续正式物理/渲染器的建议、备选触发条件、许可证/平台风险、0.6B 合同候选、需要用户批准事项。保存当前阶段所有首次失败日志及修复；
- 交付结束后停止，不自动实施 0.6B，不启动真 Harness、不做旧沙发、不更名产品、不提前注册正式依赖。

请先执行 R01，回报实测基线、上期历史缓存例外及本期只读/独立环境实证、待批准的资源和 Git 冻结事项，再按门槛继续。若用户尚未授权某项变更，保持原状并先完成无依赖的其它研究。最终报告以实际成功、失败、阻塞、未运行和使用范围为准。
