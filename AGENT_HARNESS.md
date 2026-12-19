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
