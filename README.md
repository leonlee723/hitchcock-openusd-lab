# Hitchcock OpenUSD Lab · v0.3

Hitchcock 的长期目标是 AI-native DCC 和影视创作平台。一个主仓库承担 OpenUSD 与程序化创作、运行时集成、Agent Harness 三项研究。v0.3 先在本机证明不同 Python 环境中的组件可以协作，首个前端是 CLI。

**本轮交付目标**　从自然语言生成一张有桌面、四条腿和抽屉的参数化木质书桌。测试副导演调用进程内 Prop Agent，道具师通过 Registry 委派独立 OpenHands Worker 编写程序。在兼容的 OpenUSD 环境执行，再用 pxr 独立验证组合后的资产。保留规格、代码、参数、USD、调用轨迹和验证报告。

## 从哪里开始

| 关注点 | 文档 |
|---|---|
| 当前范围、顺序与逐项验收 | [路线图](ROADMAP.md) · [研发规则](AGENTS.md) |
| 运行边界和三类注册表 | [总体架构](ARCHITECTURE.md) · [运行时管理](RUNTIME_MANAGEMENT.md) |
| Agent 委派、调用和扩展 | [Agent Harness](AGENT_HARNESS.md) · [通信协议](COMMUNICATION_PROTOCOL.md) · [集成指南](INTEGRATION_GUIDE.md) |
| 书桌标准与实验方法 | [资产制作](ASSET_AUTHORING.md) · [实验协议](EXPERIMENTS.md) · [领域编程基准](CODING_LAB.md) |
| 工程基线和研究记录 | [基线核验](reports/v0.3/baseline.md) · [版本台账](VERSIONS.md) · [第三方登记](THIRD_PARTY.md) · [课程](CURRICULUM.md) |

## 状态与使用

v0.3 是架构与研发计划版本。[前置调查](reports/v0.3/phase0/README.md) PASS，[Phase 1 运行时](reports/v0.3/phase1/README.md) PASS。[Phase 2 进程隔离与调用](reports/v0.3/phase2/README.md) PASS。Phase 3 的[构建与独立安装](reports/v0.3/phase3/README.md)和[上游更新](reports/v0.3/phase3/subtrees.md)均 PASS。Phase 4–6 尚未运行。当前包版本仍为 0.2.0。现有开发机可用下列命令复核旧环境，依赖已准备的 .venv 和 .lab 本机构建。

```bash
bash environments/core.sh python -m pytest -q
```

在 Linux x86_64 glibc 开发机上从仓库根目录运行。首次准备需要联网、Bash、curl、unzip 和 GNU coreutils，无需全局 Python 或 uv。缓存和环境默认在 .lab/p1。详见[运行时管理](RUNTIME_MANAGEMENT.md)。

```bash
./hitchcock bootstrap
./hitchcock runtime list
./hitchcock runtime sync openhands
./hitchcock runtime status
./hitchcock runtime doctor
./hitchcock runtime run py313 -V
./hitchcock runtime run core -c 'from strands import Agent'
./hitchcock runtime run openhands -c 'from openhands.sdk import Conversation; from openhands.tools import FileEditorTool, TerminalTool'
bash experiments/runtime/check.sh  # 离线复核需要 bwrap 和可用的用户命名空间
```

Phase 2 提供三个测试服务。每次调用会在受管目录的 tasks/<任务名>/ 下创建一个独立文本文件，stdout 返回 JSON，事件与日志输出到 stderr。单次 CLI 退出会停止 Worker，同一应用内的复用见[接入示例](INTEGRATION_GUIDE.md)。

```bash
./hitchcock service list
./hitchcock service invoke probe.local --task demo --text '镜头一'
./hitchcock service invoke probe.core --task demo --text '镜头一'
./hitchcock service invoke probe.openhands --task demo --text '镜头一' --timeout-ms 5000
```

后续阶段规划的 Agent 命令尚未实现。

```bash
hitchcock agent list
hitchcock agent info openhands
hitchcock agent invoke openhands --task "在任务目录编写并测试一个求长方体体积的函数"
hitchcock agent info prop
hitchcock agent invoke prop --task "制作一张带四条桌腿和抽屉的参数化木质书桌"
hitchcock chat
```

[旧 Phase 00](reports/phase00/bootstrap.md) 为 PARTIAL。OpenUSD 源码构建和 Storm 校准已有证据，[T01 书桌](reports/phase00/t01/README.md)已采样 3/3，用户盲评未完成。它与 v0.3 的真实 Agent 实验分别计分。RTX 成图、Cycles Hydra、OpenExec 均 NOT_RUN。

六阶段跑通后再讨论 NVIDIA USD Content Agents 的位置。[用户项目版本与数据方案](DATA_AND_VERSIONING.md)、OpenHands 安全沙箱、图形界面和电影级资产作为后续工作保留。
