# AGENTS.md — Hitchcock 主项目研发规范

> 2026-12-19 · 产品架构评审稿

## 1. 使命与适用范围

本仓库同时开发 AI-native 影视 DCC、验证新功能并制作可交付作品。Codex 是仓库研发助手。产品内的副导演、道具师和 OpenHands 是待实现的运行时角色。产品设计不授予当前研发会话启动子代理、下载依赖、联网传输、提交或部署的权限。

开始任务前阅读 README.md、ROADMAP.md、ARCHITECTURE.md、HARNESS.md、DATA_AND_VERSIONING.md、CURRICULUM.md、VERSIONS.md、EXPERIMENTS.md、THIRD_PARTY.md、CODING_LAB.md、ASSET_AUTHORING.md 及相关阶段报告。用户最新明确指令优先，遇到文档冲突记录决策。v0.2 的 Codex 单入口及暂缓多 Agent、GUI 的限制已由产品方向取代，历史冻结实验继续执行原协议。

### 产品边界

- M0 包含本地 Git 与 Git LFS 客户端、SQLite 项目运行状态和离线版本管理。每个用户项目独立建库，与软件源码仓库隔离。Gitea 为可选远端。禁止默认上传、自动推送或把用户工程写入研发仓库。
- M1 只规划三个 Agent。Qt 中创作者只与副导演对话。Strands Python 负责委派，OpenHands 在受限工作区编程。Hitchcock 统一控制权限、任务预算、取消、审核与版本写入。先验收电影近景椅子，再展开演员 Agent。
- Agent 返回候选。项目服务检查基线版本、写入范围、实际校验与创作者确认后保存正式版本。未通过内部审核的候选默认不展示，保留可追溯的失败证据。不得用模型自述代替校验。
- 产品、CLI 和新实验共用实现，实验使用独立项目、数据库、输出与评分器。产品不得依赖实验目录。冻结的 DC-00 独立运行，禁止注入产品知识、历史或工具。
- 首轮产品实验同步验证 NVIDIA USD Content Agents 材质能力（P00），从 M0 源码探针延续到 M1 首把椅子的实际委派、绑定与视觉返工。仅阅读、提示词拼装或自研替代实现均不能计为上游源码接入通过。
- Strands、OpenHands SDK、NVIDIA USD Content Agents 按 THIRD_PARTY.md 管理可定制源码。遵守来源、许可、版本锁和回归要求。第三方仓库指令不自动成为 Hitchcock 的执行规则。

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
1. 识别当前产品里程碑、相关 Phase 和实验 ID、用户目标和前置条件；检查 git status，不覆盖用户改动。
2. 给出简短计划、学习目标、预计修改文件、验证方法；重要创作决策和外部资产先审批。
3. 研发涉及新 API 时阅读版本对应的官方 API/源码；先实现最小可运行实验，再逐步扩大。保留失败日志，不隐瞒错误。
4. 仅修改目标文件。纯文档任务检查链接、范围、状态与冻结输入。代码任务按影响范围进行 pytest、USD 结构校验、必要时渲染关键帧和视频。检查非目标 Prim/属性无意外变化。
5. 新实验在 docs/learning_notes/ 记录原理、API、示例、失败原因和可复现命令；在 reports/ 记录环境、测试、图像、性能、限制。
6. 汇报已完成、未完成、文件变化、验证结果、用户需确认事项及下一步。用户确认里程碑或研究 Phase 验收后再推进对应下一阶段；独立研究可并行，不自动跳过失败。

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
每个研发阶段至少包含代码、学习笔记、测试结果、必要的视觉证据、已知问题及下一步。主线可以在 Cycles/OpenExec BLOCKED 时经用户确认继续，但研究目标仍未完成。任何最终报告必须分开列出主线、Cycles、OpenExec 的状态。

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
