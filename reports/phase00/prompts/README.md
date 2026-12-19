# Phase 00.4 · 提示词管理实验 2026-12-17

主线 PARTIAL。离线消息拼装及 NVIDIA 局部测试 PASS，模型调用、优化效果、完整 Content Agents 工作流、独立 NVIDIA Skills 集成、Cycles 与 OpenExec 均 NOT_RUN。未增加 Agent 运行时、外部资产或服务调用。DC-00 输入、评测器、环境和三个封存样本校验无变化。

## 上游机制与实测

固定 [usd-content-agents 0709377](https://github.com/NVIDIA-Omniverse/usd-content-agents/tree/0709377ed35fb066361a0d6735d21984b885fe36)。上游 [AGENTS.md](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/AGENTS.md) 明确定位为工作流参考实现。审阅 [CLI 提示构建器](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/agentic/packages/content_workflow_cli/content_workflow_cli/prompts.py)、[关节提案 Skill](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/agentic/.agents/skills/content-articulation-proposal/SKILL.md) 和 [材质提示安全处理](https://github.com/NVIDIA-Omniverse/usd-content-agents/blob/0709377ed35fb066361a0d6735d21984b885fe36/apps/material_agent/material_agent/prompt_security.py)。不能据此假设全部工作流都保留独立消息角色。

[Joint Agent 提示库](https://github.com/NVIDIA-Omniverse/usd-content-agents/tree/0709377ed35fb066361a0d6735d21984b885fe36/apps/joint_agent/joint_agent/prompts) 的 schema、library、matching、rendering 四个原始模块按 SHA-256 校验，以独立 Python 3.12.12 环境和一条 UR10e YAML 文本条目执行。依赖准备联网，实际模块测试在 bwrap 断网环境运行。未运行其余 Agent。

- [首次日志](nvidia-first.log)记录 E11 测试假设错误。误以为完整中文句必定不匹配。检查 _normalize 后发现它会剔除 ASCII 字母数字之外的字符。修正预期、加入英文和否定反例，未修改上游代码。
- [复测日志](nvidia.log)中 UR-10e、帮我分析 UR10e 的关节、不要用 UR10e 均命中，英文 analyze UR10e joints 和书桌未命中。此接口原用于结构化资产信号，不能把结果推广到整个产品的自然语言理解。
- 两个系统提示渲染函数均保留 7 个组件名，输出分别 2840 和 341 字符。删除视觉线索后校验拒绝数据。此处只验证字符串及本地结构校验，未提交给 LLM。

## 自有原型

[规则](../../../experiments/phase00/prompts/cards.json) 和 [使用说明](../../../docs/learning_notes/phase00-prompts.md)。示例三组为 [raw](v011/raw/messages.json)、[base](v011/base/messages.json)、[auto](v011/auto/messages.json)，[命中记录](v011/auto/audit.json)与消息分开保存。初稿 desk/ 漏掉材质和参数化，0.1.1 补齐。仅提供规则选择、角色分离和来源记录，未测质量提升。

```bash
bash experiments/phase00/prompts/check-nvidia.sh
bash environments/core.sh python -m pytest -q
```

[项目测试 30/30](pytest-final.log)。上游源码只放在忽略目录 .lab/ca-review，复现脚本按固定提交取回必要文本。主项目 uv.lock 未改动。
