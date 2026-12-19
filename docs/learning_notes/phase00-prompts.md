# 自然语言输入和领域规则分离

原 T01 指令同时给出尺寸、命名、几何选项和验收条件，适合测量受约束的执行能力。若要测自主设计，应保持简短原始输入不变，独立记录系统提供了什么。不能要求模型猜出未公开的精确路径、部件数或容差。自然输入实验需要按公开意图、功能合理性、可编辑性与视觉质量另设验收。不得直接与原 T01 成功率混算。

## 本地使用

从项目根执行。默认只输出 JSON 数组，不发请求，不写盘。

```bash
bash environments/core.sh python experiments/phase00/prompts/compose.py '做一张木质书桌，尺寸可调'
bash environments/core.sh python experiments/phase00/prompts/compose.py '调整书桌旁的相机' --exclude desk --save outputs/prompts/camera-01
bash environments/core.sh python experiments/phase00/prompts/compose.py --mode raw < benchmarks/domain_coding/T01/input/prompt.txt
```

保存模式会把原文写入本机文件，新目录已存在时拒绝覆盖。messages.json 是模型请求的消息部分，audit.json 仅供实验记录。只有固定库文本进入 system。用户文本只用于匹配和 user 内容。角色字段在序列化时分开，实际优先级取决于调用端。这里没有修改当前 Codex 会话或验证传输，也没有证明对抗提示注入的鲁棒性。

## 维护与实验

- 维护 experiments/phase00/prompts/cards.json。每条给出固定 ID、来源、匹配词、术语解释或检查要求。变更时更新版本，加入命中、误命中和否定测试。历史输出保留原文和哈希。新条目须人工审查，不自动把用户文本写入系统库。
- 只有 raw 不添加实验消息，base 加项目通用规则，auto 加通用规则与各匹配专项。raw 仍受宿主安全和项目约束。对明确目标可用 --exclude 重复排除专项。简单否定、中文子串和英文词边界只能处理部分表达。例如「只改书桌旁的相机」可能附加无关书桌规则；「不要黑色的书桌」无法据此判断用户是否还需要别的颜色。实际使用先检查 audit。
- 建议单独冻结自然输入集，每条原文各跑 raw、base、auto，保持模型、工具、预算和评分相同。另用相同增强文本分别放入 system、user 做角色消融，避免同时改变知识量和角色。比较首次成功、几何缺陷、非目标改动、误加规则、可见 token 与人工修改量。每组至少三次，当前模型实验 NOT_RUN。
- 参考 NVIDIA Joint Agent 的结构化知识、匹配和完整性校验，保留自有语义与规则库。参见[源码对照和离线验证](../../reports/phase00/prompts/README.md)。
