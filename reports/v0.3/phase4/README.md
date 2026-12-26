# Phase 4 · Agent Harness 与 OpenHands

2026-12-21 · 主线 **PASS**。基线为本地标签 `pre_phase4`（44dcf69a6e54d018efc8eefe20caf2a506d4f431）加本轮工作区。Linux x86_64，受管 CPython 3.12.12，Core 使用 Strands 1.70.0，独立环境使用 OpenHands SDK 和 Tools 1.73.1。锁和上游源码未变。旧 Phase 00 为 PARTIAL，端到端 USD、Cycles、OpenExec 本轮各为 NOT_RUN。

## 验收结果

| 编号 | 状态 | 实测 |
|---|---|---|
| P4-01、02 | PASS | TOML 与 Python 注册、查询、重复 ID 和错误绑定，内部工厂两次调用只构造一次 |
| P4-03、04 | PASS | 内部测试函数与调用者同 PID。外部 openhands 按需启动，返回后关闭。真实委派 Core PID 2323120，Worker PID 2323309 |
| P4-05 | PASS | deepseek-v4-pro 运行指定错误实现的测试，修改源文件并通过复测和独立验算 |
| P4-06 | PASS | deepseek-flash 依照委派指令选择 openhands 工具并收到两个文件引用 |
| P4-07 | PASS | CLI list、info 和 invoke 可用。通过时 stdout 为 JSON，失败时非零退出，事件及诊断走 stderr |

[脱敏事件摘录](events.log)保留测试摘要、请求 ID、任务、PID、工具、退出码、文件大小和哈希。费用表不认识 local-fixture，警告已保留，回放中的 token 数不能用于计费或性能分析。

## 离线复现

从已 bootstrap 的仓库根目录运行。首轮全量 pytest 91 项通过，用时 43.89 秒，无跳过。独立 Strands 脚本也已通过。

```bash
./hitchcock agent list
./hitchcock agent info openhands
bash environments/core.sh python -B -m pytest -q -s -p no:cacheprovider
./hitchcock runtime run core experiments/agents/check.py
python3 scripts/subtrees.py verify
sha256sum --quiet -c benchmarks/domain_coding/T01/freeze/{manifest,runtime}.sha256
```

CLI 测试使用 pytest 临时目录下的 tasks/volume。回放先把长方体体积写成三边之和，测试 (2,3,4) 应得 24，首次退出 1。下一轮能看到 FAIL，随后改成乘积，退出 0。调用方另验 (5,4,3) 和 (0,2,4)。拒绝额外命令时无执行观察事件。错误实现直接结束会话时返回 TEST_FAILED。首次开发中发现的字节码问题见[学习笔记](../../../docs/learning_notes/v03-phase4.md)和[失败记录](bytecode.log)。

Strands 回放产物保留在 `.lab/p1/tasks/strands-740d19a9b1164626a6a3787bb541af5a/`，再次运行会分配新 ID。两端回复由脚本给定，六次 HTTP 请求只发往本机回放服务。

## 人工审查顺序

1. [定义](../../../configs/agents.toml)和[注册](../../../src/hitchcock/agents.py)是否准确表达调用方、工具、服务和工厂的绑定关系。检查 as_strands_tool 只向模型暴露 task。
2. [编码契约](../../../src/hitchcock/coding.py)与[独立 Worker](../../../src/hitchcock/openhands_worker.py)是否匹配。重点检查动作在执行前获准，编辑使上次测试作废，以及未通过时不会发布文件。
3. [CLI 测试](../../../tests/test_agents.py)和[回放脚本](../../../experiments/agents/replay.py)区分真实执行与预设决策。自写测试通过仍需独立检查结果。

## P4-05 · 真实模型验收

两个角色使用 https://api.deepseek.com。测试时关闭思考模式。仅使用独立的长方体实验，无外部资产。云端调用会发送任务、工作目录、工具输出和生成代码。SDK 缺少该模型的费用映射，未核算费用。以下命令需要配置授权密钥，可能产生费用。

```bash
./hitchcock agent invoke openhands --task 'Regression exercise for cuboid volume(a,b,c). First put the supplied faulty implementation def volume(a,b,c): return a+b+c into solution.py unchanged. Create unittest cases for (2,3,4)=24, zero and fractional dimensions. Run the tests against the supplied code BEFORE changing it. Diagnose the failure, fix solution.py only and rerun. Use only the two specified files and the exact allowed test command. No other commands.'
./hitchcock runtime run core experiments/agents/check.py --live
```

1. [CLI 证据](live-cli.log)记录两次调用。首次模型试图查看目录，约 13 秒后返回 FORBIDDEN。明确告知目录为空并要求直接创建文件后重试，未放宽权限。第二次约 19 秒，Worker PID 2317876。任务预置错误加法，模型创建了[三个测试](p405-1797789251/test_solution.py.txt)，首次退出 1，只修改了[实现](p405-1797789251/solution.py)，再次退出 0。测试后没有改动用例。
2. [真实委派](live-strands.log)首次在主模型流式消息解析处失败，未启动 Worker。修正后约 24 秒完成。主 Agent 收到明确的工具委派指令，实际通过 Strands 调用一次 OpenHands，独立生成[实现](strands-68f1b54338f54e918ea2a639c2b2aa58/solution.py)和[五个测试](strands-68f1b54338f54e918ea2a639c2b2aa58/test_solution.py.txt)，首次测试通过，工具返回两份文件引用。未验证自由任务下的路由策略。
3. [独立复核](independent.log)在 Core 中重跑两组 unittest。另用 itertools.product 对 (0, 0.25, 1, 3.5, 17, 100) 取三维笛卡尔积，逐项比对 math.prod。每份实现通过 216 组。原件在 .lab/p1/tasks 下与报告样本同名的任务目录。报告将测试源文件加 .txt 后缀以免被 pytest 重复收集。

首次失败的原因与修复见[学习笔记](../../../docs/learning_notes/v03-phase4.md)。本次是功能验收，耗时按日志创建和最后写入时间估算，不能据此判断成功率或吞吐性能。

Phase 4 只验证受信任的两文件 Python 任务。生成代码以运行用户权限执行，工具检查不提供系统级隔离。未进入 Phase 5。

## 2026-12-21 · 工作区与模型配置复核

保留工作区已有的 [VS Code 配置](../../../.vscode/settings.json)。新增测试核对解释器配置和四个搜索路径对应的源码文件。首次检查对命名空间包的假设有误，修正后全量 pytest 93 项通过，耗时 48.92 秒。未直接检查 VS Code 界面中的诊断状态。

[模型配置](../../../configs/models.example.toml)将 director 和 openhands 分开。新版 check.py 在不同本地端口回放两组 HTTP 响应，核验主 Agent 2 次请求、编码 Agent 6 次请求和各自的模型名。详见[复核日志](routes.log)。该次测试仅使用回放。

## 2026-12-21 · 独立密钥复核

单元测试读取仓库的 configs/models.toml 并检查两个 api_key_env 引用。双端回放从临时 TOML 读取模型名、地址和自定义密钥变量名，两端分别验证每次请求的 Bearer 头，并检查 HTTP 请求正文未出现测试密钥。全量 pytest 94 项通过，耗时 43.76 秒。见[认证验证记录](auth.log)。该次测试仅使用回放。

## 最终回归

[回归记录](regression.log)保留首次真实委派断言失败、修正后的离线双端回放和 95 项 pytest 通过结果。三个上游子树和 T01 冻结清单复核通过。
