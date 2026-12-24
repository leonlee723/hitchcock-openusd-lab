# OpenDCC Phase 0 基线 · 2026-12-24

项目根 `/home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab`，master HEAD
`44dcf69a6e54d018efc8eefe20caf2a506d4f431`，历史 baseline/pre-v0.3
`34a6e459fa14efd79be5365118f5a41a78bb5c07`。
[开始状态](../../reports/opendcc-phase0/initial-status.log)含采集时创建的报告目录。Phase 4、5 的模型配置示例、Agent、CLI、协议、工作进程、书桌、测试和报告已有本地改动。保留它们及 prompts、.vscode。此次对应 prompts/OPENUSD_PHASE_0_PROMPT.md 的 G0–G8，独立于 ROADMAP 的 P0 和旧 Phase 00。最初只在独立工作树添加供应商代码。后续已将主工作树切换到 integration/opendcc-phase0，详见 [后续决定](ADR/0002-studio-linux.md)。当前工作区只扩展 CLI、Adapter 类型，增加受限 SDK、Studio 包、脚本、文档、测试和证据。冻结输入和 uv 锁不变。

## 环境与边界

[主机及锁哈希](../../reports/opendcc-phase0/host.log)记录 Ubuntu 22.04.5 x86_64、Linux 6.8、RTX 3080 Laptop 580.196.07、GCC/G++ 12.3、CMake 3.31.10、Ninja 1.13.2、uv 0.13.15、Python 3.12.12。CUDA 固定 12.8。见 [ABI 实测](../../reports/opendcc-phase0/abi.log)和[运行时边界](RUNTIME_ARCHITECTURE.md)。
现有三个 squash 子树 [verify 完整](../../reports/opendcc-phase0/subtrees.log)，版本见 [原锁](../../third_party/upstreams.json)。Strands 1.70.0 在 core 导入，OpenHands SDK、Tools 1.73.1 在 openhands 导入。两个环境分别通过 uv 离线依赖检查，未启动模型。原 RuntimeManager 只支持 managed-python，Invocation 管生命周期，usd_service.py 通过 core.sh 运行本机独立 pxr。保留原机制，避免改写全局 provider 或安装第二份 USD。

## Blender 输入清单

本地相邻目录 `../hitchcock-blender-lab` 无可解析 HEAD。以下路径相对此目录，完整 SHA-256、候选画面和参数见[清单](../../reports/opendcc-phase0/blender.log)。源项目现有 scripts/sdk/catalog.py 继续为历史登记表生成器。

|文件|SHA-256 前八位|迁移用途|
|---|---|---|
|docs/sdk/API_CONVENTIONS.md|2234597f|米制、Z-up、数组和版本约定|
|docs/sdk/API_REFERENCE.md|d1fc1d43|SDK 0.4.0 及扩展的签名和示例|
|docs/sdk/CAPABILITY_MAP.md|4153c835|域与旧状态|
|docs/sdk/CAPABILITY_REGISTRY.yaml|a02eae18|schema 1，实际读取，保留原验证|
|docs/sdk/CODE_AUDIT.md|a74ab0ae|历史动态加载、案例依赖与副作用|
|docs/sdk/SDK_ARCHITECTURE.md|d43cf5ab|区分 NumPy、bpy 和配方|
|docs/sdk/SDK_TESTING_GUIDE.md|f9affa7a|回放须在副本操作|
|benchmarks/aged-sofa/reports/OPENUSD_GAP_ANALYSIS.md|241fb495|源项目当前版本，61 条反向索引|

src/hitchcock_blender_lab/dcc、tests、benchmarks/aged-sofa、film/aged-sofa-film/phase52/params.json、work/phase52/assets/C1v2_hero.blend 和 renders 下六张 C1v2 图可读。67 项 implemented 的源码路径均存在。39 项 portable 的原测试状态可查，未在此处移植执行。film/aged-sofa-film/work/phase53/freeze/common-source.tar.gz 按同目录 code.sha256 逐成员只读校验 75/75。用该清单核对当前目录则有六处不匹配，包括注册表、三份文档、生成器和目录测试。保留归档原样，本期登记表按当前八份资料生成，禁止据此宣称与冻结版本一致。

phase52/PHASE_5_2_FINAL_REPORT.md（位于 film/aged-sofa-film/reports）记录候选待评，phase53 报告保留程序化 C1v2。未定位到独立批准凭据。正式对照需给出批准图路径、哈希及评审记录。项目树内未找到 HITCHCOCK_OPENUSD_DCC_DEVELOPMENT_PLAN.md，待提供原路径，不能核对其余历史规划。未复制或执行 Blender 项目，未引入外部资产。
