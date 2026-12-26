# v0.3 路线图与验收矩阵

> 当前 OpenUSD 专项优先。0.0–0.2 为原生基础，0.3 为[统一 USD 创作与版本管理](docs/architecture/UNIFIED_USD_CORE.md)，验收后再决定 0.4 能力与计算库审计。后续依次为 0.5 OpenExec、0.6 DCC SDK 基础、0.7 几何、0.8 材质、0.9 资产与渲染、1 旧沙发、2 Studio 与真实 Agent。下文保留此前独立的 Harness 路线编号。

> 2026-12-20 · Phase 0 为前置调查，实施共六个 Phase。保留原提案的 P0-01 至 P6-07 编号。旧课程 Phase 00–10 和历史产品实验 P00–P10 独立编号。

每阶段完成实现、测试、证据核对、问题修复和版本登记后再推进。报告记录对应 ID、状态、命令、环境、输出路径和未满足项。通过条件见[实验协议](EXPERIMENTS.md)。以下条目为验收要求，未列通过证据时不得视为已完成。

## Phase 0 · 前置调查与设计 · PASS

对照旧仓库、依赖锁与本机环境。先保护已有实验，再确定接口、依赖和环境边界。

**交付与复核**　基线提交、差异表、协议和接入设计、逐项可追溯的上游版本与许可清单。架构审核通过，依赖取证见[Phase 0 报告](reports/v0.3/phase0/README.md)。本阶段仅确认设计、版本调查、[环境职责](RUNTIME_MANAGEMENT.md)、[协议迁移设计](COMMUNICATION_PROTOCOL.md)和文档更新。

- [x] P0-01　形成完整架构设计。
- [x] P0-02　明确第三方源码版本与依赖。
- [x] P0-03　明确各 Runtime 和 Environment 的职责。
- [x] P0-04　明确 JSON-RPC 向 gRPC 迁移的方式。
- [x] P0-05　更新 AGENTS.md、README.md、CURRICULUM.md 和 VERSIONS.md。

## Phase 1 · 受管 Python 与环境 · PASS

从无全局 Python 和 uv 的入口启动。实现 ManagedPythonProvider、配置校验、Runtime Registry、缓存、同步、诊断与 CLI。

**交付与复核**　在本机实际运行两个受管解释器配置，同时验证同一解释器创建两个独立环境。见[执行报告与日志](reports/v0.3/phase1/README.md)。

- [x] P1-01　能够在不依赖全局 Python 和 uv 的情况下准备实验环境。
- [x] P1-02　能够管理多个独立 Environment。
- [x] P1-03　能够定位和执行多个 Python Runtime。
- [x] P1-04　各 Environment 的依赖能够独立同步。
- [x] P1-05　能够检测 Runtime 和依赖错误。
- [x] P1-06　重复初始化具备幂等性。
- [x] P1-07　通过 Runtime CLI 执行对应解释器中的 Python 代码。
- [x] P1-08　验证多个 Python Runtime 配置的实际执行能力。

## Phase 2 · 进程隔离与调用 · PASS

先用小型测试服务验证最小 Service Registry、进程内调用、stdio JSON-RPC 和 Worker 生命周期。

**[交付与复核](reports/v0.3/phase2/README.md)**　同一接口通过两种 Transport，记录不同依赖的执行结果、进程 PID、复用、停止、崩溃、超时、取消及日志分流。此处验证依赖和故障隔离。

- [x] P2-01　能够在指定 Runtime Environment 中启动 Worker。
- [x] P2-02　能够实现跨进程请求与响应。
- [x] P2-03　能够处理 Worker 异常退出。
- [x] P2-04　能够处理请求超时和取消。
- [x] P2-05　能够启动、复用及停止 Worker。
- [x] P2-06　业务调用接口与具体 Transport 解耦。
- [x] P2-07　在两个隔离 Environment 中执行依赖不同的测试任务。

## Phase 3 · Strands 与 OpenHands 源码集成 · PASS

按用户要求在 Phase 1 提前验证[两个 SDK 和 OpenHands Tools 源码快照](third_party/README.md)及离线示例。已完成本地构建、独立安装复测和三个 Git Subtree 的迁移与合并演练。真实模型与编码任务留到 Phase 4。

**交付与复核**　提交来源记录、依赖解析与构建日志、实际导入路径和最小示例结果。分别说明本地运行与需要模型授权的步骤。

- [x] P3-01　源码集成完成。
- [x] P3-02　记录上游版本、Commit 和 License。
- [x] P3-03　Strands 成功安装、导入及运行基础示例。
- [x] P3-04　OpenHands 成功安装、导入及运行基础示例。
- [x] P3-05　[构建 wheel、字节码编译与独立安装验证](reports/v0.3/phase3/README.md)通过。
- [x] P3-06　Runtime Manager 可以正确启动相关环境。
- [x] P3-07　[可复现的上游更新、冲突处理和回退](reports/v0.3/phase3/subtrees.md)。

## Phase 4 · Harness 与首个 External Agent · PASS

实现自有 Agent Interface、Agent Registry、Strands Tool 适配和 OpenHands Worker。先直接通过 CLI 验证真实编码任务。

**交付与复核**　提供配置注册与动态注册记录、延迟启动证据、真实 OpenHands 修改文件和执行测试的轨迹、产物引用及错误案例。

- [x] P4-01　Agent Registry 可以注册和查询 Agent。
- [x] P4-02　支持配置注册和 Python API 注册。
- [x] P4-03　支持 Internal 和 External Agent。
- [x] P4-04　OpenHands 注册为第一个 External Agent。
- [x] P4-05　通过真实 OpenHands Adapter 执行编码任务。DeepSeek 实测完成纠错、复测及独立验算，见[验收记录](reports/v0.3/phase4/README.md)。
- [x] P4-06　能够将 OpenHands 暴露为 Strands Tool。
- [x] P4-07　通过 CLI 可以调用已注册的 Agent。

**Phase 4 配套工程**　[VS Code 源码搜索路径](.vscode/settings.json)和[独立模型地址](configs/models.example.toml)已纳入测试。

## Phase 5 · 进程内 Prop Agent 与书桌 · PASS

实现测试副导演和首个业务 Internal Agent。已直调 Prop，再由 CLI 对话经副导演完成真实委派。见[复核报告与资产](reports/v0.3/phase5/README.md)。

**交付与复核**　按[书桌验收](ASSET_AUTHORING.md)交付规格、计划、生成程序、参数、USD、独立报告、任务轨迹。记录进程和环境身份，区分代码生成、执行与校验。

- [x] P5-01　Prop Agent 注册为 Internal Agent。
- [x] P5-02　Prop Agent 与 Harness 在同一个 Python 进程及 Environment 中运行。
- [x] P5-03　Prop Agent 经注册表调用独立环境、独立进程中的 OpenHands。解释器版本可相同。
- [x] P5-04　OpenHands 生成实际的 OpenUSD Python 代码。
- [x] P5-05　代码能够被正确执行。
- [x] P5-06　生成合法的 USD Asset。
- [x] P5-07　使用 OpenUSD API 验证 Stage、Prim、Geometry 和 Material。
- [x] P5-08　通过 CLI 完成整个调用链路。
- [x] P5-09　生成 Agent 调用记录及实验报告。

## Phase 6 · 扩展性验证与交付 · NOT_RUN

通过新增轻量 Provider、普通服务、内外部 Agent 和替代调用入口验证边界。用契约测试演练传输替换。

**交付与复核**　提交接入示例、改动范围、契约测试、CLI 说明及全阶段结果矩阵。给出未来 Kit 和 gRPC 的接入位置，不要求部署它们。

- [ ] P6-01　新增 Runtime 不需要重写 Runtime Manager。
- [ ] P6-02　新增 Service 不需要修改 Agent Harness 的核心逻辑。
- [ ] P6-03　新增 Agent 不需要修改已有 Agent 的实现。
- [ ] P6-04　替换 Presentation Layer 不需要修改 Harness。
- [ ] P6-05　替换 Transport 不需要修改 Agent 的业务逻辑。
- [ ] P6-06　提供新 SDK 与 Agent Framework 接入文档。
- [ ] P6-07　说明未来 Omniverse Kit 的接入路径。用户项目 Git Service 的设计和实现后移。

## 六阶段以后的议题

- 全部跑通后再评估 NVIDIA USD Content Agents 有哪些能力值得引入、放在哪一层、如何评测。旧 P00 不参与当前验收，也没有预定接入位置。
- 用户作品 Git 客户端、Git LFS、Gitea 和版本服务，以及 SQLite、全文与向量检索、长期记忆，均延后设计和实施。维护研发仓库和同步第三方源码照常进行。
- OpenHands 专用安全沙箱、网络与系统权限强制隔离另行规划。前六阶段只对受控实验输入执行测试，不能宣称可安全执行任意代码。
- 正式 gRPC、Kit / USD Composer、omni.ui 或自研 Studio、完整 Film IR、电影级椅子和 The Study 样片留待后续。原 M0–M6 评审稿可从基线标签查看，后续顺序尚未确定。
