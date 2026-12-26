# Phase 4 · 如何确认委派真的执行了

[Strands Model](../../third_party/strands-agents/src/strands/models/model.py) 的流事件可以固定工具选择。运行 `./hitchcock runtime run core experiments/agents/check.py`，观察 toolUseId 对应的 toolResult。Core 仅加载 Strands，OpenHands 的 PID 应不同。回放可以定位工具和传输问题，不能验证模型的规划能力。

[OpenHands 本地会话](../../third_party/openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py)结合[确认策略](../../third_party/openhands-sdk/openhands/sdk/security/confirmation_policy.py)使用。arun 暂停等待确认时检查当前分支的所有待执行动作，全部符合约束后才能继续。错误命令预期产生 FORBIDDEN，且没有对应的执行结果。finished 只表示会话结束，仍要检查最后一次写入后的测试结果。

## E12 · 快速重写后仍执行旧实现

[首次运行](../../reports/v0.3/phase4/bytecode.log)中两次测试都退出 1。加法和乘法源码长度相同，同一秒重写时可能复用基于时间戳和大小的 pyc。新任务使用空目录，从首次测试就用 `python -B -m unittest -v test_solution` 避免写入缓存。-B 本身不会禁止读取已有缓存。复测退出码依次为 1 和 0，调用方再用两组输入独立检查。

按[阶段报告](../../reports/v0.3/phase4/README.md)复现。若要扩展到业务生成器，需另定输出契约和业务校验。当前只接受两个文件，且每次尝试必须使用新任务目录。

## 2026-12-21 · 分离编辑器与运行时配置

Pylance 的 extraPaths 指向可导入包的父目录。Core 运行时由 editable 安装定位 strands，Worker 用独立环境定位 openhands。编辑器能解析两个包并不能证明任意一个解释器能同时加载它们。首次检查误假定 hitchcock 有 __init__.py，实际是命名空间包，测试改查 agents.py。

[Strands LlamaCppModel](../../third_party/strands-agents/src/strands/models/llamacpp.py)会追加 /v1/chat/completions，因此适配器去掉配置末尾的 /v1，OpenHands 保留它。复用 Core 已有客户端，无需增加依赖。运行 check.py 时主模型走 SSE，编码模型走非流式 JSON。通过两个不同端口接收到的模型名、请求次数与工具返回值检测串用配置。

## 2026-12-21 · API Key 的读取与验证

[模型配置读取](../../src/hitchcock/models.py)用 tomllib 解析模型名、base_url 和 api_key_env。主 Agent 用 Strands 的 httpx 客户端设置 Bearer 头。OpenHands 进程使用白名单环境，必须在启动时显式传入该角色的密钥。Worker 读取并移除变量后传给 SDK 的 LLM 构造函数。

默认回放使用临时 TOML，去掉模型名与地址的环境变量覆盖，使用独立随机密钥。两个 HTTP 服务在解析请求正文前检查认证头，错误则返回 401。只记录是否通过。该测试覆盖配置解析、传输和 SDK 实际发出的请求，未调用真实模型。

## 2026-12-21 · P4-05 真实推理

- E12，工具权限。真实 OpenHands 首先尝试查看任务目录，被拒绝。提示中说明目录全新、只准创建两个文件、禁止前置 shell 命令后通过，保留原有校验。任务提供错误加法，模型在测试失败后改为乘法。此实验验证根据反馈修复已知缺陷。
- E12，流式协议。首次真实 Strands 调用未产生工具结果。实测 DeepSeek 在启用 include_usage 时给非末尾数据块附带 usage=null。[Strands 1.70.0 流解析](../../third_party/strands-agents/src/strands/models/llamacpp.py)只检查 usage 键是否存在，随后跳过同块的工具增量。对 DeepSeek 移除 stream_options，实测工具增量恢复。将文本工具返回值序列化为字符串，按 [DeepSeek 接口](https://api-docs.deepseek.com/guides/thinking_mode/)关闭思考模式。适配器覆盖 SDK 的内部 _format_request，升级时需重测。
- [真实报告](../../reports/v0.3/phase4/README.md)区分直接调用和指定工具委派。程序在本机配置文件支持 api_key，Git 只收录无密钥的模板。独立 Worker 的 Python 代码仍有当前用户权限，限定可信任务。
