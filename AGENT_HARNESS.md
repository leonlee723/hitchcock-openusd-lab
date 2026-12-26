# Agent Harness · v0.3 设计

## 谁可以调用谁

Hitchcock 保有 Agent 定义、任务和产物接口。Strands Agents SDK 实现 Agents as Tools。框架对象仅在适配层使用。测试副导演具备最小决策循环，负责理解委派、汇总结果并与 CLI 对话。CLI 的直接调用模式用于诊断。

| Agent | 部署与权限 | 交付 |
|---|---|---|
| Assistant Director | Core 内部，调用已授权的 Prop 工具 | 用户要求、任务摘要、状态和结果引用 |
| Prop Agent | Core 内部，与 Harness 同解释器、环境及 PID。通过 Python 调用，按权限请求 OpenHands 和 USD 能力 | 道具规格、程序化计划、生成代码引用、USD 与验证报告 |
| OpenHands | 首个 External Agent。在独立 Environment 的 Worker 中运行真实 SDK 循环 | 创建和编辑文件、运行命令与测试、分析错误并修复，返回变更摘要、工具事件和产物 |

## 注册与执行

Agent Registry 支持配置文件和 Python API 动态注册。定义包含唯一 ID、内部或外部类型、能力、输入输出 Schema、工厂或服务绑定、允许调用方与工具、加载策略及状态。查询只读元数据。首次调用才创建实例或启动 Worker，禁用和重复 ID 返回明确错误。

自有接口负责查询、调用、进度、取消与结果。Strands Tool Adapter 将已授权定义转换为可调用工具。OpenHands Adapter 将编码任务映射为 Service Invocation，通过服务绑定找到 Worker。它不导入 Worker 的 SDK 或操作标准输入输出。Worker 内部初始化 SDK、模型、工具和会话。不得用直接模型请求替代 OpenHands。

## 书桌任务

1. 测试副导演生成任务 ID，调用 Prop 工具。Prop 载入自己的系统提示、定义和必要 Skill。保留 Project、Scene、Shot、Asset、Task 引用及单位、参数和保留项，未使用的引用可空。
2. Prop 形成结构化规格和部件计划。向 OpenHands 提供最少上下文、输出目录、允许修改的文件、测试目标、模型配置引用和剩余预算。禁止无差别传入整个工程、会话和密钥。
3. OpenHands 在指定任务目录产生生成器与参数。Worker 明确工作目录、环境变量来源、执行命令和退出码。缺少授权或模型时报告阻塞。独立进程不限制其操作系统权限，专用安全沙箱后移。
4. Prop 调用兼容的 USD 执行环境，随后由独立校验器读取生成资产。失败时将测量值、路径、预期和错误信息传回，可在任务预算内修复。保留每次尝试，不重复提交失败产物。
5. 副导演汇总结构化结果。CLI 显示进度、失败步骤与可用文件。按[实验协议](EXPERIMENTS.md)验证同进程和跨进程证据。完整电影级艺术评审与视觉返工后移。

[运行时管理](RUNTIME_MANAGEMENT.md) · [协议](COMMUNICATION_PROTOCOL.md) · [书桌资产标准](ASSET_AUTHORING.md)

## Phase 4 可执行范围

Phase 4 直调 openhands，或以 Strands 工具委派。调用方身份由宿主代码指定，模型仅填写 task。Phase 5 在[配置](configs/agents.toml)中加入 director 和 prop。

### 两个独立的模型地址

从[模板](configs/models.example.toml)创建仅本机使用的 configs/models.toml，文件权限建议设为 600。配置各角色的 model、base_url 和 api_key 或 api_key_env。默认留空，缺少配置报 MODEL_UNAVAILABLE。以下示例端口仅供说明。两个服务均需支持 Chat Completions 原生工具调用。

| 配置段 | 环境变量覆盖 | 本地地址示例 | 请求方式 |
|---|---|---|---|
| director（测试主 Agent） | HITCHCOCK_DIRECTOR_MODEL、HITCHCOCK_DIRECTOR_BASE_URL | http://127.0.0.1:8000/v1 | Strands LlamaCppModel，流式 SSE |
| openhands（编码 Agent） | HITCHCOCK_OPENHANDS_MODEL、HITCHCOCK_OPENHANDS_BASE_URL | http://127.0.0.1:8001/v1 | OpenHands LLM，非流式 |

环境变量按字段覆盖文件。旧 HITCHCOCK_MODEL 和 HITCHCOCK_BASE_URL 仅在 openhands 配置全空且没有该角色专用环境变量时成对生效。直接调用 openhands 无需配置 director。两个角色都支持 http://127.0.0.1:端口/v1 或 https://api.deepseek.com。DeepSeek 实测使用 director 的 deepseek-flash 和 openhands 的 deepseek-v4-pro。云端服务会收到任务、任务路径、工具输出和生成代码，可能产生费用。仅使用已授权的服务和内容。

api_key 可直接填写本机密钥。api_key_env 填写密钥所在的环境变量名，环境变量优先。环境变量改变服务地址时不传递文件内的密钥。默认分别为 HITCHCOCK_DIRECTOR_API_KEY 和 HITCHCOCK_OPENHANDS_API_KEY。不要把密钥值写入仓库。用 Bash 启动前可通过隐藏输入设置密钥。

```bash
read -rsp 'Director API Key ' HITCHCOCK_DIRECTOR_API_KEY && echo
read -rsp 'OpenHands API Key ' HITCHCOCK_OPENHANDS_API_KEY && echo
export HITCHCOCK_DIRECTOR_API_KEY HITCHCOCK_OPENHANDS_API_KEY
```

未设置密钥时，DeepSeek 请求在本地被拒绝。本机服务允许匿名，主 Agent 不发送认证头，OpenHands 沿用 local 占位值。Worker 启动环境仅注入编码角色的密钥，初始化时取出并移除，密钥不进入 JSON-RPC 业务参数。此机制不提供操作系统级隔离。

默认运行 `./hitchcock runtime run core experiments/agents/check.py` 使用临时 TOML 和随机测试密钥进入本地回放。仅在两个模型已授权后才可加 `--live` 运行真实委派实验。该实验验证直接委派。实际书桌链路使用下方的 chat。

每次调用使用新的任务 ID，默认在 .lab/p1/tasks 下创建独立目录。只允许编辑 solution.py 与 test_solution.py，终端只接受 `python -B -m unittest -v test_solution`。Worker 逐批检查待执行动作，最近一次编辑后须有至少一项测试成功且会话结束。工具白名单无法限制生成的 Python 读写文件或联网。仅用于可信实验。自测通过也不能证明业务正确，调用方仍需独立验算。

## Phase 5 · Strands 驱动的书桌委派

[Director 和 Prop](src/hitchcock/desk.py) 每个任务分别显式创建一个 Strands Agent。两者共用 Core 环境及进程，任务内保留各自的工具调用与返回消息。副导演可调用 prop，最多 4 个模型回合。Prop 最多 20 回合，使用顺序工具执行器避免同一任务并发写入。调用 `./hitchcock chat` 或 `./hitchcock agent invoke prop --task "制作胡桃木书桌"` 会请求授权模型。单次 CLI 调用结束即关闭会话。

可以在 configs/models.toml 增加独立 [prop] 段，字段与 director 相同，默认密钥变量名为 HITCHCOCK_PROP_API_KEY。省略该段时复用 director 的模型配置。参见[模板](configs/models.example.toml)。

| [Prop 工具](src/hitchcock/desk_tools.py) | 作用 |
|---|---|
| plan_desk | 记录模型提取的尺寸及固定的单抽屉书桌计划 |
| openhands | 传达编码或修复指令，宿主附上参数化接口和几何规格，通过 Registry 委派独立 Worker |
| usd_build | 在独立 pxr 子进程构建模型指定的单个变体 |
| usd_validate | 独立复核指定变体，向模型返回验收状态或错误样本 |

由 Strands Loop 选择操作、变体次序和是否返工。DeskJob 只管理任务状态、权限、预算和硬性验收。每次最多两个编码候选。模型再次委派时，首版进入 rejected-1，旧验收结果失效。发布要求 desk、repeat、wide 全部独立校验通过，资产哈希未变，重复构建一致且宽度变化符合计划。提前结束返回 INCOMPLETE_ASSET。仍只支持静态书桌，未实现持续会话、自由资产规划或视觉审批。

## 工具接口和进程边界

@tool 在 Core 中暴露函数。调用路径为 [工具](src/hitchcock/desk_tools.py) → [Registry](src/hitchcock/agents.py) → [Adapter](src/hitchcock/coding.py) → Invocation → [stdio 通道](src/hitchcock/stdio.py) → [OpenHands Worker](src/hitchcock/openhands_worker.py)。SDK 导入与工具执行留在 Worker。当前使用自有 JSON-RPC 契约，不宣称支持 MCP。

若独立服务需供不同宿主发现和复用，可在服务边界增加 MCP 适配，另行设计任务授权、取消、超时、Artifact 传递及错误映射。Core 已可导入 [MCPClient](third_party/strands-agents/src/strands/tools/mcp/mcp_client.py)。上游 [strands-mcp](https://github.com/strands-agents/harness-sdk/tree/main/strands-mcp) 提供文档检索服务，本次未引入。配置的名称与权限仍由 Hitchcock 管理。
