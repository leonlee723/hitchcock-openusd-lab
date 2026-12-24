# VERSIONS.md — 版本与兼容性台账

> Hitchcock v0.3 · 2026-12-20

当前运行证据以本文件末尾 Phase 00 实测增量及对应报告为准。初始候选表保留选型历史。产品功能状态见 [README](README.md)。

## v0.3 · 2026-12-20

架构计划采用受管 Python 与 uv、三个 Registry、独立 OpenHands Worker、Strands 进程内 Agent 和 CLI。当前包和根锁仍为 0.2.0 / CPython 3.12.12，新 SDK 使用独立锁。研发仓库已建立[基线](reports/v0.3/baseline.md)。旧 Stage 和实验状态按原报告保留。

| 范围 | 目标与待锁定项 | 状态 |
|---|---|---|
| 前置调查 | [架构审核与依赖调查](reports/v0.3/phase0/README.md)，首选同版 CPython 3.12.12、独立环境与进程 | PASS |
| Phase 1 | [Linux x86_64，uv 0.13.15，CPython 3.12.12 和 3.13.13](reports/v0.3/phase1/README.md) | PASS |
| Phase 2 | [协议 v1、stdio JSON-RPC 2.0、probe.input.v1 / probe.output.v1](reports/v0.3/phase2/README.md)，复用两套 3.12.12 环境 | PASS |
| Phase 3 | [P3-05 源码构建与独立安装](reports/v0.3/phase3/README.md)和 [P3-07 Git Subtree 更新](reports/v0.3/phase3/subtrees.md)通过 | PASS |
| Phase 4 | [Registry、Adapter 与工具事件](reports/v0.3/phase4/README.md)通过 deepseek-flash 和 deepseek-v4-pro 实测 | PASS |
| Phase 5 | [Prop 同进程、OpenHands 跨环境、OpenUSD 26.11、书桌及独立校验](reports/v0.3/phase5/README.md) | PASS |
| Phase 6 | 新组件和传输替换、接入文档与回归矩阵 | NOT_RUN |

### Phase 0 选定的源码基准

| 包 | Tag / Commit | 声明与调查结果 |
|---|---|---|
| strands-agents 1.70.0 | python/v1.70.0 · 28fad81faac0d841153f224f3c7b8700755ff982 | Python ≥3.10，Core 默认共 48 包 |
| openhands-sdk 和 openhands-tools 1.73.1 | v1.73.1 · 4193e0421bc7cc2de24375888e46ff2985fbf751 | Python ≥3.12，SDK 与 Tools 同环境，Linux 实装 178 包 |

[解析复核方法](docs/learning_notes/v03-phase0.md)使用开发机 uv 0.13.15。Phase 1 按用户要求补入 Tools，较最初仅 SDK 的 131 包增加 47 包。Phase 1 两个 SDK 均使用受管 3.12.12。见 [Core 锁](integrations/strands/uv.lock)、[OpenHands 锁](integrations/openhands/uv.lock)及[源码哈希](third_party/README.md)。3.13.13 仅验证解释器。

完整编号见[路线图](ROADMAP.md)。原产品规划的用户 Git、SQLite、NVIDIA 集成与专用安全沙箱均不在本期台账中验收。下方的历史调研和局部实测仅说明当时状态。

## Phase 00 初始候选表（历史）

| 组件 | 候选策略 | 实际版本/commit | 状态 |
|---|---|---|---|
| Ubuntu / kernel / glibc | 本机审计 | TBD | NOT_RUN |
| GPU / NVIDIA driver | RTX 3080 Laptop 16GB（历史配置） | TBD | NOT_RUN |
| Python | 3.12 优先评估；按 SDK/wheel/源码兼容选择 | TBD | NOT_RUN |
| uv / pytest | 锁定实际版本 | TBD | NOT_RUN |
| OpenUSD core + Imaging | 26.11 候选；源码 tag/commit | TBD | NOT_RUN |
| Storm / usdview / Qt | 与 USD 构建匹配 | TBD | NOT_RUN |
| Cycles Hydra | 官方源码 commit，核对 BUILDING.md | TBD | NOT_RUN |
| RTX / ovrtx / ovstage | 兼容的 SDK 版本组合 | TBD | NOT_RUN |
| Kit fallback | 仅必要时研究 | TBD | NOT_RUN |
| OpenExec | 与 USD 同源码版本 | TBD | NOT_RUN |
| CMake / Ninja / GCC / GDB | 本机及上游要求 | TBD | NOT_RUN |
| CUDA / OptiX | 驱动与后端支持匹配 | TBD | NOT_RUN |
| NumPy / SciPy / trimesh / Warp | 按需锁定 | TBD | NOT_RUN |
| MaterialX / OpenSubdiv | 与相关 native build 匹配 | TBD | NOT_RUN |
| FFmpeg | 记录版本与编码器 | TBD | NOT_RUN |
| Codex / model | 每次实验记录实际可见版本 | TBD | NOT_RUN |

## 环境策略
core、rtx、cycles、openexec 可隔离 Python 与 native runtime；Storm 与 Cycles 仅在 ABI 已验证时共用 USD 安装前缀。uv.lock 管理 Python 依赖；源码 commit、submodule commit、CMake cache、编译器、编译选项、Python ABI、USD/MaterialX/TBB 等依赖另记录。避免 pxr wheel 与源码 build 在同进程混用。每个后端独立记录 PATH、PYTHONPATH、PXR_PLUGINPATH_NAME、动态库搜索路径（不得含秘密）。

## Phase 00 核查步骤
1. 审计本机，读取对应版本官方构建说明，确定兼容交集；不要先盲目安装最新版。
2. 记录每套环境创建命令、依赖来源、下载许可、构建路径和 commit；使用独立前缀。锁定版本后才生成可复现脚本。
3. 分别测试 import pxr、usdview、最小 USD、插件发现、实际渲染和 GPU 设备。核对 Python 路径及动态库来源；Linux 可用 ldd/readelf 辅助。
4. 版本升级单独提交，先运行 smoke + 回归 fixture，再更新台账。不能运行时写 blocker，不覆盖原通过版本。

## 兼容矩阵（初始全待测）
| 特性 | Storm | RTX | Cycles Hydra |
|---|---|---|---|
| 加载 stage/relative references | NOT_RUN | NOT_RUN | NOT_RUN |
| Mesh/instancing/transforms | NOT_RUN | NOT_RUN | NOT_RUN |
| Camera/time samples | NOT_RUN | NOT_RUN | NOT_RUN |
| Preview Surface baseColor/metallic/roughness | NOT_RUN | NOT_RUN | NOT_RUN |
| UV/纹理/透明/MaterialX/OpenPBR | NOT_RUN | NOT_RUN | NOT_RUN |
| Rect/Dome lights、阴影 | NOT_RUN | NOT_RUN | NOT_RUN |
| Skeleton skinning | NOT_RUN | NOT_RUN | NOT_RUN |
| BlendShape weights | NOT_RUN | NOT_RUN | NOT_RUN |
| Motion blur / depth of field | NOT_RUN | NOT_RUN | NOT_RUN |
| Offscreen frame sequence | NOT_RUN | NOT_RUN | NOT_RUN |
| GPU/OptiX/资源释放 | NOT_RUN | NOT_RUN | NOT_RUN |

每格链接独立报告，包含版本、fixture、命令、图像、误差、status；不支持与尚未测试分开记录。

## v0.2 领域编程依赖台账
| 对象 | 锁定内容 | 状态 |
|---|---|---|
| Codex / 主模型 | CLI 版本、实际模型 ID、可见 reasoning 配置及预算 | NOT_RUN |
| API Knowledge Pack | USD commit、Python ABI、文档版本、探针 hash、知识包 commit | NOT_RUN |
| types-usd | 实际版本、覆盖范围、与运行时差异 | NOT_RUN |
| NVIDIA Skills / USD Content Agents | commit、具体启用 skill、外部调用权限 | NOT_RUN |
| USDCraft SDK / dataset | 分开记录 commit/revision、样本来源与许可 | NOT_RUN |
| USD Code NIM | 候选 nvidia/usdcode-llama-3.1-70b-instruct；核查实际可用 ID、端点、价格及数据政策 | NOT_RUN |
| openusd-mcp / OpenUSD-AI / vchar | 候选名称，先确认仓库、版本、工具 schema、权限 | NOT_RUN |
| Benchmark fixtures | prompt、输入、评分脚本及环境 hash | NOT_RUN |

历史对话的型号、版本、推理时长和外部榜单不视为已验证。模型服务无法锁定权重时记录服务日期和返回标识；不推断隐藏推理时间。类型存根与运行时冲突时禁用相应提示并登记差异。

## 2026-12-17 · Phase 00.1 实测增量（优先于初始 TBD）

| 项目 | 当前选择 | 证据及状态 |
|---|---|---|
| 主机 | Ubuntu 22.04.5，6.8.0-149-generic，glibc 2.35，GCC/G++ 12.3，GDB 12.1，FFmpeg 4.4.2 | [审计](reports/phase00/audit.log)，编码 NOT_RUN |
| GPU | RTX 3080 Laptop 16 GiB，580.196.07，SM 86 | [GLX 和隔离测试](reports/phase00/tools.log)，仅设备选择 PASS |
| CUDA | 用户指定 12.8，nvcc 12.8.93，libcudart 12.8.90 | [编译和实机执行](reports/phase00/cuda.log) PASS。所有研究线均禁止自动选用 13，依赖强制要求其他版本时另报 |
| 解释器 | CPython 3.12.12，uv 0.13.15，pytest 9.2.0 | [环境安装](reports/phase00/uv.log) 与 uv.lock，环境测试 PASS |
| 工具 | CMake 3.31.10、Ninja 1.13.2、PySide6-Essentials/shiboken6 6.8.3、PyOpenGL 3.1.9 | [可执行与导入检查](reports/phase00/tools.log) PASS，usdview 另验 |
| 源码 | OpenUSD v26.11.1 (96c1989167d2aaab5bd34627f32a321a6b79866b)，oneTBB 2021.12.0，OpenSubdiv 3.6.1 | [下载记录](reports/phase00/sources.log)，实际构建分项见阶段报告 |

环境入口为 bash environments/core.sh，所有路径限子进程。后续引入预编译 wheel 仍需单独检查随包 CUDA、RPATH 和已加载库，不能从本次探针外推。初始兼容矩阵未验收的格子继续记 NOT_RUN。

2026-12-17 实测补充：oneTBB、OpenSubdiv、OpenUSD 源码安装 PASS。pxr 实际版本 (0,26,11)，Storm/NVIDIA GL 三视角校准与 usdview 启动 PASS，详见 [构建与评测报告](reports/phase00/bootstrap.md)。主环境 Exec 显式关闭，独立 E0 NOT_RUN。DC-00 输入提交 a6dd6c0666be8d275a9c4e73e81841c2a6722bcb，评分器与环境见 [v1 清单](benchmarks/domain_coding/T01/freeze/manifest.sha256)，正式采样 3/3，用户盲评 NOT_RUN，模型 ID 与推理设置不可测。

2026-12-17 · [提示词原型](reports/phase00/prompts/README.md) v0.1.1。NVIDIA usd-content-agents 0709377ed35fb066361a0d6735d21984b885fe36 仅 Joint Agent 提示模块离线验证 PASS，完整运行 NOT_RUN。

## 2026-12-24 · OpenDCC 专项 Phase 0

[OpenDCC 源码锁](upstream.lock.yaml)为 opendccplatform/OpenDCC 的 dev 分支 270d2f6，Qt.py 2.0.5，CMake project 0.4.0.0，Linux 最小宿主使用 Clang 14、Python 3.10.12、OpenUSD 24.05、Qt 5.15.3、PySide2/Shiboken2 5.15.2 和 pybind11 3.0.1。[宿主实测](reports/opendcc-phase0/platform/bridge/events.jsonl)与后台隔离。[ABI 探针](reports/opendcc-phase0/abi.log)验证现有 OpenUSD 26.11、Python 3.12.12、Storm 枚举与独立 SDK 导入。Qt6 预览环境不能证明 Studio 的 Qt5/PySide2 兼容。[验收状态](PHASE_0_REPORT.md)独立记分。

## OpenDCC 专项 Phase 0.1

Studio 与直接使用 USD 的 Worker 已切换到 [统一原生锁](runtimes/native-deps.lock.yaml)，配置 ID 为 usd-v26.11.1-7581aa85e3918720，CPython 3.10.12、Qt 5.15.3，原上游 pin 不变。24.05 与旧 3.12 绑定仅用于历史研究。[真实验收](PHASE_0_1_REPORT.md)按进程和平台分别判定。

## OpenDCC 专项 Phase 0.2

[原生兼容组](docs/architecture/NATIVE_RUNTIME_MODERNIZATION.md)采用同一 OpenUSD 和 OpenDCC pin，升级到 Qt / PySide / Shiboken 6.8.3、CPython 3.12.16、Embree 3.13.5 + oneTBB 2021.12.0。新配置 usd-v26.11.1-ec284aa60e6c60ce。旧 0.1 配置从同名阶段的 Git tag 读取。实际验收见[专项报告](reports/PHASE_0_2_REPORT.md)。
