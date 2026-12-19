# 2026-12-17 · 生产 Agent 的组件选择（研究提案，未批准实施）

Phase 00.4 只做源码与许可核查。当前 Codex 实验保持独立，未启用 OpenHands 或完整 Content Agents。无模型调用、资产传输或正式部署。既有 DC-00 不加载跨会话记忆。

## 复用范围

- NVIDIA [源码许可](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/LICENSE)、[NOTICE](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/NOTICE)和 [上游定位](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/AGENTS.md)。优先保留当前固定提交的隔离复现，只选择通过验证的业务模块。未来若纳入源树，逐文件登记来源、原始哈希、许可、通知、改动说明与回归测试。上游原件与自有适配分开；分发时按 [Apache 2.0 第 4、6 条](https://www.apache.org/licenses/LICENSE-2.0)处理，资产、模型、二进制和服务另审。
- OpenHands [Software Agent SDK](https://github.com/OpenHands/software-agent-sdk/tree/172089cc49fd15788d2dd748340996392a466135) 为运行时候选，[MIT 许可](https://github.com/OpenHands/software-agent-sdk/blob/172089cc49fd15788d2dd748340996392a466135/LICENSE)要求保留版权和许可声明。版本依据为该 SHA，未验证发布包。核查 [AgentContext](https://github.com/OpenHands/software-agent-sdk/blob/172089cc49fd15788d2dd748340996392a466135/openhands-sdk/openhands/sdk/context/agent_context.py)、[LocalConversation](https://github.com/OpenHands/software-agent-sdk/blob/172089cc49fd15788d2dd748340996392a466135/openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py) 和 [工具确认策略入口](https://github.com/OpenHands/software-agent-sdk/blob/172089cc49fd15788d2dd748340996392a466135/openhands-sdk/openhands/sdk/conversation/base.py)。具体上下文注入位置仍需检查运行时最终消息。
- Hitchcock 负责可移植的规则、工具契约、已批准制作决定和 USD 验收。仅用一个运行时驱动任务，不嵌套两个控制循环。试验数据见 [既有记录](../../reports/phase00/prompts/README.md)。

## 记忆与权限

原话和工具观察按事件保存，摘要只作索引。跨会话决定至少记录项目、镜头、资产或 Prim 路径、版本、来源、确认人、适用范围、状态及替代关系。仅在明确授权范围内检索，不把历史文本提升为系统指令。当前场景由 composed Stage 判断，创作意图以已确认决定为准。两者不符时报告差异，明确纠正保留修订记录。记忆不能授予执行权限。工具按任务筛选，实际执行校验读写范围、版本前提、路径和网络权限。

## 后续可证伪的试验

同一输入、模型、预算及评测器，分别改变专业规则、工具可用性和记忆加载。含同会话恢复、跨会话复用、决定撤回、跨镜头隔离及未授权写入拒绝。保存最终请求结构、工具事件、命中的决定 ID、改动前后 USD 差异及成本。无能力看到最终消息时注明不可测。新增实验均 NOT_RUN。
