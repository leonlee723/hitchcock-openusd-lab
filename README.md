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

v0.3 是架构与研发计划版本。[前置调查](reports/v0.3/phase0/README.md) PASS，[Phase 1 运行时](reports/v0.3/phase1/README.md) PASS。[Phase 2 进程隔离与调用](reports/v0.3/phase2/README.md) PASS。Phase 3 的[构建与独立安装](reports/v0.3/phase3/README.md)和[上游更新](reports/v0.3/phase3/subtrees.md)均 PASS。[Phase 4](reports/v0.3/phase4/README.md) PASS，已验证真实 OpenHands 纠错和 Strands 跨进程委派。[Phase 5](reports/v0.3/phase5/README.md) PASS，已跑通真实书桌委派、重建和宽度变体。见 [Strands Loop 复核](reports/v0.3/phase5/loop/README.md)。Phase 6 尚未运行。当前包版本仍为 0.2.0。现有开发机可用下列命令复核旧环境，依赖已准备的 .venv 和 .lab 本机构建。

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

Phase 4 的 [VS Code 工作区配置](.vscode/settings.json)使用 Core 解释器和三个上游源码路径。若已选择其他解释器，可通过 Python: Select Interpreter 切换到 `.lab/p1/envs/core/bin/python`。Pylance 搜索路径不改变运行时隔离。

Phase 4 可查询 Agent，或离线验证 Strands 到 OpenHands 的工具调用。回放会在独立任务目录执行固定的 Python 用例。

```bash
./hitchcock agent list
./hitchcock agent info openhands
./hitchcock runtime run core experiments/agents/check.py
```

真实调用需要已授权的模型和可信任务。首次使用时从[模板](configs/models.example.toml)创建 Git 忽略的 configs/models.toml，分别设置 director 和 openhands 的模型、地址及 api_key 或 api_key_env。支持本地端点和 DeepSeek HTTPS。生成的 Python 以当前用户权限执行。详见[接入条件](AGENT_HARNESS.md)。

```bash
./hitchcock agent invoke openhands --task "实现 volume(a,b,c) 计算长方体体积并编写测试"
```

Phase 5 需要已构建的本机 OpenUSD 环境。以下前两行不调用模型。后两行分别直调 Prop、通过副导演单轮委派，会调用配置的服务并可能产生费用。省略 chat 的 --task 可从标准输入读取一行。输出在受管目录 tasks/<task_id>/ 下，默认根目录为 .lab/p1。

```bash
./hitchcock agent info prop
./hitchcock runtime run core experiments/desk/recheck.py
./hitchcock agent invoke prop --task "制作一张带四条桌腿和抽屉的参数化木质书桌"
./hitchcock chat --task "制作一张宽 1.4 米、深 0.7 米、高 0.76 米的胡桃木书桌，四条桌腿，正面一个抽屉，黄铜拉手。"
```

[旧 Phase 00](reports/phase00/bootstrap.md) 为 PARTIAL。OpenUSD 源码构建和 Storm 校准已有证据，[T01 书桌](reports/phase00/t01/README.md)已采样 3/3，用户盲评未完成。它与 v0.3 的真实 Agent 实验分别计分。RTX 成图、Cycles Hydra、OpenExec 均 NOT_RUN。

六阶段跑通后再讨论 NVIDIA USD Content Agents 的位置。[用户项目版本与数据方案](DATA_AND_VERSIONING.md)、OpenHands 安全沙箱、图形界面和电影级资产作为后续工作保留。

## OpenDCC 独立 Phase 0 · 核心验收通过，G0 资料待补

[验收报告](PHASE_0_REPORT.md) · [SDK 命令](docs/sdk/API_REFERENCE.md) · [离线复验](docs/sdk/SDK_TESTING_GUIDE.md)。本项按 OpenUSD 专项提示执行，独立于 v0.3 书桌里程碑。使用 `./hitchcock dcc` 从标准输入读取单个 JSON。当前跟踪 [opendccplatform/OpenDCC dev](https://github.com/opendccplatform/OpenDCC/tree/dev)，运行 `bash scripts/opendcc/upgrade.sh --check` 检查更新。在 integration/opendcc-phase0 分支打开 [OpenDCC 源码](third_party/opendcc/src)。本机运行 `bash scripts/opendcc/gui-test.sh` 可复验原生 Studio、Storm 和工作层重载。详见[运行说明](docs/architecture/RUNTIME_ARCHITECTURE.md)。

## Phase 0.1 · Linux 统一 SDK

Studio、DCC Worker 与书桌服务使用同一份 OpenUSD v26.11.1。查看[专项报告](PHASE_0_1_REPORT.md)、[构建和测试包](docs/architecture/BUILD_AND_DISTRIBUTION.md)及[OpenDCC 迁移](docs/architecture/OPENDCC_USD_26_11_MIGRATION.md)。已有构建可运行 `bash scripts/unified/slice.sh headless`，在图形会话中去掉 headless 运行完整交互。

## Phase 0.2 · Linux 原生运行时

活动前缀为 `.lab/h`，使用 Qt 6.8.3、CPython 3.12.16 和 oneTBB 2021.12。见[构建顺序](docs/architecture/BUILD_AND_DISTRIBUTION.md)、[依赖与回退](docs/architecture/NATIVE_RUNTIME_MODERNIZATION.md)及[验收报告](reports/PHASE_0_2_REPORT.md)。已有安装可用 `./hitchcock runtime sdk` 查询配置，运行 `bash scripts/opendcc/probe.sh` 核验真实进程。
