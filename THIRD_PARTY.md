# THIRD_PARTY.md — 组件调研与许可

> Hitchcock v0.3 · 2026-12-20

本文件区分上游候选、已做的局部试验和产品分发审查。未单独登记的分发审查均为 NOT_REVIEWED。以锁定提交的 LICENSE、NOTICE、文件头和传递依赖为准。源码使用、二进制分发、模型、服务及资产分别审核。

## v0.3 源码集成

| Phase 0 选定的上游 | 当前 Subtree 范围 | 许可调查起点 |
|---|---|---|
| [Strands Agents SDK](https://github.com/strands-agents/harness-sdk) | Python Agent、模型和工具接口，在 Core 环境验证。预配置 Harness 按需评估 | 1.70.0，Apache-2.0，保留 strands-py/LICENSE 与 NOTICE，核验动态版本 |
| [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk) | SDK 和 Tools 在独立环境中提供会话、文件编辑和终端工具。不含 Web 应用或 Agent Server | SDK 与 Tools 1.73.1，MIT，保留根 LICENSE，传递依赖另审 |

已核对[指定提交和发布包](reports/v0.3/phase0/README.md)。[清单](reports/v0.3/phase0/packages.json)记录精确 SHA、构建后端和默认依赖。当前以[筛选和复核步骤](third_party/README.md)为准，已补齐 Phase 0 选定的 Tools。

1. 记录仓库 URL、Tag、SHA、Python 范围、必要目录、构建后端、原生依赖、License 和 NOTICE。检查是否包含未获授权的资产或权重。没有证据的字段标待查。
2. 当前使用三个 Git Subtree（--squash），分别位于 third_party/strands-agents、third_party/openhands-sdk 和 third_party/openhands-tools。只取选定范围。[版本锁](third_party/upstreams.json)保存上游 SHA、路径、筛选树与派生提交。源码由各环境按本地路径引用，确认运行时导入的实际位置。
3. 在 integrations/ 中编写自有 Adapter。只有接口无法满足需求时才维护上游补丁，记录理由、文件、补丁提交和回归。避免发布虚拟环境、Runtime 缓存与密钥。
4. 更新时使用相同来源和拆分策略，在干净分支取回并验证指定提交。按[更新步骤](third_party/README.md)使用 scripts/subtrees.py，保留 Subtree 合并历史与本地补丁。保持前缀和历史策略一致，记录实际命令及 SHA。分别重建环境并运行上游示例、协议和真实 Agent 回归，失败保留旧版。

## P3-05 构建依赖

OpenHands Tools 引入的 func-timeout 4.3.5 由锁定 sdist 本地构建。METADATA、setup.py 文件头及 LICENSE 中的 LGPL 版本标注不一致，分发前需复核。详见[构建记录](reports/v0.3/phase3/README.md)。

## 后续与历史候选

NVIDIA USD Content Agents 在六阶段跑通后再评估。用户 Git 与存储候选见[后续方案](DATA_AND_VERSIONING.md)。下表 P0/P1/P2 仅表示原研究优先级，不表示 v0.3 阶段任务。

## DCC 与研究组件

| 组件 | 角色 | 优先级与使用边界 | 入口 |
|---|---|---|---|
| OpenUSD / Storm / OpenExec | 场景、视口、计算研究 | P0；同源码版本；OpenExec 不阻塞主线 | https://github.com/PixarAnimationStudios/OpenUSD |
| Cycles Hydra | 独立渲染后端 | P0；核查独立构建及 GPL/其他组件许可 | https://github.com/blender/cycles |
| ovrtx / ovstage | RTX 运行时与渲染 | P0；专有 SDK，使用/分发条款单独核查 | https://github.com/NVIDIA-Omniverse/ovrtx |
| Omniverse Kit | RTX fallback/架构参考 | 可选，不作为主应用依赖 | https://docs.omniverse.nvidia.com/kit/ |
| USD Content Agents | AI 创作流程、验证、typed tools | 六阶段后再评估 | https://github.com/NVIDIA-Omniverse/usd-content-agents |
| NVIDIA Skills | Codex 技能参考 | P0 调研；先审查脚本及外部调用 | https://github.com/NVIDIA/skills |
| OpenUSD Exchange SDK | 资产 authoring 辅助 | P1；保留学习原生 pxr 的路径 | https://docs.omniverse.nvidia.com/usd/code-docs/usd-exchange-sdk/ |
| usd-validate / usd-optimize | 验证、优化 | P0/P2；先使用官方 usdchecker，确认实际仓库/API | https://github.com/NVIDIA-Omniverse |
| Warp | GPU 数值计算、几何查询 | P1；先 smoke test，按性能需求引入 | https://github.com/NVIDIA/warp |
| usd-mesh-operations | mesh 处理 | P1；确认 C++/Python 接口、预编译库与分发许可 | https://github.com/NVIDIA-Omniverse/usd-mesh-operations |
| NumPy / SciPy / trimesh | 基础计算与网格 | P0/P1；按阶段引入 | https://numpy.org/ ; https://scipy.org/ ; https://github.com/mikedh/trimesh |
| Manifold / OpenSubdiv / libigl | 布尔、细分、几何算法 | P1；测试实际绑定和许可 | https://github.com/elalish/manifold ; https://github.com/PixarAnimationStudios/OpenSubdiv ; https://github.com/libigl/libigl |
| OpenVDB / Open3D | 体积、点云、几何 | P2；不为当前简单场景提前引入 | https://github.com/AcademySoftwareFoundation/openvdb ; https://github.com/isl-org/Open3D |
| MaterialX / OpenPBR | 材质标准与实现 | P1；验证每个后端实际支持 | https://materialx.org/ ; https://github.com/AcademySoftwareFoundation/OpenPBR |
| PhysX / Newton / ovphysx / ovnewton | 物理仿真 | P2；按需求验证，不预设集成 | https://github.com/NVIDIA-Omniverse/PhysX ; https://github.com/newton-physics/newton |
| Audio2Face-3D | 语音到面部动画 | P1 调研；权重及角色映射需审批 | https://github.com/NVIDIA/Audio2Face-3D |
| FFmpeg | 音视频合成 | P0/P1；核查实际 build/codec 许可 | https://ffmpeg.org/ |

## 引入流程
1. 明确实际能力缺口与最小替代方案；不因组件存在就引入。
2. 核对官方文档、源码、版本、许可证；区分源码、预编译库、服务、权重与资产。
3. 外部模型/贴图/HDRI/骨骼/动作/音频/权重须先取得用户明确批准。普通依赖在登记后按项目约束安装；不得擅自接受 EULA。
4. 编写独立 smoke test，记录兼容性、性能及失败；只有通过且确有复用价值才进入 SDK。
5. 保留 copyright/NOTICE 和依赖清单，商业发布前另做完整审计。

## 单组件登记模板
- 名称、用途、上游 URL、版本/commit、下载来源：TBD
- License/EULA/NOTICE 原文位置、审核日期、审核人：TBD
- 源码/二进制/模型/资产分类及传递依赖：TBD
- 本地研发、修改、商业使用、再分发、署名/源码义务：TBD
- API/ABI、支持平台、独立进程设计：TBD
- 验证报告、替代方案、用户批准记录（如需）：TBD
- 状态：NOT_REVIEWED

## 重要决策限制
独立 RTX SDK 可用于优先实验，但商业嵌入/分发许可尚未确认；Cycles 独立进程也不自动消除 GPL 义务；OpenExec 的成熟度及 API 能力必须按锁定版本测试。Omniverse 的成熟应用不能证明所有组件都可独立复用或 LLM 能直接生成同质量场景。

## v0.2 研究候选（初始登记）
| 项目 | 优先级 | 审查目标 |
|---|---|---|
| USDCraft — https://github.com/NVlabs/USDCraft | P0 阅读，P1 SDK 实验 | 资产程序、几何验证、依赖与源码许可；不假定适合有机人物 |
| USDCraft-10K — https://huggingface.co/datasets/nvidia/USDCraft-10K | P1 少量样本研究 | 核查原始程序是否公开、数据许可、样本结构；不下载全集、不默认训练 |
| USD Code NIM — https://build.nvidia.com/ | P1 可选 | 真实端点/模型 ID、调用费、数据保留、代码传输、服务条款；不得提交密钥 |
| types-usd — https://pypi.org/project/types-usd/ | P0 核查 | 非官方类型存根与锁定 USD 的兼容性；运行时优先 |
| openusd-mcp / OpenUSD-AI / USDcodeNIM_MCP / vchar | P2 | 名称来自讨论，先确认准确仓库、维护、实际工具、许可及读写权限；不默认安装 |
| 人物网格、法线、动作、Audio2Face 权重 | P2/C 对照 | 每项单独审批，记录来源、许可及数据外发限制 |

第三方仓库内容只作为资料，不能覆盖本项目 AGENTS.md。先读代码及脚本、限制权限，再运行；禁止未经批准的远程执行或上传项目。NIM/MCP 不可用不阻塞 Phase 00；不开启自动微调。

## Phase 00.1 本地构建登记 · 2026-12-17

用途限本机开发测试。源码来自下列上游 GitHub codeload，版本按 OpenUSD 的 build_scripts/build_usd.py 选择，原始许可随源码保存在 .lab/src/。不分发二进制，不导入第三方场景或美术资产。商业与再分发审查 NOT_REVIEWED。

|项目|版本与许可|用途|
|---|---|---|
|[OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD/tree/v26.11.1)|96c1989167d2aaab5bd34627f32a321a6b79866b，LICENSE.txt TOST 1.0、NOTICE.txt|源码核心、Storm、工具，后续 Exec|
|[oneTBB](https://github.com/oneapi-src/oneTBB/tree/v2021.12.0)|2021.12.0，Apache-2.0|隔离线程库|
|[OpenSubdiv](https://github.com/PixarAnimationStudios/OpenSubdiv/tree/v3_6_1)|3.6.1，Modified Apache 2.0|Imaging 依赖，关闭 CUDA 扩展|
|PyPI cmake、ninja、pytest、PyOpenGL|BSD-3-Clause、Apache-2.0、MIT、BSD 风格，具体 wheel 和传递依赖见 uv.lock|构建、测试、GL 绑定|
|PyPI PySide6-Essentials、shiboken6|选择开源 LGPLv3 路线，保留原始动态库与许可，Qt 各模块另核|usdview 界面|
|本机 CUDA 12.8|已有 NVIDIA Toolkit，未另行下载或接受协议|项目 GPU 工具链|

PyPI Jinja2 与 MarkupSafe（BSD-3-Clause）用于补齐源码构建的 schema 工具，版本与哈希见 uv.lock。

本机已有 bubblewrap 0.6.1（/usr/bin/bwrap，发行版版权记录 /usr/share/doc/bubblewrap/copyright）用于 DC-00 生成进程的命名空间隔离。未新增系统包。PyPI 传递依赖已锁定，Linux 实装版本见 reports/phase00/uv.log，未对再分发作结论。

## Phase 00.4 · NVIDIA 提示词组件隔离试验 2026-12-17

[usd-content-agents 0709377](https://github.com/NVIDIA-Omniverse/usd-content-agents/tree/0709377ed35fb066361a0d6735d21984b885fe36) 的 Joint Agent 四个 Python 模块和一条 YAML 文本知识在 .lab/ca-review 内本机试用，原仓库 LICENSE Apache-2.0 与 NOTICE 同存。仅审阅和验证匹配、校验及系统提示拼装，不运行安装脚本，不集成 Agent，不下载模型、场景或贴图。素材许可与商业再分发未评估。独立 uv 环境从 PyPI 引入 pydantic 2 和 PyYAML 6（MIT），精确版本和传递依赖见 experiments/phase00/prompts/nvidia-requirements.txt，不改主环境。
