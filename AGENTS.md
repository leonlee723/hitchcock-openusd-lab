# AGENTS.md — Hitchcock v0.3 研发规范

> 2026-12-20 · Runtime Integration & Agent Harness

## 1. 任务边界与优先级

本仓库是 Hitchcock 的主项目，同时承担 OpenUSD 程序化创作、运行时集成和 Agent Harness 研究。长期目标为 AI-native DCC。当前以 CLI 驱动真实跨环境书桌生成为主线。

开始前检查 Git 状态，阅读 README.md、ROADMAP.md、ARCHITECTURE.md、RUNTIME_MANAGEMENT.md、COMMUNICATION_PROTOCOL.md、AGENT_HARNESS.md、INTEGRATION_GUIDE.md、CURRICULUM.md、VERSIONS.md、EXPERIMENTS.md、THIRD_PARTY.md、CODING_LAB.md、ASSET_AUTHORING.md 及当前阶段报告。优先执行用户最新明确指令。历史文档中的阶段安排按其当时版本理解。

- Phase 0 先调查依赖与架构差异，随后按 ROADMAP.md 的 Phase 1–6 实施。沿用已有代码与证据，禁止无故重写旧实验。基线为 baseline/pre-v0.3。不得修改冻结清单来匹配新依赖。
- 六阶段完成后再评估 NVIDIA USD Content Agents。用户项目 Git、SQLite 与检索、OpenHands 专用安全沙箱均后移，不作为当前阶段的依赖或验收项。旧 P00 首轮同步要求取消。研发仓库 Git 基线与第三方源码管理继续保留。
- 本期使用独立任务目录、结构化文件与 Artifact 引用。明确工作目录、预期写入范围、环境变量与模型授权，避免密钥和无关文件进入子进程、配置、日志或产物。进程分离不提供安全沙箱保证。
- CLI 只调用 Application API。Core 不直接依赖 Qt、omni.ui 或具体 DCC 后端。不要为尚无需求的功能创建空模块。未来的 UI、Kit、gRPC 通过接口接入。
- Managed Python 和 uv 由 Hitchcock 定位、锁定和管理。Bootstrap 不要求全局 Python。Runtime、Environment、Worker 分别建模，多个环境可共享解释器。按冲突和故障隔离需要划分进程，保留 CUDA 12.8 约束。
- Runtime Manager 和 Runtime Registry 不得硬编码框架。Service Registry 描述可调用能力，Agent Registry 按配置或 Python API 延迟注册和加载 Agent。通过 Provider、Adapter 和 Invocation Layer 解耦。
- Strands 驱动 Agents as Tools。测试副导演与 Prop Agent 在 Core 同进程、同环境内调用。OpenHands 是独立环境的 External Agent，按需启动 Worker。自有接口独立于 Strands 类型。产品 Agent 设计不等于授权研发会话启动子代理。
- 进程内走 Python 调用。跨进程实验用 stdio JSON-RPC 2.0，标准输出仅传协议，日志用标准错误。正式跨进程目标为 gRPC + Protobuf。业务层只依赖统一请求、响应、事件、错误和产物引用。
- 按 THIRD_PARTY.md 使用 scripts/subtrees.py 核验上游 Git 标签与 SHA，按 third_party/upstreams.json 管理三个 --squash Subtree，包含 strands-agents、openhands-sdk 和 openhands-tools。保留 squash 合并历史，不向上游推送。OpenHands SDK 与 Tools 同版本、同环境。当前不引入其他独立组件、服务端、其他语言实现或可选 extras。保留来源、版本、许可、依赖锁和更新步骤。先写适配层，确需改动上游时单独记录补丁。禁止以放宽依赖约束掩盖冲突。

## 2. 强制研发原则
- Programmatic First：几何、纹理、材质、骨骼、蒙皮、动作、表情、灯光和摄影机优先通过程序生成。不得以手工 DCC 操作替代实验。
- External Asset Approval：引入外部模型、贴图、HDRI、骨骼、动作库、声音资源或预训练模型权重前，说明必要性、来源、许可、替代方案并取得用户确认。普通代码依赖可按第三方登记流程引入；不等于资产审批。
- OpenUSD Native：不使用 Blender/Maya/bpy 制作主线资产，不构建 blend/USD 双向同步。独立 Cycles 源码允许使用。
- Authoring First：同时学习直接 USDA 和 pxr API；大型 Mesh/动画可存 USDC。不得把完整顶点数组塞进 LLM 上下文。
- Renderer Independent：同一权威 Stage 供 Storm、RTX、Cycles 使用；允许 renderer-specific settings/适配层，不复制三套权威场景。
- Non-destructive：优先独立 Layer、Reference、EditTarget；编辑前检查 composed value 与属性来源；不得擅自覆盖已验收层。
- Library Reuse：优先成熟几何/数值库，不重复发明算法。Python First；OpenExec、Cycles 和必要原生插件可使用 C++。
- Learning First：正常研发中新 API 使用前查官方文档/对应源码（DC-00 受控基线除外），解释设计、最小例子、预期结果及限制，记录学习笔记；先实验后抽象。
- Reproducibility：保存生成器、参数、seed、依赖锁、命令、输入/输出路径、源码 commit。生成物不得成为唯一可编辑源。
- Evidence First：运行代码和测试、检查实际预览；不得把 mock、编译成功、插件注册或未经观看的图片当作渲染验收通过。外部前置条件阻塞时写 BLOCKED 和证据，未尝试记 NOT_RUN。
- 按当前里程碑实现可验收能力。正式 Film IR、自建 MCP server、云端协作部署及商业分发另行规划。Blender 仅用于独立对照。

## 3. 每次任务的流程
1. 识别 v0.3 Phase、验收 ID 和旧实验关联、用户目标和前置条件；检查 git status，不覆盖用户改动。
2. 给出简短计划、学习目标、预计修改文件、验证方法；重要创作决策和外部资产先审批。
3. 研发涉及新 API 时阅读版本对应的官方 API/源码；先实现最小可运行实验，再逐步扩大。保留失败日志，不隐瞒错误。
4. 仅修改目标文件。纯文档任务检查链接、范围、状态与冻结输入。代码任务按影响范围进行 pytest、USD 结构校验、必要时渲染关键帧和视频。检查非目标 Prim/属性无意外变化。
5. 新实验在 docs/learning_notes/ 记录原理、API、示例、失败原因和可复现命令；在 reports/ 记录环境、测试、图像、性能、限制。
6. 汇报已完成、未完成、文件变化、验证结果、用户需确认事项及下一步。按本次授权范围推进，逐阶段验证、记录证据、修复问题并更新状态。重大架构变化、许可冲突、必要源码不可得、商业授权、大型基础设施、重写已有成果或偏离程序化原则时先沟通。

## 4. 代码与资产规范
- Python 用 uv 管理，pytest 测试，类型标注与 pathlib；原生组件用 CMake/Ninja、独立 build/install 前缀。不要假定 uv 能解决 C++ ABI。
- Stage 基线：Y-up、metersPerUnit=1、24 timeCodesPerSecond 与 framesPerSecond；10 秒输出帧 0–239，必要的终点采样 240 不额外编码。相机和坐标约定见 ARCHITECTURE.md。
- Prim 路径稳定；使用 /World/Environment、Props、Characters、Cameras、Lights。资产有 defaultPrim，引用采用可移植相对路径。避免机器绝对路径进入场景。
- 生成器/参数/产物明确归属；手工 override 与生成层分开。禁止重新生成时吞掉导演修改。
- 测试几何索引、finite 数值、法线、绑定、骨骼索引、权重、时间采样、引用解析；检查最终 composed Stage 而非仅原始文本。
- 表情、身体、口型独立源数据，显式混合后 bake；不可假定 USD Layer 会逐元素合并 Blend Shape 数组。
- OpenExec 实验必须有普通 Python 对照；不假定自定义计算可直接被 Hydra 消费，必要时 bake 成标准 USD。
- 渲染器适配器通过独立进程/环境运行，保留 stdout/stderr、版本、参数和输出；不默默 fallback 到另一渲染器。

## 5. 验收与状态
PASS=有可复现证据且满足标准；FAIL=已运行但未满足；BLOCKED=外部前置条件阻塞；NOT_RUN=尚未运行；PARTIAL=仅部分满足。不得使用计划状态冒充完成。
前置调查交付设计和依据，实施阶段提供代码、笔记、测试结果、必要的视觉证据、限制与下一步。分别记录单元、Runtime、进程与传输、Mock、真实 Strands、真实 OpenHands、端到端 USD 结果。缺少模型配置时继续执行独立测试，受阻项标 BLOCKED。主线可以在 Cycles/OpenExec BLOCKED 时经用户确认继续，但研究目标仍未完成。任何最终报告必须分开列出主线、Cycles、OpenExec 的状态。

## 6. 禁止操作
不擅自安装系统驱动、修改全局 Python/系统库、删除用户文件、下载大体积模型、接受商业许可证或传输本地资产到外部服务。先说明风险并请求批准。不得提交密钥、虚拟环境、巨型构建产物或未授权资产。

## 7. 专业编程与资产生成规范（强制）
- 正常研发以当前运行时最小可执行探针为最终 API 证据；查对应源码、测试、文档，再查经过版本验证的类型存根、Skills 和 NIM。不得把模型回答当作 API 证据。建立 docs/knowledge/openusd/，按 CODING_LAB.md 管理。
- 复杂资产先写 Brief/Plan，确定部件、坐标、尺寸、拓扑、约束和验收，再编写可执行 Asset Program。简单资产允许轻量计划；不强制无意义文档。不要让模型逐点输出大规模几何或 offsets，使用算法计算。
- 正常制作按 Asset Plan → Program → USD → structural/geometric validation → visual feedback → repair → approval 闭环。将修复写回生成器，保留导演 override。
- 受控实验必须遵守 CODING_LAB.md 的工具白名单与冻结输入；DC-00 不读取领域增强知识、现有解答或其他实验产物，但允许基础编辑与执行环境。正常安全、资产审批和最终验收不豁免。
- NVIDIA USD Code NIM 仅为可选独立对照、问答或审查；外部 API 调用、费用、代码传输须审批。MCP 仅可选客户端实验，不嵌入产品、不自建服务。不得自动训练模型或下载数据全集。
- 人物 A/B/C 对照分开；主线优先程序化 A/B，C 必须审批。人物 L2 为成片目标，道具近景目标另按 ASSET_AUTHORING.md 的道具 L4 执行。人物 L3–L5 为扩展，不以写实或微表情未达标阻塞基础目标。
- 每次失败分类 E01–E12，区分 API 知识、算法、空间推理、渲染和艺术质量。无法取得 token、推理配置或视觉反馈时记录不可测，不虚构。
- 不将 GPT-6.3、24 小时 persistent reasoning 或外部 benchmark 数字当作已确认能力；以实际 Codex 可选模型和配置为准。
