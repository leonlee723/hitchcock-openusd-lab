# Phase 0 · 架构和依赖调查

2026-12-20 · Ubuntu 22.04 x86_64 · CPython 3.12.12 · uv 0.13.15 · **PASS（调查范围）**

| 编号 | 证据与结论 |
|---|---|
| P0-01 | 用户已审核[总体设计](../../../ARCHITECTURE.md)，跨环境调用补充提交 53e8d7f。CLI 通过 Application API 使用三类 Registry，Worker 经独立通道执行 |
| P0-02 | 下方源码定位、[包元数据与哈希](packages.json)、[Core](core.txt)、[Worker](worker.txt) 和[构建工具](build.txt)解析快照 |
| P0-03 | [环境边界](../../../RUNTIME_MANAGEMENT.md)。Core 与 OpenHands 可选同版本解释器，使用不同环境与进程。OpenUSD 保留原 ABI 探针 |
| P0-04 | [消息及迁移设计](../../../COMMUNICATION_PROTOCOL.md)。实验用 stdio JSON-RPC 2.0，未来映射 gRPC + Protobuf。实际替换在 Phase 6 验证 |
| P0-05 | [研发规范](../../../AGENTS.md)、[入口](../../../README.md)、[课程](../../../CURRICULUM.md)、[版本](../../../VERSIONS.md)和[路线图](../../../ROADMAP.md)均已同步 |

## 选择与边界

| 组件 | 固定源码与许可 | 最小集成面 |
|---|---|---|
| strands-agents 1.70.0 · Python ≥3.10 | [python/v1.70.0](https://github.com/strands-agents/harness-sdk/tree/28fad81faac0d841153f224f3c7b8700755ff982/strands-py) · [Apache-2.0](https://github.com/strands-agents/harness-sdk/blob/28fad81faac0d841153f224f3c7b8700755ff982/strands-py/LICENSE) 与 [NOTICE](https://github.com/strands-agents/harness-sdk/blob/28fad81faac0d841153f224f3c7b8700755ff982/strands-py/NOTICE) | 取 strands-py，保留包内许可文件。[Agent.as_tool](https://github.com/strands-agents/harness-sdk/blob/28fad81faac0d841153f224f3c7b8700755ff982/strands-py/src/strands/agent/agent.py#L1319) 是适配候选。先不引入预配置 Harness 或其他语言 SDK |
| openhands-sdk 和 openhands-tools 1.73.1 · Python ≥3.12 | [v1.73.1](https://github.com/OpenHands/software-agent-sdk/tree/4193e0421bc7cc2de24375888e46ff2985fbf751) · [MIT](https://github.com/OpenHands/software-agent-sdk/blob/4193e0421bc7cc2de24375888e46ff2985fbf751/LICENSE) | 两个同名包目录各自固定同一 SHA，保留根 LICENSE。使用本地会话、文件编辑与终端工具。无需默认启动 Web、Agent Server 或另装 workspace 服务包 |

选用有标签且可核对发布包的版本。两仓库的 git ls-remote 结果与标签一致。按 PyPI 发布元数据核验三个 wheel 的 SHA-256。逐包比对固定源码与 PyPI 的 Python 约束及默认直接依赖集合（13、20、13 项），并逐字节比对 Agent、LocalConversation、TerminalTool 定义所在的三个文件。检查的是样本，不证明整包可重现构建。取证方法见[学习笔记](../../../docs/learning_notes/v03-phase0.md)。

## 解析结果及集成风险

- 选择 CPython 3.12.12 为两环境的首个验证组合，沿用当前 USD 构建的 Python 版本。Phase 1 另选受管 3.13 系列的具体补丁版本做独立执行探针，禁止直接向其加载现有 3.12 的 pxr。这里没有安装解释器。
- Core 默认依赖共 48 包，含 Strands 自身。Worker 共 178 包，含两个 OpenHands 包。没有指定额外模型提供商或开发依赖。两边 httpx、mcp、pydantic 分别解析为 0.29.0、2.3.0、2.14.4。certifi 分别为 2026.11.20 和 2026.10.19。独立依赖锁允许各自维护约束。解析结果只覆盖 SDK 依赖，不包含未来 Hitchcock 业务依赖。
- [Strands 构建配置](https://github.com/strands-agents/harness-sdk/blob/28fad81faac0d841153f224f3c7b8700755ff982/strands-py/pyproject.toml)使用 hatchling + hatch-vcs，向父目录查找 python/v* 标签。Subtree 可能失去原标签上下文。Phase 3 应从锁定来源传递明确的构建版本，核验 wheel METADATA、导入路径和版本，禁止从 Hitchcock 标签误推版本。
- [SDK](https://github.com/OpenHands/software-agent-sdk/blob/4193e0421bc7cc2de24375888e46ff2985fbf751/openhands-sdk/pyproject.toml) 和 [Tools](https://github.com/OpenHands/software-agent-sdk/blob/4193e0421bc7cc2de24375888e46ff2985fbf751/openhands-tools/pyproject.toml) 采用 setuptools.build_meta，需要 setuptools ≥84.2.1 和 wheel。Tools 对 SDK 未固定版本，需由集成层同时绑定两个本地源码。保留[上游根约束](https://github.com/OpenHands/software-agent-sdk/blob/4193e0421bc7cc2de24375888e46ff2985fbf751/pyproject.toml)，其中包含 litellm==1.108.3。browser-use、tom-swe 属于默认依赖，仅启用编辑和终端也不能静默删除。当前 PATH 未发现 tmux，[终端定义](https://github.com/OpenHands/software-agent-sdk/blob/4193e0421bc7cc2de24375888e46ff2985fbf751/openhands-tools/openhands/tools/terminal/definition.py)提供 subprocess 选项，待实测。
- **失败记录**　[Worker 纯 wheel 解析](worker-wheels-only.log)因 func-timeout 4.3.5 缺 wheel 失败。保留版本要求，允许源码元数据后解析成功。独立展开两个包的直接依赖得到 176 个外部包，与完整结果剔除两个顶层包后一致。uv 曾发出[历史元数据格式警告](metadata-warnings.log)。Phase 3 仍须构建和测试 func-timeout，并核验 tree-sitter、lupa、grpcio、pydantic-core 等原生依赖。grpcio 作为传递依赖出现不代表应用采用了 gRPC。
- GitHub Tags / Tree API 曾返回 TLS EOF 或 HTTP 403，改用 Git 标签、固定 SHA 原始文件和发布包核对。OpenHands 根 NOTICE 请求为 404，两个 wheel 未见独立 license 文件，需保留上游 MIT 原文。未完成整树素材和传递许可审计，Phase 3 导入前检查选定子树，分发另审。

本次只取公开元数据、许可、选定源码文件与三个 wheel 供静态检查。未 clone、未执行 Subtree 导入、未将 SDK 安装进项目、未调用模型。Phase 1–6、Cycles、OpenExec 均 NOT_RUN。旧 OpenUSD Phase 00 仍为 PARTIAL，见[基线](../baseline.md)。

## 最终复核

按学习笔记使用全新临时缓存重复解析，Core 48、Worker 178、构建工具 11 项与快照逐行一致。重复出现两条已记录的元数据警告。按[基线复核命令](../baseline.md)检查冻结输入 21/21、本机运行时 12/12、既有 pytest 30/30 均通过。本轮未运行新的渲染或 Agent 测试。
