# EXPERIMENTS.md — AI-Native Benchmark

> Hitchcock v0.3 · 2026-12-20

## 1. 研究假设
H1：USDA/Python 使 LLM 更容易理解和局部编辑场景；H2：Composition 与非破坏性编辑降低误修改及回滚成本；H3：成熟计算库与可复用 SDK 减少从零生成算法的成本；H4：OpenExec 可能改善依赖求值及增量更新；H5：同一权威 Stage 可跨渲染器工作，但功能与质量存在差异。均是待检验假设，不预设 OpenUSD 优于 Blender。

## 2. 实验组
A：Codex+bpy（独立 Gold Standard）；B：直接 USDA；C：pxr Python；D：pxr+已验收 Procedural SDK；E：D+OpenExec（仅适用求值任务）。不是每组都适用于全部任务；不把大型 mesh 强行以手写 USDA 与生成器比较，标 N/A。渲染质量对照与 authoring 效率对照分开，避免混杂。

## 3. 实验清单
| ID | 任务 | 主要测量 |
|---|---|---|
| B01 | 等价白模生成 | 成功率、结构一致、时间 |
| B02 | 只移动指定道具/相机 | 非目标属性误修改 |
| B03 | 参数化椅子/倒角/布尔 | 代码量、重建正确性、计算成本 |
| B04 | 程序人物与骨骼 | 绑定合法、视觉质量 |
| B05 | 行走及拿书 | 动作、约束误差、穿插 |
| B06 | 表情及台词控制 | 目标权重、口型时间误差、可编辑性 |
| B07 | Layer override 与撤回 | 基础文件 hash、composed diff、回滚成本 |
| B08 | 两个镜头复用资产 | 资产重复量、修改传播、连续性 |
| B09 | 完整上下文 vs 局部上下文 | 可见 token、任务成功率 |
| B10 | 视觉反馈后迭代 | 修正次数、画面评分、人工干预 |
| B11 | Python vs OpenExec 求值 | 数值等价、冷启动、增量/全量耗时 |
| B12 | 同一 stage 的不同渲染器 | 特性覆盖、画面、耗时、峰值显存 |
| B13 | 规模递增的重复资产 | 加载时间、内存、payload/实例行为 |

## 4. 公平对照协议
先冻结任务 prompt、输入资产、允许依赖、验收标准、质量目标、环境及最大修复轮数（默认 3，开始前可调整）。同一模型版本/配置、相同任务、干净工作树与独立会话；记录不同工具可见上下文。关键任务每组至少 3 次独立重复，报告所有运行（包括失败）、中位数及范围；不可仅挑最佳样本。SDK 的前期建设成本与单任务成本分开。Blender 旧实验若条件不同，只作参考，不作严格性能结论。

## 5. 指标与定义
首次成功率=首次执行且满足自动和视觉验收的次数/总有效运行数；最终成功率按规定预算统计。人工干预记录次数和内容；生成/修改代码量、命令执行次数、修复次数、耗时分开记录。Token 仅使用实际可见数据，不可获得填 N/A，不猜测。误修改数按非目标 composed Prim/属性差异统计，明确允许变动的下游依赖。渲染耗时区分初始化、逐帧、编码；GPU 峰值记录采样方式。数值误差记录容差与单位。视觉评分 1–5，分别评价构图、材质、灯光、动作、表情、口型；由用户或明确标识的评审方法确认，不把 LLM 主观评分当客观事实。

## 6. 单次实验记录模板
```yaml
id: B01
run: 1
status: NOT_RUN
phase: 01
hypothesis: TBD
model: TBD
prompt_path: TBD
input_commit: TBD
versions_report: TBD
allowed_dependencies: []
commands: []
acceptance: []
first_attempt_pass: null
final_pass: null
repair_count: null
human_interventions: null
tokens: null
elapsed_seconds: null
unintended_changes: null
visual_evidence: []
logs: []
limitations: []
```

## 7. 研究报告
reports/ 下分别维护 phase、cycles、openexec、benchmark 报告。每份包含命令、日志路径、图像/视频、环境、失败复现、结论及下一步。渲染和性能结果不得从他人机器或 Blender 推断为本机测量。实验结束输出技术路线建议：哪些能力直接复用、哪些需要 SDK、哪些需要原生插件、哪些暂不可行，以及实际维护代价。

## 8. Domain Coding Benchmark（新增）
保留 B01–B13 技术底座实验；DC 系列独立回答领域知识和工具增强是否有效。完整分组、T01–T15、错误分类与消融见 CODING_LAB.md。B03 对应 T01–06，B04 对应 T07–11，B05 对应 T10–11，B06 对应 T12–13，B01/B12 对应 T14–15；不要把不同实验组的结果混算。
新增记录字段：dc_group、task_id、knowledge_pack_commit、skill_commit、actual_model_id、reasoning_setting、tool_allowlist、walltime_budget、review_model、api_error_count、error_codes、external_asset_approval、input_hash、output_hash、validation_version、feedback_rounds。不可获得字段填 null/N/A。区分首次运行正确、结构通过、视觉通过、最终任务通过。
## 9. 人物对照与质量等级
A=自写生成算法（允许基础数值工具）；B=成熟几何/形变库增强；C=批准的外部基础网格/骨骼。冻结角色 brief、相机、动作及评价标准；C 只比较质量及控制成本，不计为从零生成成功。L0 白模、L1 可绑定、L2 可控表情及对白的风格化人物（主线）、L3 高精度风格化、L4 写实及皮肤、L5 电影近景微表情（扩展）。记录各等级证据及失败原因，不以主观视觉评分替代拓扑/动画测试。

## 10. v0.3 实施验证

[路线图](ROADMAP.md)保存完整验收 ID。历史产品提案 P00–P10 可从 baseline/pre-v0.3 查看，原 NVIDIA P00 同步要求取消。旧 B 系列、DC 系列与本期验收分开统计。

| 类别 | 最早阶段 | 必须保留的证据 |
|---|---|---|
| 单元测试 | 1 | 错误配置、未知引用、路径和版本检查、失败诊断 |
| Runtime 集成 | 1 | 无全局工具、两套解释器实际执行、同解释器多个环境、独立同步、重复启动 |
| 进程与传输 | 2 | 两组不同依赖的任务、PID、协议帧、错误与日志、超时取消、复用和停止 |
| 上游构建与运行 | 1 提前验证两套 SDK，3 复核 | 源码 SHA、锁、构建日志、导入位置、各自最小运行结果，分项判定 |
| Mock Agent | 4 | 工厂注册、延迟发现、权限、错误注入，仅说明控制流程 |
| 真实 Strands | 4 | 实际 Agent Loop、工具选择与调用、模型和返回事件 |
| 真实 OpenHands | 4 | Worker 内实际 SDK 会话、文件改动、命令与测试、纠错和产物 |
| 端到端书桌 | 5 | CLI 经过测试副导演、Prop 和 OpenHands，跟踪同一任务的生成、执行与独立 pxr 校验 |
| 扩展性 | 6 | 新 Provider、服务、两类 Agent、第二调用入口和替代传输的回归结果与代码差异 |

报告按验收 ID 记录版本、命令、输入、预期、实测、耗时、输出路径、错误和复现方法。记录任务、请求、环境、进程、Agent 与产物的关联，日志脱敏。真实模型调用、费用和传输遵守 AGENTS.md。没有密钥、授权、模型或网络时，继续所有独立测试，列出受阻的真实调用及原因。

测试状态 Passed / Failed / Skipped / Blocked 分别对应通过、失败、明确跳过和前置条件阻塞。跳过项须注明原因，不能计入 PASS。尚未执行为 NOT_RUN，阶段部分满足为 PARTIAL。历史 DC-00、模拟调用、直接 LLM 生成、仅导入成功都不能替代真实端到端证据。
