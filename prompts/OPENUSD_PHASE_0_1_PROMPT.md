# Hitchcock OpenUSD AI-Native DCC — Phase 0.1
## Unified OpenUSD SDK, OpenDCC Compatibility & Distribution Foundation

版本：v1.0 | 执行者：Codex | 首验平台：当前 Linux 开发机（Ubuntu）

> 本文件是此前 `OPENUSD_PHASE_0_PROMPT.md` 的增量实施指令，Phase 0.1 在这里指统一 OpenUSD SDK 的专项阶段，并非原 Phase 0 文档中名为 Phase 0.1 的上游审计子任务。用户已经独立完成 OpenDCC 上游及 Commit 确认、`opendccplatform/OpenDCC` 的 `dev` 分支迁移评估。以用户已经确认的仓库实际状态和评估结论为准，不重复选型、重新拉取、重复导入或擅自切换上游。本次仅实施已讨论的第 3–10 项工作。

---

# 1. 背景与本阶段目标

Hitchcock 的目标是构建基于 OpenUSD 的 AI-Native DCC 影视创作平台。OpenUSD 是场景、资产和世界状态的权威数据描述；OpenDCC 是原生 C++/Qt 应用框架、USD 编辑器及 Hydra 视口的基础；Hitchcock DCC SDK 提供可独立、可测试、可被程序及 Coding Agent 调用的操作能力。

当前已知问题：原 OpenDCC 构建配置采用 OpenUSD 24.05，Python 端需要 OpenUSD 26.11；这会造成不同的 C++ ABI、Python Binding、Hydra、插件及 Schema 版本，以及最终安装包维护成本。若当前迁移评估已经改变这一状态，先以实际构建记录确认，不机械假定仍有两套版本。

本阶段目标是建立 **唯一权威的 OpenUSD SDK 构建与发布基线**：从同一固定的 OpenUSD 源码版本生成 C++ headers/libraries、Python `pxr` bindings、Hydra/Storm、插件及 Schema；OpenDCC、Hitchcock headless USD Worker 以及所有直接使用 USD 的 Hitchcock 代码使用经验证的统一 SDK，不再各自维护独立的 OpenUSD 安装。

预期实现以下目标：

1. 统一版本、ABI、依赖管理与构建入口。
2. 以 OpenUSD 26.11.x 为目标，优先验证正式发布的 **v26.11.1**，在当前代码和依赖约束下锁定实际使用的精确 tag/commit。不要把较早版本的 OpenUSD 当作最终通过方案。
3. 构建可复现的统一 SDK，包含 C++、Python、Hydra 及必要插件。
4. 使用该 SDK 编译已选定的 OpenDCC，针对 API/ABI/构建变化实施最小必要兼容修改。
5. 让 Hitchcock Python 端实际加载上述 SDK 生成的 `pxr`，消除产品 runtime 对独立 PyPI `usd-core` 的依赖。
6. 实现 C++/Python 双向 USD 文件/工作层互操作和 OpenDCC 编辑闭环的真实验证。
7. 验证 Hydra Viewport、选择、变换、材质、插件加载和 Hydra 2/Scene Index 路径。
8. 将统一 SDK 纳入 CMake + uv + CPack 发布体系，形成可运行的 staging 目录及 Linux 测试发行包。

**核心架构原则：One OpenUSD SDK, Multiple Runtime Processes.**

统一 SDK 不等于强制所有 Python Agent 运行在一个进程、一个 venv 或一个 Python 版本；对直接加载 USD Python Binding 的进程，必须与该 SDK 对应 Python ABI 兼容。其他 Agent/服务仍可使用独立 Python runtime，通过受控 SDK Gateway/IPC 调用 USD 能力。

## 1.1 本阶段不做

- 不重复已完成的 OpenDCC 上游确认或迁移选型，不重新导入 subtree；只读取和尊重已有迁移结果，保证其记录可追溯。
- 不重做 Phase 0 的全部 Capability Registry、Agent contract、Film IR 等既有工作；只做与统一 SDK 直接相关的适配和回归。
- 不开发新的大型 GUI 功能或重构 OpenDCC 所有工具，不为了顺便升级而改变不相关的业务功能。
- 不完成 Old Sofa、赛车、人物等 Benchmark，不开发完整 HGR，不集成新的生产级渲染器或训练生成模型。
- 不为解决一个编译报错而盲目降级 OpenUSD、禁用关键功能、删除测试、引入未经批准的第三方二进制或修改整个系统环境。
- 不调用真实 LLM，不要求 OpenHands 执行建模。正式 Coding Agent 仍为 OpenHands Software Agent SDK，Harness 为 Strands Agents SDK；本阶段 Codex 是工程实施者。
- 不复制/引入外部艺术资产；所有测试场景使用程序生成的原创最小 fixture。
- 不破坏或覆盖用户原场景、已批准 Blender Gold Standard、已有 working tree 或上游历史，不推送远端，不执行下一 Phase。

---

# 2. 开始前：复用已有结果与保护基线

在实际项目根目录读取 AGENTS.md、README、ROADMAP/VERSIONS、Phase 0 已有代码与报告（如存在）、用户已经完成的 OpenDCC 迁移评估记录、现有 CMake/uv/runtime/upstream lock 及 Git 状态。

本阶段不要求重新执行原前两项工作，但需要读取其产物作为可信前置输入：

- 当前选定的 OpenDCC 上游、分支、精确 commit/SHA、vendor 目录和导入方式；
- 当前是否已经切换源码至 `opendccplatform/OpenDCC`，已有的本地 patch 和未提交改动；
- 已有构建/安装路径、最新 build report、可运行基线和回归测试；
- 已有 runtime 管理、SDK/Gateway、OpenDCC plugin、Strands/OpenHands 环境以及使用 `pxr` 的入口。

如果迁移评估已经确认使用独立分支，但代码尚未切换，不擅自改写上游历史；按已经批准的迁移方案或先询问用户缺失的决策，再进入兼容构建。若现有状态与评估不一致，记录事实及影响，不重复进行未经授权的选型。

创建简洁的 Phase 0.1 baseline 记录（优先更新现有文档，避免重复权威源）：列出 OpenDCC pin、当前 OpenUSD C++/Python 实际版本与加载路径、Python/Qt/编译器等关键依赖、平台、当前功能基线、可用测试及缺失项。尽可能复用已成功的 24.05 构建和日志，作为行为回归/故障归因基线；保留旧 build/install，不覆盖、不删除、不将旧 SDK 加入新产品 runtime。

记录真实 Git 状态，不 stash/reset/clean 用户工作。可在安全的独立构建目录或经确认的新分支实施；禁止破坏性版本控制操作。

---

# 3. Task 03 — 统一 Native Dependency & Runtime 版本管理

## 3.1 两类依赖、一个版本权威源

建立或完善 `native-deps.lock.yaml`（或现有等价原生依赖锁）、`upstream.lock.yaml`、`runtime_manifest.yaml` 与 `uv.lock` 之间的清晰职责；不要创建第二份互相矛盾的版本文件。

至少记录下列实际依赖和构建信息，按必需/可选、直接/传递、构建期/运行期分类：

| 组件 | 锁定/验证信息 |
|---|---|
| OpenUSD | release tag、精确 commit SHA、源码来源、patch/配置、C++/Python/Hydra/插件构建选项 |
| OpenDCC | 用户选定的 upstream pin、subtree/vendor 路径、Hitchcock patch 版本 |
| CPython | 精确版本、架构、SOABI/ABI、解释器/头文件/libpython 来源 |
| Qt | 当前实际采用的 Qt major/minor/patch、安装前缀、动态库与插件 |
| PySide / Shiboken | 与 Qt、CPython 匹配的版本、构建工具和运行库 |
| C/C++ toolchain | 编译器及版本、标准/stdlib ABI、目标架构、CMake、Ninja 或实际 generator |
| TBB / Boost / pxr Boost.Python | 实际选型与版本；区分普通 Boost 和 OpenUSD 内置 Boost.Python |
| 图像/几何/渲染依赖 | OpenSubdiv、MaterialX、OCIO、OIIO、OpenEXR、Imath、OpenGL 等实际必需项及其他真实依赖 |
| Hydra / Plugins | 启用的 delegate、scene index、Schema、asset resolver/file format 插件与发现路径 |
| SDK build provenance | 平台/架构、build type、共享库布局、配置 hash、构建 ID、安装路径、许可证及来源 |

无需所有组件使用同一版本号体系；核心是所有直接使用 USD 的组件引用同一个 **USD SDK build identity**。对同一平台和目标 ABI，发布构建只允许一个被批准的 OpenUSD SDK build。若某个外部兼容性组件确实需要不同版本，保留于明确隔离的非产品兼容/研究 runtime，并说明，不得在主发行包悄悄混用。

优先沿用现有可验证的 Qt/PySide、Python 与本机依赖，不要求 Qt 6 全量迁移作为本阶段的额外目标；如已选定 Qt6 则验证 Qt6 + PySide6 + Shiboken6 的严格匹配。如现有 Qt5 选择影响 SDK 升级，则用最小实验比较可行路径并记录决策；避免把多个大版本升级失败混为一谈。

## 3.2 SDK 目录与运行时边界

以下为逻辑结构示例，实际路径适配当前项目和平台构建布局，不强制重组已有源码：

```text
third_party/
  opendcc/                     # 已有、已选定的上游源码
  openusd/                     # 如项目采用源码 vendor；否则由锁定的 fetch/build 管理
runtimes/
  native-deps.lock.yaml
  runtime_manifest.yaml
build/
  openusd/<platform>/<build-id>/
  opendcc/<platform>/<build-id>/
install/
  openusd/<platform>/<build-id>/ # 唯一权威 USD SDK install prefix
  opendcc/<platform>/<build-id>/
  stage/<platform>/<build-id>/  # 产品 staging，不是开发 venv
scripts/
  build/                       # 可复现 configure/build/install 入口
  runtime/                     # per-process launch/check
  packaging/                   # assemble/validate/package
```

统一 SDK 应至少有（具体 layout 以实际 `cmake --install` 结果为准）：

- `include/pxr`、CMake package config/targets；
- OpenUSD C++ 动态库、对应 Python `pxr` 包及其 extension；
- Hydra/Storm、必需 Schema 等运行时插件及 `plugInfo.json` 与资源；
- 必需 CLI（例如实际构建出的 usdcat、usdchecker/usdGenSchema 等，区分开发工具与用户发布组件）；
- 许可证/NOTICE、依赖与构建清单。

## 3.3 Runtime Manager 规则

保留 Runtime Manager 的多 runtime 扩展能力，增加或复用 `sdk_id`/`build_id`、`requires_usd`、解释器与路径探针等字段。必须区分：

- `studio-native`：OpenDCC + Qt + 嵌入式 Python + 统一 SDK；会话中的 GUI/Stage 所有权与线程规则保持不变。
- `dcc-worker`：ABI 兼容的 Python 解释器 + 同一 SDK 的 `pxr` + Hitchcock headless SDK；不用 Qt GUI。
- `harness`：Strands 后台 runtime，若它的依赖/ABI 允许，可直接使用同一 `pxr`；若不允许，使用版本化 JSON/RPC Gateway 调用 dcc-worker，而不是安装另一套 `usd-core`。
- `openhands`：独立或共享 harness Python runtime，以锁文件和兼容性为准；可通过工具/受控代码执行访问统一的 USD 能力。
- `renderer-worker`：预留边界，未来使用同一 SDK 或经过明确验证的 renderer bridge；不强制在本阶段部署。

每个 runtime 的动态库、Python、Qt 和 USD 插件搜索路径只在对应子进程/进程内配置；不修改用户系统全局 PATH、PYTHONPATH、LD_LIBRARY_PATH，不依赖交互 shell 私有配置。

---

# 4. Task 04 — 选择并锁定 OpenUSD 26.11.x

目标版本优先：`https://github.com/PixarAnimationStudios/OpenUSD` 的 `v26.11.1` 正式 release/tag。

在配置前确认实际 tag SHA、源码获取方式、release notes、对应官方构建文档以及源代码中的构建选项。将精确版本和下载来源/hash（如适用）写入已有锁定体系。若已具备合法可信的本地源码缓存，尽量复用。获取或更新只在当前任务授权范围内进行；若涉及额外超大下载、系统级安装、商业依赖或影响现存环境，请先说明并等待所需确认。

检查 24.05 到 26.11.x 的关键变化，建立与 Hitchcock 实际代码相关的短迁移清单：

1. C++ API/头文件、链接符号、版本化 namespace/ABI、CMake package targets 的变更；
2. Python 版本及绑定，包括 OpenUSD 内置 Boost.Python 的适配；
3. Hydra 1 legacy 路径与 Hydra 2 Scene Index 的 API/行为变化、delegate/selection/picking、渲染任务与 viewport 默认路径；
4. Schema/plugin 生成及注册、USD 文件格式/asset resolver、MaterialX 和实际依赖版本；
5. 26.11.x release notes 中影响当前测试 fixture、旧资产或文件格式的变更（例如过旧 USDC crate 的支持变化，不擅自转换用户资产）。

不要凭旧版教程、猜测类名或未验证文档修改代码；针对实际 checkout 的头文件、release notes、源码和编译日志作判断。

若 v26.11.1 确实无法满足已有约束，可以用小范围兼容 build 诊断原因，但必须提交具体验证证据以及可选路线（如修复 OpenDCC、换用经确认的 26.11.x patch release、延后某个非核心可选插件）。不得自动把 24.05/25.x 选作最终统一目标；任何目标版本变更须由用户批准。

---

# 5. Task 05 — Build Unified OpenUSD SDK

## 5.1 统一构建与安装

从锁定的 OpenUSD 源码构建，优先复用已有原生构建脚本，以 OpenUSD 对应 release 的 `build_usd.py` 或经确认的 CMake 构建方案为基础。实际参数必须从该版本帮助/源码取得，不直接照抄其他版本的 options。

要求：

- C++ 头文件、共享库与 CMake export/config 可用于编译 OpenDCC 和未来 C++ 插件；优先选择符合 OpenDCC 查找/链接要求的库布局，不能默认 monolithic 与 split library 等价。
- 编译启用 Python Binding，使用锁定 CPython 的一致解释器、开发头文件及库，产生真实 `pxr` 包和 native extension。
- 启用需要的 USD Imaging、Hydra/Storm 和对应 plugin/Schema；渲染 backend 与 GPU/headless 能力以实际系统支持为准。
- 保留 OpenDCC 所依赖的必要材料/图像/几何组件；可选依赖采用显式开关和说明。不要为了通过编译把核心 Hydra、USD Python、必要插件关闭。
- 不重写 OpenUSD API；尽量使用原版源码。如果确需 OpenUSD 源码补丁，先分析是否能够在 OpenDCC/bridge/build 层解决；必要改动独立 patch、记录原因、上游基线、作用域和回退策略，且必须验证。
- 构建到独立 build tree，安装到受控 SDK prefix，不使用系统全局安装来掩盖缺失依赖。
- 按实际 CPU/内存/磁盘限制设置并发，保留源、配置、命令、退出码、完整日志与产物清单。避免无限重试或不相关大型下载。

提供项目统一的无 GUI 构建入口，例如现有 build script 的 `usd` 子目标；支持复现 pin、读 lock、配置、编译、安装、验证（命令名称沿用项目现有规范，不必照抄示例）。记录如何执行全新构建与增量构建，缓存不作为版本身份的唯一依据。

## 5.2 Build Identity 与双语言探针

生成可机器读取的 `usd-sdk-manifest.json`（或现有等价 manifest），包含 SDK build ID、源码 hash、版本、ABI、构建配置、文件清单、依赖/插件、相对安装路径和构建证据。

必须真实运行两种 probe：

- **C++ probe**：使用 SDK 提供的真实 CMake config/targets 编译一个小型独立程序，输出编译版本宏、SDK build ID（由 manifest 或项目机制确定）、实际加载库路径，并创建/导出/重新打开最小 USD Stage。
- **Python probe**：使用受控的同一 ABI Python 解释器 `from pxr import Usd, Sdf, UsdGeom, Tf, Plug` 等实际需要模块，输出 `Usd.GetVersion()`（按真实 API 读取）、`pxr` 与原生绑定路径、Python `sys.executable`/SOABI、插件注册信息，并实际创建、保存、重开 Stage。

比较两者解析到的版本（不能仅比较字符串），并利用 Linux `ldd`、`readelf`、进程实际映射或等价机制验证代表性 USD、Python、TBB、Qt 相关动态库实际来自批准的安装/运行目录，而不是另一个系统 SDK/wheel/旧版 24.05 目录。必要时确认动态加载的插件路径，静态 `ldd` 只是初步证据。

失败时不得手工打印伪造版本或将 `pxr` import 成功等价为 native ABI 验证通过。

---

# 6. Task 06 — OpenDCC Compatibility Migration

## 6.1 使用统一 SDK 编译 OpenDCC

以用户已批准的 OpenDCC 上游/commit 为输入，读取当前版本的 `CMakeLists.txt`、USD 查找模块、packages/options/install、Qt/Python 绑定及相关源码。

确保 OpenDCC 的 USD 查找显式指向本阶段统一 SDK 的实际安装 prefix（例如经源码确认的 `USD_ROOT`、`USD_CONFIG_FILE` 或等价 CMake 配置入口）。禁止 CMake silent fallback 到系统 OpenUSD、旧 build 缓存、venv wheel、Houdini/Katana 私有 SDK 或其他未批准 SDK。对 include、package targets、library、Schema generator 等使用的 SDK 路径进行一致性检查；不匹配时 fail fast。

优先使用独立 OpenDCC CMake build source root、独立 build/install 目录及外层统一构建脚本；不要因上游使用 `CMAKE_SOURCE_DIR` 等假设而强行把其全量源码直接嵌入根 `add_subdirectory()`。保留现有插件/bridge 边界。

## 6.2 兼容性修复顺序

按实际报错/运行故障分组跟踪，优先最小改动：

1. CMake 配置、路径、依赖发现、库 target 名称及 link interface；
2. CPython ABI、Qt/PySide/Shiboken、pybind11 / Boost.Python 的绑定编译及导入；
3. OpenUSD C++ API、编译 namespace、Schema 生成和插件元数据；
4. Hydra API 与 Scene Index 相关代码；
5. 运行时启动、Stage/Layer 操作、viewport、选择与工具行为回归。

注意：当前独立 OpenDCC 分支在公开源码中已存在对 Qt5/Qt6 和较新 OpenUSD 内置 Boost.Python 的兼容逻辑，但不能据此假设所 pin 的源码一定已完整支持 26.11.x。优先使用已存在的上游适配，按实际代码和运行证据判断缺口。

兼容修改要求：

- 先定位原始失败与根因，再修改；不要大面积替换不相关 API 或覆盖用户已有 patch。
- 可用局部 adapter、明确条件编译或构建规则解决的，不修改无关功能；必要的 vendor patch 独立记录，尽量与 Hitchcock 业务代码分开。
- 每组修复记录涉及源文件、旧/新 API、触发版本、测试证据、适用范围、可回退性；建议在 `docs/architecture/OPENDCC_USD_26_11_MIGRATION.md` 维护表格。
- 继续支持旧版本不是本阶段硬目标；但若上游已有跨版本兼容逻辑，不无故破坏或删除。针对未来 SDK 升级保留明确的受控入口。
- 如果某个可选组件不构建，必须证明不影响本阶段核心 viewport/selection/transform/材质/插件/SDK 验收，并记录 defer。禁止将核心功能禁用后仍声称已完整兼容。

实际构建为必须项：至少成功 configure → compile/link → install → 真实启动。失败应保留最小复现、分类、日志、修改及阻塞原因，不以 mock、README 或单独 headless 测试替代 OpenDCC GUI 验收。

## 6.3 Hydra 2 专项

OpenUSD 25.11 起，UsdImagingGL 默认启用 Scene Index 路径；未来应以 Hydra 2 为迁移方向。本阶段必须调查当前 OpenDCC viewport 与选择、操纵器、HydraOps 等实际涉及 legacy delegate 还是 Scene Index，以及 26.11.x 的默认路径是否改变行为。

以选定 SDK 的 **默认 Scene Index 路径** 作为验收优先项，真实验证 Stage 可见性、交互、选择、变换及渲染扩展；允许旧版兼容层/adapter 在新版 pipeline 中工作，不必为此重写整个 Hydra 系统。

若为了诊断使用 legacy scene delegate fallback 或环境变量，明确标记 `diagnostic only`，记录触发原因和效果；不得将 fallback 成功冒充目标 Hydra 2 路径已通过。若默认路径确实存在阻塞，分别报告新版路径和 fallback 的证据，以及下一步最小修复建议，正式 gate 保持 FAIL/BLOCKED。

本阶段不要求创建 HGR、自定义 renderer delegate 或接入 Cycles/MoonRay/RTX；保留现有接口和 renderer 扩展点，避免做新的绑定假设。

---

# 7. Task 07 — Python Runtime 迁移到统一 SDK

检查项目所有直接或间接使用 USD 的执行入口和锁文件：headless SDK、CLI、tests、worker、OpenDCC embedded Python、harness/tool adapter 和其他实际存在的组件。找到 `usd-core`、其他 USD wheel、硬编码 `PYTHONPATH`、系统路径、不兼容 native library 或旧 SDK 残留。

迁移目标：

- 从本阶段构建的统一 SDK 加载 `pxr` Python package 和 native extension；不再从 PyPI 安装独立 `usd-core` 作为产品运行依赖。
- 使用 uv 管理业务 Python 依赖与解释器环境；SDK 原生构建产物由 Runtime Manager/安装脚本管理。必要时采用明确的 per-runtime import path 或项目自己的真实可安装 SDK wheel/adapter（必须能够追踪至同一 build identity，不伪造 PyPI `usd-core` 元数据）。
- 明确 uv sync/install 如何与 SDK 外部安装布局配合，避免每次同步环境重新装入 `usd-core`、删除 SDK 绑定、覆盖新版本、使用开发机绝对路径或依赖未锁定系统 Python。
- 若某外部 Python 包硬性依赖 `usd-core` 发行包名或 Python ABI 不兼容，先定位依赖链；选择经过验证的真实包装/隔离协议方案，不把该环境强行混用。非 USD Agent 可通过 dcc-worker RPC 获得能力。
- 不强制把所有 Agent 合并至同一 venv，也不要求重构 Strands/OpenHands；保护已有 runtime 行为。

更新实际 `pyproject.toml`、锁文件、运行入口、测试启动命令和 Runtime Manager，务必确认使用的新 ABI/runtime 不依赖用户预先激活终端环境。

为各需要 USD 的 runtime 增加统一探针：

- 解释器实际路径、Python 版本/SOABI；
- `pxr.__path__` 和代表性 `_usd`/其他真实 native extension 路径（具体模块名以代码为准）；
- `Usd.GetVersion()`；
- 已加载 USD 原生库、plugin/资源路径和 SDK build ID；
- 若解析到未批准 build ID、旧 USD 版本、外部 `usd-core` wheel 或冲突库，清晰报错、停止运行。

在受控测试环境执行真实 `uv sync` 或项目现有环境重建流程，重新启动后再次通过验证。不直接删除用户系统 Python 包；只在项目专用受控环境中变更依赖。

---

# 8. Task 08 — C++ / Python / OpenDCC Vertical Slice

目的：证明统一 SDK 不只是能够分别 import/compile，而是用同一数据语义实现真正的交互闭环。

## 8.1 Test Fixture

优先复用 Phase 0 的真实最小 USD fixture；无已有有效 fixture 时，使用当前 SDK 通过代码生成原创测试场景（禁止外部艺术资产）：

- 明确 units（metersPerUnit）、up axis、timecode；
- 至少两个有稳定 SdfPath 的可选择实体；
- 一个网格（顶点、面、indices 可验证）和一个简单几何对象；
- 明确 transform、primvar/metadata；
- 一个基础 USD Preview Surface 或项目已验证的最小材质及绑定；
- 如果具备相机/灯光能力，增加简单相机与灯光用于 viewport smoke；
- 单独 root/sub/工作 layer，保护只读基线；有需要时再增加简单 reference 验证。

以实际已约定的坐标系/单位为准（原 Phase 0 建议 Z-up、metersPerUnit=1）；不改已有项目约定。版本化保存 fixture 和期望 manifest/断言，不仅比较文件字节，以真实 USD 语义比较为主。

## 8.2 真实双向验证流程

1. Python dcc-worker 使用统一 `pxr` 创建 Stage → 保存 → 关闭 → 重开 → 断言。
2. 使用同一 SDK 的 C++ probe 独立打开该 Stage，验证 Prim、type、transform、units、layer、mesh/primvar、material binding 等约定属性。
3. C++ probe 在独立测试工作层完成一个确定性修改（如指定 Prim 的平移或 attribute），保存并退出；Python 独立重开并验证修改。
4. OpenDCC 实际启动，打开 fixture，由 Hydra 视口显示并选择指定 Prim。
5. 使用 OpenDCC **真实的编辑命令/GUI 操作**（优先已有受支持命令，可以结合实际 UI 人工/自动化操作）更改对象 transform，验证 Undo/Redo（若该行为已是项目基线），保存到明确工作层。不能仅用 Python 直接改文件后声称 OpenDCC 编辑已通过。
6. Python dcc-worker 独立重新打开保存结果，验证变换、层级、其他属性及未改动对象；确认基线资产未被覆盖。
7. Python 经现有 SDK/Gateway 修改另一个工作层属性，OpenDCC 显式 reload/重开，验证读取和可见结果。
8. 对失败请求（不存在 Prim、预期版本/工作层冲突、非法参数/越界路径）验证清晰失败和不可破坏性。

**统一 SDK 不等于跨进程共享同一个内存 `Usd.Stage`。** 本阶段允许通过 USD Layer 文件、显式 reload、已有 IPC/Gateway 实现闭环。尊重 OpenDCC GUI thread/Stage 生命周期；同一可写 layer 必须采用单 writer 或已有协调机制，不引入未经验证的并发写、强制实时同步或跨进程共享指针。

输出实际 fixture、工作层、操作前后结构化 inspect 结果、C++/Python/Studio 运行探针、命令与日志、(如 GUI 可用) viewport 截图/操作记录。为未来 Coding Agent 保留可重复 headless 命令入口；不要求使用真实 LLM 执行。

---

# 9. Task 09 — Hydra Viewport / Selection / Transform / Material / Plugin Validation

以下均为真实运行时验收，而非源码阅读或编译通过即视为完成。应优先运行现有测试，再补充小规模可复现案例。

| 验收内容 | 最低可验证证据 |
|---|---|
| OpenDCC 启动 | 真实 GUI 进程成功启动、当前 SDK ID、无阻塞性 loader/import 异常，正常退出 |
| USD Stage/Layer | 打开、读取、保存与重新加载测试工作层，符合 Task 08 结构化断言 |
| Hydra/Storm | 实际 delegate 可用并绘制 fixture；记录 delegate 名称、使用的路径、GPU/backend、诊断日志 |
| Hydra 2 | 默认 Scene Index 路径与选择/变换的实际执行证据；legacy fallback 不算完成 |
| Viewport camera | 至少证明基本视角/相机控制或已有等价操作正常，避免只有静态画面无交互 |
| Selection/Picking | 选择已知 Prim，确认选择结果真实正确；区分 viewport picking 与 UI 列表选择，至少验证 viewport picking |
| Manipulator/Transform | 操纵指定 Prim 发生实际 transform 变化并可保存，验证非目标对象不变 |
| Material | 基本材质网络/绑定真实存在，viewport 中有可验证的材质效果；不以完整生产级 shading/AOV 为目标 |
| Plugins/Schemas | 代表性原生 USD 插件与实际需要的 OpenDCC package/plugin 正常发现/加载；记录来源，检查缺失/错版本插件的报错 |
| Python UI integration | OpenDCC embedded Python 能 import 本阶段 `pxr`，必要 Qt/PySide binding/已有 Hitchcock package smoke 通过 |
| Shutdown/reload | 多次开启/关闭测试 Stage 与程序，检查崩溃、动态库冲突和基础稳定性 |

针对已有 HydraOps、复杂拓扑、soft selection、其他 OpenDCC 插件，按现有基线进行影响评估和可执行回归；不要求实现全部上游工具。没有实际运行证据的功能一律标记 UNVERIFIED/SKIPPED/BLOCKED，不假称全量兼容。

如果当前任务执行环境无法提供显示/GPU access，尽可能执行真实 headless probe、OpenDCC startup diagnostics 和现有自动测试，提供用户可在本机运行的精确 GUI 验收步骤及预期输出；必须保持相关 GUI/Hydra gate 待验收，禁止用模拟图片证明通过或把 offscreen 的有限结果等同完整交互验收。

---

# 10. Task 10 — Build & Distribution Foundation (CMake + uv + CPack)

## 10.1 建立统一发布流程

目标是使一个 Hitchcock 安装文件能够包含必要的 C++、Qt、统一 OpenUSD SDK、Python Runtime、业务 Python 环境、plugins/resources 和启动/管理组件，而用户无需事先安装开发环境。一个发行包可以包含多个可执行文件与独立 runtime 进程。

保留此前确定的技术边界：

- CMake/Ninja：原生构建、安装规则及共享库依赖；
- uv：Python Runtime 与依赖的锁定/构建阶段管理；
- CPack（或现有等价发行入口）：从明确安装规则/发行内容生成平台安装包；
- Runtime Manager：统一运行入口、各 runtime 的 ABI/依赖隔离、探针、生命周期及 IPC；
- 统一外层构建/assemble 脚本：协调 OpenUSD、OpenDCC、Python、Hitchcock 原生/业务代码构建与 install/staging。

先建立可复现 Linux 发行目录，再生成可安装包；不要求本阶段构建真实 Windows/macOS 成品，也不声称跨平台已通过。为未来不同平台/架构、Qt deployment、动态库查找、签名和更新预留接口，按平台分别有 build lock/manifests。

## 10.2 Release Staging Directory

以下为建议逻辑布局，Linux 使用实际可运行的目录规范，不强制将所有 SDK 开发文件放进消费者安装包：

```text
stage/Hitchcock/
  bin/                        # 主启动器、Studio、worker/工具入口
  lib/                        # 唯一 USD 原生 runtime、Qt/实际依赖
  runtimes/python/            # 内置兼容 CPython，按需支持多个 ABI
  environments/              # 发布用依赖环境（非直接复制开发 .venv）
  packages/                   # Hitchcock Python packages/插件的实际可导入布局
  plugins/                    # USD/Hydra/Qt 插件及 plugInfo/resources
  resources/
  config/
  licenses/
  manifest.json
```

若开发 SDK 需要 C++ headers、CMake configs、usdGenSchema 等工具，可独立形成 SDK/开发组件或开发版发行目录，不要求普通用户安装包携带未用的构建工具。

必须实现真实 staging assembly：

1. 受控 install 规则收集批准的 C++ libs、Python bindings、Qt libs/plugins、USD plugins/resources、Hitchcock packages/configs/许可证等；自动动态库收集需有过滤/归因，不能假定能发现所有运行时动态插件。
2. 根据锁定依赖重建发布用 Python runtime 与可运行依赖；不得直接复制带源码绝对路径、符号链接到开发环境的 `.venv`。优先打包预构建兼容 CPython 及离线依赖；uv 是否随最终产品分发以 Runtime Manager 是否确需为准，不作为最终用户全局前置。
3. 使用相对路径/符合平台规则的 RPATH/RUNPATH（例如 Linux `$ORIGIN` 体系，经实际检查）、明确 Qt plugin 与 `pxr`/USD 插件发现路径；禁止依赖构建机专有绝对路径、开发目录中的可执行文件或系统中意外存在的 24.05 SDK。
4. 处理文件权限、运行日志、缓存、用户项目和配置的可写位置；安装目录尽量只读，用户数据单独位于适当位置。禁止将测试场景写入发布目录的只读资源或用户实际项目。
5. manifest 记录 SDK ID、精确版本、各文件/组件来源、依赖/平台、启动入口与许可/NOTICE；未确定再分发条件的组件不可标记为商业可发布。
6. 扫描 staging 及实际进程加载，确认没有第二套未批准的 `pxr`/OpenUSD 24.05、无开发机的隐式依赖、无未解析 native library；允许合理的系统依赖（如操作系统/glibc/GPU driver），明确列出最低条件。

## 10.3 CPack 验证

在现有 CMake/发行脚本中加入或完善 CPack 配置，以及与 staging/安装规则之间的唯一权威数据流。若 OpenDCC 独立 CMake build，不要求把全部子工程强行合并，可由外层 install packaging project 收集已安装产物。

在当前 Linux 环境首验：

- 必须生成一个可解压的完整测试发行包（如 CPack TGZ），用于验证 staging 到 package 的真实链路；
- 优先生成 `.deb` 测试安装包（CPack DEB），验证 package metadata、文件清单、依赖声明与安装路径。如当前发行基线/可用工具确实阻止 DEB 生成，明确记录可复现阻塞及下一步；不能只提交 CPack 配置而不生成任何实际包；
- 不未经批准使用 sudo 或安装到系统全局路径。使用临时解压目录/包解包工具、容器或可控测试环境（如果现有环境允许）验证 contents 和启动；系统级安装、卸载和跨 distro 验证如未实际执行必须另行标记；
- 使用至少两个不同的临时目录或等价 relocation 测试，清理开发期环境变量且不依赖开发 build/install path，运行产品 Launcher、C++/Python SDK probe、Stage smoke；如果可用，在实际显示环境运行 GUI smoke；
- 如能构建不访问系统开发树的干净验证环境，执行完整 staging/package smoke；如果不能完全隔离系统中已安装依赖，要明确检测方式和残余风险，不声称已验证完全离线或干净机零前置安装；
- 记录实际生成文件路径、大小、SHA256、package metadata、验证日志和结果。

预留 Windows（NSIS/WiX 等）、macOS（.app bundle/.dmg 等）发行接口及 CI matrix 配置思路，但不强制为尚未验证平台写大量不可运行配置。Windows DLL/Qt plugins、macOS Framework/RPATH/签名与 GPU 平台适配属于后续平台阶段。

不要引入 PyInstaller 作为整个产品的默认封装方式；若未来独立 Python worker 使用它，需单独验证，但本阶段应保留可控、真正可运行的 Python Runtime，利于 Coding Agent/SDK 使用。

---

# 11. Tests & Acceptance Gates

保持测试可重现、独立且证据化。所有 gates 必须报告 PASS / FAIL / BLOCKED / SKIPPED，任何未执行的测试不能计为 PASS。不要以旧版本的成功结果充当新版结果。优先执行现有测试和 fixture，再补充最小必要用例。

| Gate | 对应 Task | 完成条件 |
|---|---|---|
| U01 Baseline & locks | 03 | 复用已批准 OpenDCC pin，依赖/ABI/runtime 锁唯一、可追溯，旧基线未被破坏 |
| U02 OpenUSD target | 04 | 26.11.x 的精确 release/commit、构建配置和兼容约束已锁定；非授权降级不算 PASS |
| U03 Unified SDK | 05 | 真实编译、安装 C++ + Python + Hydra/必要 plugins；同一个 SDK build ID 与路径证据，C++/Python probes 实际通过 |
| U04 OpenDCC build | 06 | 真实 configure/build/install；使用 U03 的 SDK；兼容 patch 及链接/加载日志；无旧 USD silent fallback |
| U05 Python runtime | 07 | 所有直接使用 USD 的产品 runtime 加载统一 SDK；uv/环境重建后仍通过；独立 usd-core 不再是产品运行依赖；其他 agent 有清晰隔离边界 |
| U06 Cross-language stage | 08 | C++/Python 互读、工作层互改、保存重开，真实断言和错误请求无破坏；不直接传对象指针 |
| U07 Studio editing loop | 08/09 | 真正由 OpenDCC 完成打开/选择/编辑/保存，Python 重开验证；worker 写入后 Studio reload 可见 |
| U08 Hydra viewport & plugins | 09 | 默认 Scene Index 路径、真实 viewport picking、transform、基本材质、实际 plugins 和 Python UI smoke；legacy fallback 不计目标路径通过 |
| U09 Distribution staging | 10 | 真实 staging 可独立启动和 relocation；SDK/runtime/plugin 路径唯一；清单、许可证和已知系统依赖完整 |
| U10 Test package | 10 | 真实 CPack 测试包及解包 smoke、hash/metadata；DEB 优先，若未生成需单独记录 blocker，不宣称 DEB 完成 |
| U11 Regression | all | 当前 Phase 0 已有核心 SDK/CLI/Gateway/Runtime tests（如存在）及本阶段新增测试通过；非模型 Agent 基础 import/contract 不回归 |

最低新增测试/验证项：

- 错误 USD SDK ID、错误版本、缺失 plugin 或不匹配 ABI 可以被探针发现，错误可诊断；
- 对 CMake USD 查找错误路径，避免默默选用系统旧版本；
- C++ 与 Python 使用相同 SDK 进行真实 Stage 创建、保存与重开；
- OpenDCC 操纵指定对象的真实工作层结果；
- 受控环境发生非法路径/参数/层冲突时不修改只读资产；
- uv 环境重新同步后没有回到独立 usd-core；
- 发布目录移动后 launch、import、plugin discovery 和 fixture 仍可工作。

完成标准：U01–U11 均须真实核验；U02–U09 的核心任务不可用 mock、旧版、源码推断或仅 fallback 代替。U10 若仅 TGZ 成功则明确其通过范围、DEB 未完成状态和影响。若 GPU/UI、网络/系统权限、依赖版本冲突或实际编译故障阻止验收，记录确切 blocker、复现及修复建议；不宣称 Phase 0.1 完整完成。不能把多个关键失败掩盖为总通过率。

---

# 12. 交付物与报告

遵循当前仓库命名、布局和已有权威文件，不为追求指定名字而复制等价文件。至少交付以下内容或更新其等价现有版本：

## 12.1 代码 / 配置 / 构建产物

- 统一 native/upstream lock、Runtime manifest、适用的 uv lock/pyproject 更新；
- OpenUSD 26.11.x 构建、安装、验证脚本及真实 SDK manifest；
- OpenDCC 针对统一 SDK 的 CMake/源码兼容 patch 与独立 Windows/macOS 待办（如适用）；
- Python SDK/runtime 迁移及 fail-fast 探针；
- C++ probe、Python probe、真实 stage fixture、互操作/回归测试；
- staging/CPack 构建规则、部署检查、实际 Linux 测试发行包；
- 精确可复现的 build/run/test/package 命令，日志及实际证据文件路径（大型二进制与构建缓存按仓库规则保留而非提交 Git）。

## 12.2 文档

- `docs/architecture/UNIFIED_OPENUSD_SDK.md`：唯一 SDK 的版本、ABI、构建/目录、C++/Python、Runtime/Gateway 关系及升级流程；
- `docs/architecture/OPENDCC_USD_26_11_MIGRATION.md`：实际兼容缺口、变更、编译与行为证据、仍存在的 legacy 路径和风险；
- `docs/architecture/BUILD_AND_DISTRIBUTION.md`：构建、staging、依赖隔离、包生成、验证、平台差异和许可；
- 更新已有 README、AGENTS/VERSIONS/SDK/RUNTIME 架构等（只在本阶段实际改变有关内容时更新，保留项目既有约束）；
- `PHASE_0_1_REPORT.md`：专项执行结果、gate 判定及下一步建议；必要时更新原 Phase 0 backlog 中受影响的条目，不执行下一阶段。

## 12.3 PHASE_0_1_REPORT.md 必须包含

1. 已完成前置工作的引用及本阶段实际仓库状态；明确没有重复已完成的选型工作。
2. 实际 OpenUSD tag/SHA、SDK build ID、OpenDCC pin、主要依赖与 ABI 版本表；分别列出实际构建、C++、Python、Studio 加载路径及一致性证据。
3. OpenDCC 兼容迁移表：故障/根因/修复路径/API 差异/测试状态；列出必要源码 patch 与未修改的上游功能边界。
4. 各 runtime 的 `pxr` 来源、解释器/ABI、依赖隔离策略；证明独立 `usd-core` 是否已消除。
5. Hydra 默认路径/回退路径、viewport/selection/transform/material/plugin 验收证据与截图/日志链接（如真实获得）。
6. 双向互操作前后数据对比及保存、重新打开、只读基线不变的证据。
7. staging 和测试包的真实路径、大小、hash、依赖/许可证、relocation/clean-environment 测试及系统级安装是否已验证。
8. U01–U11 表格，含命令、退出码、证据、PASS/FAIL/BLOCKED/SKIPPED、未执行原因；不得只输出总分。
9. 真实工作量和风险：哪些改造应该保留、哪些需要跟随上游/自行维护、未来升级 26.11.x 或下个版本的步骤、回退边界。
10. 下一步建议：在验收达标后恢复原计划中尚未完成的 Phase 0 任务或进入经过用户确认的 Phase 1 SDK Foundation/Old Sofa；本阶段不得自动开展 Phase 1。

---

# 13. 执行纪律与停止条件

- **以真实源码、真实构建、真实加载、真实运行证据为准。** 不凭 README 的“支持”推断 ABI 或 GUI 可用，不生成伪日志/模拟截图。
- 不重复执行已经完成的上游确认与迁移评估，不修改未确认的 upstream pin。必要的版本修复和任何技术债务写入 ADR/报告。
- 统一 OpenUSD 的优先级高于保留某个旧 OpenDCC 插件，但不能通过无声删减本阶段核心功能取得假通过。若核心兼容修复代价过高，提交进一步修复/局部提取 OpenDCC 组件等方案及证据，等待用户作出架构决策。
- 不强制所有 Agent 统一 ABI；仅直接加载 USD 的进程必须符合 SDK 绑定条件。保留 headless SDK、Gateway 和原生 Studio 的合理隔离。
- 复用用户现有工作，不乱建平行项目、不改无关代码、不破坏已批准资产、不在未经许可的情况下修改全局系统配置或下载安装大型非必要依赖。
- 优先验证当前 Linux，跨平台只做明确的可扩展设计及未验证说明。不把 staging 或 TGZ 通过写成商用发行、正式签名或 Windows/macOS 已通过。
- 最终先完成报告和可复现命令，陈述所有真实未通过的 gates、需要用户决策的事项及影响，然后停止，等待用户验收。

参考（与实际选定版本/commit 对照）：
- OpenUSD 官方源码与 release：https://github.com/PixarAnimationStudios/OpenUSD
- OpenUSD v26.11.1：https://github.com/PixarAnimationStudios/OpenUSD/releases/tag/v26.11.1
- Hydra 1 逐步弃用说明：https://forum.aousd.org/t/deprecating-hydra-1-eventually/2804
- 独立 OpenDCC 上游（以用户批准 pin 为准）：https://github.com/opendccplatform/OpenDCC
- CMake install/CPack：https://cmake.org/cmake/help/latest/command/install.html 、https://cmake.org/cmake/help/latest/module/CPack.html
- uv：https://docs.astral.sh/uv/
