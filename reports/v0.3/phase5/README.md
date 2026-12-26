# Phase 5 · 从一句中文需求到参数化书桌

2026-12-21 · 主线 P5-01 至 P5-09 **PASS**。基线为 pre_phase4（44dcf69a6e54d018efc8eefe20caf2a506d4f431）加本地 Phase 4、5 工作区。Linux x86_64，受管 CPython 3.12.12，Strands 1.70.0，OpenHands SDK 与 Tools 1.73.1。独立资产环境为原有 OpenUSD 26.11。旧 Phase 00 仍为 PARTIAL。Cycles、OpenExec 和 Phase 6 本轮各为 NOT_RUN。

> 制作一张宽 1.4 米、深 0.7 米、高 0.76 米的胡桃木书桌，四条桌腿，正面一个抽屉，黄铜拉手。

| 原宽 1.40 m | 加宽至 1.60 m |
|---|---|
| ![原宽 Storm 预览](desk.png) | ![同机位加宽 Storm 预览](wide.png) |
| [原始资产](chat/desk.usda) | [加宽资产](chat/wide.usda) |

两张图均来自实际 Storm 输出，已查看。桌面、四腿、前面板及拉手可辨，抽屉与桌面同色，边界对比弱。内部结构用独立测量核对。使用单色胡桃木和黄铜参数，无纹理、倒角、抽屉运动或近景艺术验收。相机和地面只存在于[检查层](../../../experiments/desk/review.usda)。

## Strands Agent Loop 更新

[新实现与验证](loop/README.md)已将 Prop 的工具选择交给 Strands。下文保留首次 Phase 5 的运行记录，原自动返工属于当时的 Python 编排。

## 首次实测与证据

| 验收项 | 结果 |
|---|---|
| P5-01、02 | [定义](../../../configs/agents.toml)将 prop 注册为 Internal。对话任务的[副导演](chat/director.json)与[Prop](chat/trace.jsonl)同为 PID 2350640，共用 .lab/p1/envs/core、同一解释器及 director 模型配置，各自初始化 Strands 会话 |
| P5-03 | 由 Registry 调用 coding.openhands，PID 2350793，环境 .lab/p1/envs/openhands。子任务 code-9b28b56bd36341499c0d9d8c20dc53a2 通过 delegate 事件关联主任务 |
| P5-04 | [规格及计划](chat/spec.json)约束部件和算法接口，OpenHands 生成[Python 源码](chat/solution.py)和[布局测试](chat/test_solution.py.txt)。独立复跑对话版 8 项、直调版 7 项通过 |
| P5-05、06 | 以文件为输入，每次在空工作目录启动 USD 环境。对话原版的执行 PID 2352177，检查 PID 2352256，退出码均为 0。两条路径各生成原版、重建版和宽版，全部通过 [usdchecker](usdchecker.log) |
| P5-07 | [独立校验](chat/desk.validation.json)重新打开 Stage，核对 /Desk、米制、Y-up、24 fps、依赖、世界边界、接地、支撑、抽屉与材质。14 个 Cube，13 个绑定 Wood，1 个绑定 Brass。计划只接受参数化 Cube，其他几何类型拒收，不含网格索引 |
| P5-08、09 | [直调清单](prop/manifest.json)与[对话清单](chat/manifest.json)均为 PASS。结合 [Prop 事件](prop/trace.jsonl)、[对话事件](chat/trace.jsonl)、[离线复核](recheck.log)和[全量测试](all-tests.log)检查 |

使用 https://api.deepseek.com。副导演和 Prop 用 deepseek-flash，编码用 deepseek-v4-pro。副导演只可调用 Prop，Prop 从用户输入提取尺寸，按固定单抽屉书桌计划委派编码。实测为单轮委派，不统计自由规划成功率或长期对话能力。SDK 未提供可靠的费用估算。无新第三方资产，无旧 T01 答案输入。

## 两次直调与一次对话

1. p5-prop-1797789885 约 39 秒，[首次失败](first-failure.log)。独立校验器背板 Z 上界计算错误，另有 14 个未应用 MaterialBindingAPI 的绑定。修正检查公式并增加 API 应用检查，保留原任务。
2. p5-prop-1797789942 约 78 秒。首个候选的布局测试通过，但 [pxr 测得](prop/rejected.json)单位为 0.01、Cube.size 为 2，桌面宽度约 2.8 m。Prop 记录 rejected 并将预期与实测反馈到新编码任务。OpenHands 重新生成的[程序](prop/solution.py)已通过。两次编码 Worker PID 分别为 2346599 和 2348172。之后将显式写入单位和尺寸的要求加入初始提示。
3. p5-chat-1797790032 约 43 秒。副导演委派，单次编码通过。[宽度联动](chat/comparison.json)实测桌面从 1.40 增至 1.60 m，抽屉面板从 1.19 增至 1.39 m，左右腿各向外移动 0.10 m。深度与高度不变，几何容差 0.00001 m。

耗时按 CLI 日志创建和最后写入时间估算。两套程序分别在新目录原参重建，结果各自逐字节相同。不同模型调用生成的源文件和场景序列化可以不同。直调时宽度变化由独立报告核查，后续对话版还输出 comparison.json。增强坐标轴、静态属性检查后，离线重验了六份资产。

## 可复现命令

先完成 SDK bootstrap 和现有本机 OpenUSD 构建。以下命令不调用模型。复核脚本会执行两套已归档程序。

```bash
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
./hitchcock runtime run core experiments/desk/recheck.py
bash environments/core.sh usdchecker reports/v0.3/phase5/chat/desk.usda
bash environments/core.sh usdrecord --abortOnError --renderer Storm \
  --sessionLayer experiments/desk/review.usda --camera /Review/Perspective \
  --imageWidth 960 --colorCorrectionMode sRGB reports/v0.3/phase5/chat/desk.usda .lab/desk-preview.png
```

真实复跑需配置[授权模型](../../../AGENT_HARNESS.md)，会产生云端请求和可能的费用。仅执行可信任务，生成程序以本机用户权限运行。

```bash
task='制作一张宽 1.4 米、深 0.7 米、高 0.76 米的胡桃木书桌，四条桌腿，正面一个抽屉，黄铜拉手。'
./hitchcock agent invoke prop --task "$task"
./hitchcock chat --task "$task"
```

原始任务在 .lab/p1/tasks/<任务ID>/，含 stdout、stderr 和被拒绝的首次尝试。归档将机器前缀换为 &lt;repo&gt;，为测试源码加 .txt 后缀避免自动收集，manifest.json 按归档文件重算大小和哈希。原始程序和资产不改写。见[学习笔记](../../../docs/learning_notes/v03-phase5.md)。
