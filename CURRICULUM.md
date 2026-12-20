# Hitchcock 学习与研发 · v0.3

本期优先学习运行时集成和 Agent Harness。验收编号以[路线图](ROADMAP.md)为准。每个专题先做小型探针，保留失败记录、代码、环境指纹与复现命令。

| 阶段 | 学习问题 | 练习和证据 |
|---|---|---|
| 前置调查 | 旧环境的 Python、原生 ABI 和上游依赖有哪些约束？ | 检查冻结清单，画出环境和进程边界，核对 SDK 依赖与许可 |
| 1 | 如何管理 Python Runtime、uv 与依赖隔离？ | [无全局工具启动、两套解释器、独立锁和 SDK 离线探针](docs/learning_notes/v03-phase1.md) |
| 2 | 如何管理进程、服务发现和 JSON-RPC？ | [同一请求走两种传输，测试超时、取消、崩溃与复用](docs/learning_notes/v03-phase2.md) |
| 3 | 如何接入 Strands Agents SDK 和 OpenHands 源码？ | 通过本地源码运行各自最小示例，核对导入来源与升级步骤 |
| 4 | Agent Registry 如何连接不同框架？ | 配置和 API 注册、延迟实例化、Agents as Tools、真实编码任务 |
| 5 | 如何验证 Agent 驱动的程序化创作？ | 复用下方 OpenUSD 01–04 的知识，生成带抽屉书桌并独立检查 |
| 6 | 如何使 UI、Provider 和通信层可替换？ | 增加样例组件、替代调用入口、传输契约测试，说明 gRPC 架构与迁移 |

## 旧 OpenUSD 学习专题

下方 Phase 00–10 保留旧编号，独立于 v0.3 实施顺序。旧 [Phase 00](reports/phase00/bootstrap.md) 为 PARTIAL，另见[局部提示实验](reports/phase00/prompts/README.md)。旧计划中的 NVIDIA USD Content Agents 工作等本轮六阶段通过后重新评估。

## Phase 00 — Environment & Renderer Bootstrap
- 学习：源码结构、Python binding、Hydra 插件发现、usdview/usdcat/usdchecker/usdrecord；CMake、动态库 ABI。
- 实作：审计 Ubuntu、RTX 3080 Laptop 16GB（以实测为准）、驱动、Python/uv、编译器、FFmpeg；锁定版本。源码构建 USD Imaging/Storm，最小 pxr 脚本生成包含网格、材质、灯光、相机的 fixture；Storm 查看与输出图像。独立 ovrtx/ovstage 环境输出同一场景；无法运行时调研最小 Kit fallback。启动 R-CYC 与 R-EXEC，Warp CPU/CUDA smoke test。阅读 USD Content Agents、NVIDIA Skills、USDCraft 源码与 AGENTS.md，选择可借鉴内容，本专题限源码与局部探针，产品集成另行评估。冻结 DC-00 基线，执行最小参数化资产任务，再建立版本化 API Knowledge Pack；审计 types-usd、NIM 可用性及费用（调用须批准）。
- 验收：环境清单、真实命令/日志、最小场景和 Storm 视觉证据；RTX 实测结果或明确 blocker 与替代路线。Cycles/OpenExec 独立报告，不因其失败把主线永久阻塞，也不记为 PASS。

## Phase 01 — OpenUSD Fundamentals
- 学习：Sdf.Layer/Path/Spec，Usd.Stage/Prim/Attribute/Relationship，UsdGeom，Gf，Vt，坐标系、单位、metadata、TimeCode。
- 实作：直接 USDA 与 Python 生成结构等价场景；CRUD、遍历、属性读取、矩阵/四元数、时间采样。用 usdcat 查看文本和二进制差别。
- 验收：完成知识包最小探针、DC-00/01/02 对照；结构及 composed 值相等测试，不要求文本逐字相同；相机和单位一致、Storm 画面正确。

## Phase 02 — Storyboard & Composition
- 学习：Sublayer、Reference、Payload、Variant、Instancing、EditTarget、Override、composition strength。
- 实作：写 The Study 文字分镜、角色意图、动作时间轴；白模包括室内、桌椅、书架、书、人物占位符及摄影机。独立 layout/camera 层；示范引用、按需加载、变体、回滚、属性来源查询。导演确认构图和动作节奏。
- 验收：10 秒白模预览；修改桌子或摄影机只影响目标，禁用实验 layer 可复原，基础资产 hash 不变；固定时间点画面通过用户检查。

## Phase 03 — Procedural Geometry
- 学习：Mesh points/faceVertexCounts/faceVertexIndices、法线/primvars、拓扑、曲线、参数化、布尔/倒角/细分。
- 实作：以 NumPy 为基线，按需使用 SciPy、trimesh、Manifold、OpenSubdiv 等；评估 NVIDIA mesh operations。程序生成书桌、椅子、书架、台灯、书、杯子、墙地窗。保存 Brief/Plan（复杂资产）、generator/parameters/USD。用柜门任务对照 DC-04、DC-05、DC-08；研究 USDCraft 程序化 SDK，但保持原生 pxr 基线。Warp 只在有性能价值的例子中对照 CPU。
- 验收：尺寸与形状可参数化重建；网格索引合法、数值有限、必要封闭网格无明显破洞，其他资产不变；关键帧视觉检查。

## Phase 04 — Materials, Lighting & RTX
- 学习：UsdShade、UsdPreviewSurface、Material Binding、UV/Primvars、UsdLux、UsdRender、MaterialX/OpenPBR。
- 实作：纯程序材质与灯光；同一房间日常/戏剧灯光方案，摄影机焦距和构图；统一最小 renderer adapter。先通用材质基线再试高级材质。
- 验收：RTX 输出可观看的高质量关键帧（如失败需明确替代方案）；Storm 预览及 Cycles 实测矩阵更新。不得声称渲染器外观完全一致。

## Phase 05 — OpenExec & Computation
- 学习：求值请求、输入依赖、缓存、失效、注册 computation、C++ API、应用消费/bake。
- 实作：与 R-EXEC 对齐，门的开合、摄影机 LookAt、道具跟随、表情权重派生；普通 Python 同等算法作为对照。
- 验收：若可运行，展示输入修改导致预期输出更新、无关输入变化的影响、时间变化、可复现 bake 及渲染；记录缓存测量证据。若阻塞，保留 native reproducer 和 Python 主线，用户确认后继续。

## Phase 06 — Character & Rigging
- 学习：UsdSkel.Root/Skeleton/BindingAPI/Animation、rest/bind transforms、joint order/indices/weights。
- 实作：生成风格化成年人（含可形变面部与服装简化几何），程序生成骨骼与蒙皮，不默认使用现成角色。按 Character-A/B 对照算法与库增强；Character-C 仅审批后作为参照。测试关节旋转与极限姿势；选择性使用 Warp。
- 验收：骨骼层级/数组长度/权重归一化正确；肩肘膝等变形无明显破损；模型、骨骼、动画可独立编辑。

## Phase 07 — Body Animation
- 学习：time samples、FK/IK、四元数插值、动作混合、物体约束。
- 实作：人物行走、停顿、伸手、拿书；明确接触前后的书的变换与手部空间关系。用时间序列检查穿插、滑步、持物误差。
- 验收：连续白模/角色预览可观看，手与书在持有期间保持约定容差（默认 2cm，测试前确认）；无明显穿墙或突跳；局部动作修改不重建资产。

## Phase 08 — Facial Animation
- 学习：UsdSkel.BlendShape、形变 offsets、pointIndices、animation blendShapes/weights、眼睛和头部控制。
- 实作：中性、微笑、思考等至少两种可区别表情；参数化强度、眨眼、视线；通过局部连续形变算法计算 offsets，验证中性与复合表情；表情源独立于 body。OpenExec 对照（可用时）。
- 验收：参数可独立控制且权重随时间变化；结构合法，至少两种关键帧表情经视觉确认；不以仅写 emotion 属性作为验收。

## Phase 09 — Dialogue & Lip Sync
- 学习：TTS/录音、音素对齐、viseme、表情与嘴部通道合成、音频时间轴、FFmpeg。
- 实作：一句对白，先以显式音素时间表和程序化口型验证，再根据批准的语音资源实现对齐。Audio2Face-3D 为可选对照，需提前批准模型权重及许可。分别维护 body/expression/speech，确定冲突权重后 bake；可选 UsdMedia 关联。
- 验收：有可听音频、可见口型及情绪，修改台词可重新生成 speech；同步误差测量目标默认不超过两帧（以标注事件为依据），实际观看确认自然程度；不掩盖外部资产依赖。

## Phase 10 — Cinematic Rendering & Benchmark
- 实作：最终场景输出 0–239 帧、24fps、1080p、10 秒音视频。RTX 和 Cycles 分别尝试全量输出；Storm 可提供预览。使用 FFmpeg 合成音频，ffprobe 检查帧率、时长、帧数。记录 GPU/显存/耗时、色彩管理、渲染设置。完成 EXPERIMENTS.md 的关键对照及 CODING_LAB.md 的领域编程研究报告。
- 验收：主线成片满足人物、道具、背景、动作、表情、对白和摄影机要求；双后端分别独立验收，不能用 RTX 输出冒充 Cycles。最终报告含技术选择建议、差距、已知问题、SDK 可复用资产清单。

## 并行 R-CYC：独立 Cycles Hydra 调试
C0 锁定 USD/Cycles commit、ABI、构建命令及依赖；C1 编译/发现插件，最小 CPU 渲染；C2 CUDA/OptiX 真正 GPU 渲染（记录设备）；C3 材质/灯光/相机/实例；C4 时间采样、UsdSkel 与 BlendShape、动画；C5 离屏批量 240 帧、稳定性及性能。每级留 fixture、日志、截图/图像、状态。检查官方 BUILDING.md；源码断点、GDB/backtrace、最小复现；必要时将不支持项登记，不能静默替换为 Blender 渲染。

## 并行 R-EXEC：OpenExec
E0 版本、源码构建、官方测试；E1 单 Prim 门参数计算；E2 跨 Prim 摄像机约束；E3 参数到面部形变权重；E4 缓存/失效与 Python 对照；E5 bake、渲染兼容与可维护性。按锁定版本 API 实现，不预设接口成熟度；无法确认 cache 命中时标 NOT_MEASURED。

## 学习资源
- OpenUSD: https://openusd.org/release/index.html 、https://openusd.org/release/api/index.html
- NVIDIA Learn OpenUSD: https://docs.nvidia.com/learn-openusd/latest/index.html
- OpenExec: https://openusd.org/release/intro_to_openexec.html
- Cycles: https://github.com/blender/cycles/blob/main/BUILDING.md
- MaterialX: https://materialx.org/
文档版本必须与实际构建匹配；链接为候选入口，Phase 00 核对。

## v0.2 阶段附加验收与实验映射
| Phase | 新增任务 | 最低证据 |
|---|---|---|
| 00 | 冻结原生基线、工具审计、USDCraft/Skills 调研 | 基线 prompt、工具权限、日志；知识包版本；NIM 无批准则 NOT_RUN |
| 01 | API 探测及类型版本比较，T01–03 | 两种 authoring 等价；DC-00/01/02 代表任务 |
| 02 | T14 白模、局部编辑 | Plan、composition diff、导演验收 |
| 03 | T01–06、USDCraft 对照 | 参数重建、几何测试、多视角图；DC-03/04/05/08 可分批 |
| 04 | 材质及视觉修正 | 同场景图像、renderer limitation 分类 |
| 05 | 门、相机及表情依赖 | Python/OpenExec 数值对照及 bake |
| 06 | T07–11 人物 A/B | L0/L1、关节与拓扑证据 |
| 07 | T10/11 动作约束 | 连续帧、接触误差 |
| 08 | T12 表情 | L2 表情部分；几何形变与材质问题分开 |
| 09 | T13 台词 | L2 音画同步；外部模型审批 |
| 10 | T14/15、综合报告 | L2 成片、B 系列与 DC 系列结果，独立 renderer/compute 结论 |

可选 NIM、MCP、USDCraft 集成失败不阻塞主线，但必须明确状态。人物 L3–L5 可在人物 L2 后另立实验，不扩张当前阶段验收。
