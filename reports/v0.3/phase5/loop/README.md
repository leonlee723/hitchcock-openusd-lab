# Phase 5 · Strands Agent Loop 复核

主线 PASS。沿用 pre_phase4 加本地工作区、Phase 5 原始中文书桌输入、Strands 1.70.0、OpenHands 1.73.1 和 OpenUSD 26.11。Cycles、OpenExec 本轮各为 NOT_RUN。

真实任务 p5-chat-1797843211 使用 deepseek-flash 和 deepseek-v4-pro，未配置单独的 Prop 模型。[副导演](director.json)和 [Prop](trace.jsonl) 在 Core PID 4158738，编码进程 PID 4158926 使用独立环境。Core 探针可导入 strands.tools.mcp.MCPClient，找不到 openhands。编码环境能导入 openhands.sdk，找不到 strands。跨进程仍使用 stdio JSON-RPC。真实模型请求可能产生费用，未核算。

[工具事件](trace.jsonl)显示 Prop 调用 plan_desk、openhands 各一次，usd_build 和 usd_validate 各三次。OpenHands 内部自测两次失败后修改了测试文件，第三次通过。独立验证器对 [原版](desk.usda)、[重建版](repeat.usda)、[宽版](wide.usda) 全部通过，另有 [usdchecker 记录](usdchecker.log)和[宽度联动测量](comparison.json)。[归档清单](manifest.json)使用与上一版相同的脱敏规则。已实际检查 [Storm 预览](desk.png)，仍为单色结构样例。

本次真实模型未触发 Prop 重新委派。[离线回放](../../../../experiments/desk/loop_replay.py)使用实际 Strands 循环、脚本模型事件、替代编码器和真实 USD 服务，验证提前结束不交付，失败信息能返回模型，再次编码后可先构建宽版。回放不证明真实模型一定选择返工。

```bash
./hitchcock runtime run core experiments/desk/loop_replay.py
./hitchcock runtime run core experiments/desk/recheck.py
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
```

[回放](replay.log)、[三套程序独立重建](loop-rebuild.log)、[105 项测试](loop-tests.log)通过。真实复跑命令沿用[主报告](../README.md)，需已授权模型。
