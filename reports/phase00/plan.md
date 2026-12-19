# Phase 00 · 确认后执行顺序

> 2026-12-17 已确认执行，CUDA 固定 12.8。以下为原计划，最新实测见 [实施记录](bootstrap.md)。

以下各步骤均为 NOT_RUN。目标是取得可复现的原生能力样本、最小程序化资产和真实渲染证据。当前不进入 Phase 01，不制作正式书房或人物。

## 00.1 隔离工具链和依赖登记

- 复查 git 状态与九份原文哈希，保留原有文件。按 [审计候选](README.md) 核对固定源码、子模块、构建脚本下载项、许可及 NOTICE，更新 THIRD_PARTY.md、VERSIONS.md。分开登记源码、二进制和传递依赖。涉及商业许可、系统改动或外部资产先单独确认。
- 创建 pyproject.toml、uv.lock 和 environments/ 下独立配置。首选 pyenv 3.12.12 + uv，项目内锁 pytest、CMake 3.27 以上的兼容 3.x、Ninja 和经核实的 Qt/PyOpenGL。先验证解释器、编译和动态链接，按实际缺口补 TBB、OpenSubdiv 等。禁止修改全局 Python、系统库或驱动。
- 原生源码、构建、安装分目录，按 commit 与编译配置分前缀，大目录排除出 Git。建议先以 4 个并行作业构建，记录用时、内存峰值及磁盘余量后调整。保存环境变量白名单、源码 SHA、下载校验、CMakeCache、编译器、Python ABI 和命令日志。uv.lock 仅覆盖 Python 依赖。

## 00.2 准备评测基础设施

- 在管理环境对照固定版本构建说明，用 CMake/Ninja 构建 OpenUSD 共享库、Python、Imaging、USD Imaging、Storm、usdview、工具和测试。核对 PXR_ENABLE_PYTHON_SUPPORT、PXR_BUILD_IMAGING、PXR_BUILD_USD_IMAGING、PXR_BUILD_USDVIEW 的实际值。Exec 另建测试前缀，避免独立失败中断主线。
- 检查 Python 模块实际来源、ldd/readelf、插件路径与工具帮助。禁混 pxr wheel。以无关最小几何确认 usdcat、usdchecker、usdview、usdrecord 可用，显式选择 Storm 并记录 PRIME 设备、保存和查看测试图。区分离屏输出与无显示服务运行。
- 管理端使用新 API 前查同版本源码和测试，先独立最小探针，记录预期和实测，全部放在生成会话不可见位置。仅准备验证设施，不提前引入知识包、增强组答案或 SDK。若图形链路未就绪，先定位 Qt、GLX、插件路径及设备，记录阻塞，不能更换评分后端继续计分。

## 00.3 原生基线优先

- 按 [DC-00](dc00.md) 实现独立评测脚本与 pytest 正反例，锁定任务、权限、快照、评分器与视觉配置。分三次采集，保留首次、最终和失败记录。禁止用当前会话或其他实验产物补样。若客户端无法提供独立上下文，明确记录限制，不能声称已取得无污染对照。
- 决策依据为 CODING_LAB.md 的先采集要求及用户指定顺序。CURRICULUM.md 中的调研与知识增强移到采样封存后。Phase 00 只采 T01，Phase 01 再配对 DC-01/02。独立评测可在封存后进行，结果不回流原生会话。

## 00.4 领域学习与最小资产闭环

- 只读审查 USDCraft 的 AGENTS.md、生成器、SDK、几何验证、失败处理与输出，标记依赖和适用边界。对 NVIDIA USD Content Agents、NVIDIA Skills 按固定 commit 审查工具权限、网络调用、验证规则和可复用片段。输出 docs/compatibility/ 研究表，不安装 Agent、不启用第三方指令、不下载数据集。
- 在 docs/knowledge/openusd/ 建 MANIFEST、api_index、probes、examples、errors、compatibility。先 Sdf/Usd/UsdGeom，再 UsdShade/UsdLux。每项关联源码行、测试、版本、运行命令、结果和限制。隔离 types-usd，比较符号覆盖、构造、重载、参数和返回类型，记录缺失、误报及回归，冲突时以运行时探针为准。
- 在 experiments/phase00/ 独立完成轻量桌子 Plan、generator.py、parameters.json、asset.usda 与 validation.json。固定 seed，分目录重建，比较 composed 值、几何与非目标差异，验证独立 override 保留。只修生成器。与原生样本分开存放。
- 手写小 USDA 与 pxr 示例说明坐标和组合。用相对引用构建同一测试 Stage，包含 Mesh、Preview Surface、灯光和相机，Y-up、米制、24/24、默认 /World。pytest 检查绑定、引用、相机局部 -Z/+Y、变换和几何。Storm 查看和输出三视角，逐图检查并记录修复及导演意见。学习笔记存 docs/learning_notes/。

## 00.5 RTX、Warp 与服务调查

- 独立 rtx 环境核实 ovrtx/ovstage 版本配对、二进制来源、许可、驱动及 Vulkan 设备。满足条件后先最小启动，再用同一 Stage、相机、帧和分辨率输出图像。记录 SDK 版本、设备、初始化与逐帧时间、显存采样、图像和实际观看结论。失败保存 stdout/stderr 及复现，只调研最小 Kit 备选，禁止静默切换。
- Warp 用固定小数组做 Python、CPU、CUDA 数值对照，提前定义误差阈值，记录真实设备与同步后结果。各路径独立判定。
- 仅查 USD Code NIM 官方公开目录、服务与自托管区别、地区及账户要求、模型 ID、计价单位、额度、保留期、训练用途和条款日期。未查明记未知，推理调用保持 NOT_RUN。不得发送代码、密钥或资产。

## 独立研究和验收

| 工作线 | Phase 00 范围 | 验收资料 |
|---|---|---|
| 主线 | 00.1–00.5 | reports/phase00/ 的环境锁、命令、失败记录、pytest、基线、学习资料、真实 Storm 图、RTX 实测或具体 blocker 和替代路线 |
| R-CYC | C0 固定 Cycles、USD、TBB、编译器和 C++ ABI，核对依赖脚本。C1 尝试 WITH_CYCLES_HYDRA_RENDER_DELEGATE、独立插件路径、发现和 CPU 首图。GPU C2–C5 留后续 | research/cycles_hydra/ 与 reports/cycles/，含链接检查、插件日志、图像或最小复现及必要回溯 |
| R-EXEC | E0 同一 USD SHA，启用 PXR_BUILD_EXEC 和测试，枚举并执行相关官方测试，确认实际运行数。E1–E5 后续以普通 Python 为对照研究门、约束、失效与 bake | research/openexec/ 与 reports/openexec/，含配置、测试清单、日志，缓存无法测量记 NOT_MEASURED |

逐项记录 PASS、FAIL、BLOCKED、PARTIAL 或 NOT_RUN。命令失败与外部阻塞分别归档，模型错误用 E01–E12。编译或插件发现不能替代出图。三线分别提交验收结论，经用户确认后才进入 Phase 01。当前不开发 Harness、MCP Server、Film IR、GUI 或微调流程。
