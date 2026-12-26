# Hitchcock OpenUSD AI-Native DCC — Phase 0.2
## Native Runtime Hardening, Optimized Build & Qt 6 Modernization

版本：v1.0 | 执行者：Codex | 首验平台：当前 Ubuntu Linux x86_64 开发机

本文件为 Phase 0.1 已验收后的专项技术加固任务。必须首先提交 Phase 0.1 已验证的项目成果，并打上本地 Git annotated tag `phase-0.1`。在完成基线冻结之前，不得开始依赖升级、修改源码或重新构建覆盖原有成果。

---

# 1. 项目背景与本阶段目标

Hitchcock 是基于 OpenUSD 的 AI-Native DCC 影视创作平台。核心架构保持不变：

- OpenUSD 为持久化场景、资产与世界状态的权威数据描述。
- OpenDCC 为 C++/Qt Studio、USD 编辑、Hydra 视口与工具框架。
- Hitchcock DCC SDK 可脱离 GUI，并通过受控 Gateway/IPC 为 Agent 提供可验证、可复用的能力。
- Strands Agents SDK 为副导演主 Harness，OpenHands Software Agent SDK 为 Coding Agent。保持多 Runtime、多进程这项既有架构决策。
- OpenUSD 的 C++ API、Python pxr、Hydra 及插件来自统一版本和可追溯的 SDK Build Identity，不能重新引入独立 usd-core 作为产品运行库。
- 当前使用 Storm 作为实时交互视口与预览渲染器。暂不引入 Cycles、Omniverse RTX、新的 renderer 或 HGR 模型。

此前 Phase 0.1 已完成 OpenDCC 与 OpenUSD 26.11.1 的真实统一构建、C++/Python/Studio 编辑闭环及 Linux TGZ/DEB 解包执行。报告中 U01–U11 为本机限定范围 PASS，130 项回归测试通过。

用户接受本阶段针对以下三个审核发现进行 **实际修复并验收**，而不是只提交调查报告：

1. Native Runtime 可能同时加载新版 TBB 及旧版 TBB，存在实际链接警告但长期并行稳定性未实测。
2. Phase 0.1 使用 Release -O0 构建，现有成果只能作为功能基线，必须建立正常优化构建与性能测量基线。
3. DCC Native Runtime 仍为 Qt 5/PySide2/Shiboken2 和 Python 3.10。为避免今后大量 UI、插件及 SDK 开发后再迁移，**现在必须迁移到 Qt 6 + PySide6 + Shiboken6，同时更新直接加载 USD 的 Python Runtime 至受支持版本**。

本阶段不进行 Hydra 2 的原生重写，允许保持 Phase 0.1 已验证的 legacy delegate → Scene Index 适配链；必须保证默认 Scene Index 路径和既有视口功能不回归。

## 1.1 当前实际基线（以仓库、报告及探针为准）

| 项目 | Phase 0.1 报告值 |
|---|---|
| 项目分支 | integration/opendcc-phase0 |
| 报告时 HEAD | 7526c92325b9bd95f0a1a78c4c5876bbfd0757a9（报告时有未提交成果，不是最终基线提交） |
| OpenDCC 上游 | opendccplatform/OpenDCC dev，pin 270d2f69f8e74541662cb548473f9b0f62d7fdb0 |
| OpenUSD | v26.11.1，commit 96c1989167d2aaab5bd34627f32a321a6b79866b |
| SDK Build ID | usd-v26.11.1-7581aa85e3918720 |
| 编译器 | Clang 14.0.0，C++17，libstdc++ ABI 1 |
| 构建 | CMake 3.31.10 / Ninja 1.13.2，Release -O0，共享库 |
| TBB | OpenUSD: oneTBB 2021.12.0/libtbb.so.12；Ubuntu Jammy Embree: 旧 libtbb.so.2 |
| OpenSubdiv | 3.6.1 |
| Studio | Qt 5.15.3，PySide2/Shiboken2 5.15.2，CPython 3.10.12 |
| DCC Worker | CPython 3.10.12；同一次构建的 pxr |
| 第三方 Binding | Qt.py 2.0.5，pybind11 3.0.1，OpenUSD 内置 Boost.Python |
| Agent | CPython 3.12.12，Strands 1.70.0，OpenHands SDK/Tools 1.73.1 |
| GPU/视口 | NVIDIA RTX 3080 Laptop GPU，OpenGL 4.6，HdStormRendererPlugin |
| 上游兼容补丁 | scripts/unified/studio.patch，临时宿主 overlay 修改 15 个文件，上游 vendor 无改动 |
| 已验证发行 | hitchcock-0.1.0-linux-amd64.tar.gz / .deb，约 356 MB；解包后约 1.56 GB，仅 DCC |

这些值是输入证据，不得写死为新阶段的实际探针输出。若进场状态发生变化，如实记录并判断是否仍可安全使用 Phase 0.1 基线。

## 1.2 范围约束

- 本阶段必须完成 Git 冻结、TBB 修复、Qt 6/Python 迁移、优化构建以及新基线回归。
- 当前不解决 Phase 0.1 发行包有 243 个 Debian 依赖包等商业部署/依赖精简问题；仅保证新构建仍能正常组装、重定位和解包执行，不能因升级破坏已有发布链路。
- 不升级 OpenUSD 至 26.11.1 之外的 release，不重新选择 OpenDCC 上游，不改变已 pin 的 OpenDCC commit。确有无法在当前 pin 实现的阻塞时，提交最小复现与建议，待用户明确授权。
- 不开发全量 Component Manager、在线更新服务器、完整 Windows/macOS 发行、插件市场或新的原生 Hydra 2 渲染架构；保留 SDK/runtime manifest、组件版本契约与未来扩展边界。
- 不引入 Cycles、Omniverse RTX（此处也称 OV RTX）、MoonRay、专有 renderer SDK、付费 Qt 组件或未经确认的大型额外依赖。
- 不开发 Phase 1 Old Sofa，不进行沙发最终渲染或精细建模，不添加外部模型、贴图、扫描、骨骼等艺术资产。所有测试 fixture 由代码原创生成。
- 不调用真实 LLM、启动付费模型、开启新的 Agent 产品功能。只保证现存非模型 Agent 相关 import/contract/Gateway 不回归。
- 不自行使用 sudo、修改全局系统 Python、Qt、驱动或共享库，不改变现有用户文件、已批准 Blender Gold Standard 和 Phase 0.1 的冻结产物。
- 除下文明确授权的本地 Git commit/tag 外，不执行破坏性 Git 操作，不 push 远端，不移动或覆盖现有 tag。

---

# 2. Task 00 — 首先冻结 Phase 0.1 Git 基线（强制前置 Gate）

此为用户明确授权的第一项工程操作。**先形成 Phase 0.1 的真实可追溯提交，再打 tag，再进行 Phase 0.2 开发。** 不要在含 Phase 0.2 修改的提交上补打 Phase 0.1 tag。

## 2.1 检查真实项目及工作树

只读检查当前实际仓库根目录、AGENTS.md、Git branch、HEAD、index、worktree、未跟踪和 ignored 文件，确认 Phase 0.1 报告、代码、patch、lock、测试及证据的实际位置。

读取（按实际文件路径适配）：

- PHASE_0_REPORT.md、PHASE_0_1_REPORT.md，以及上一阶段验收报告；
- upstream.lock.yaml、native-deps/runtime manifest、uv.lock；
- docs/architecture/UNIFIED_OPENUSD_SDK.md、OPENDCC_USD_26_11_MIGRATION.md、BUILD_AND_DISTRIBUTION.md；
- scripts/unified、scripts/opendcc、tests、fixture、reports/phase-0-1 中实际交付物；
- 已有源码来源、OpenDCC subtree、overlay patch、旧/new build/install/release 路径和原始可回退记录。

如项目不在当前目录，不能在别的仓库误提交；先定位正确根目录，无法确认则停止并请求用户提供路径。

## 2.2 提交 Phase 0.1

在最终核查后的正确仓库中：

1. 明确列出属于已验收 Phase 0.1 的源码、构建脚本、锁文件、manifest、必要文档、测试及轻量证据。确保源代码、overlay patch 和可复现配置不只存在 `.lab` 临时目录或未跟踪缓存中。
2. 大型原始构建树、SDK 二进制、CPack 大包、venv、依赖下载缓存等按仓库现有政策保存在 Git 之外，记录真实路径、必要 hash、归档/复建方法以及 artifact provenance。避免把巨大文件或编译器缓存误提交。
3. 检查 staged/unstaged/untracked 内容、敏感信息和无关用户改动。禁止无脑 `git add -A`，禁止提交 API key、token、凭证、个人配置或无关项目。使用明确的路径清单选择性 stage。
4. 不 stash、clean、reset、rebase 或覆盖用户无关工作。如果已有不属于 Phase 0.1 的 staged 改动导致无法安全形成独立提交，先停止并请用户作出选择。
5. 提交已确认 Phase 0.1 成果，例如 commit message：`chore: freeze verified Phase 0.1 unified OpenUSD baseline`。如果所有成果已被真实提交且内容一致，不制造人为的空提交；验证有效 HEAD 即可。
6. 记录提交 SHA、树状态、OpenUSD/OpenDCC pin、SDK Build ID、报告及原始标识。不把报告时旧 HEAD 误当作包含已验收成果的提交。

## 2.3 创建 annotated tag

在上述真实提交上创建本地 annotated tag，建议使用精确名称：

```bash
# 仅为已确认的 Phase 0.1 提交执行，先核对 tag 不存在
git tag -a phase-0.1 <verified-phase-0.1-commit-sha> -m "Hitchcock Phase 0.1: unified OpenUSD v26.11.1 and verified Linux DCC baseline"
git rev-parse phase-0.1^{commit}
git show --no-patch phase-0.1
```

若用户仓库已定义对应阶段 Tag 命名惯例，可遵循该惯例，但报告明确实际 tag 名称。若 `phase-0.1` 已存在且确实指向相同已验证基线，则复用并记录；存在冲突或指向不同提交则 STOP，不删除、覆盖或 force-update tag。

确认：

- tag 指向实际包含 Phase 0.1 源码、构建配置、lock、overlay patch、测试和报告的 commit；
- Phase 0.2 的新修改尚未进入该 commit；
- 旧二进制/发行产物在受控位置得到保留，或有经过验证的重建依据（tag 本身不保存被忽略的产物）；
- 所有被排除的无关工作仍安全存在；
- 不 push 远端。必要时在合法、安全的独立分支中开展 Phase 0.2，记录分支来源及 rationale，不能强制清理用户 worktree。

Task 00 必须通过后才能继续。将 commit/tag SHA 与原始 build/fixture/package hash 作为后续报告的基线证据。

---

# 3. Task 01 — 诊断依赖链与建立新版 Native ABI Matrix

在调整任何实际依赖之前，重放 Phase 0.1 代表性探针，并把现有依赖关系、失败和警告变成可复现证据。优先复用报告既有脚本，不重新实现一套重复 Runtime Manager。

## 3.1 实测 Native Dependency Graph

分别检查 C++ Probe、Studio native executable、Qt 插件、PySide/Shiboken、嵌入式 Python、pxr native extensions、OpenUSD/Hydra/Storm/Embree/OpenSubdiv 等真实依赖。

至少记录：

- 文件路径、实际源码版本、SONAME/DT_NEEDED、build ID、RPATH/RUNPATH、相关 loader search order；
- 编译时 include 路径、CMake target 和链接库来源；
- 实际进程 maps 中加载的 TBB、Qt、Python、OpenUSD 与主要插件；
- 动态加载插件引入的传递依赖（不能只看单个 binary 的 ldd）；
- Phase 0.1 双 TBB 的完整引入链，特别区分 OpenDCC 的直接 Embree 依赖、OpenUSD 可选 renderer/Imaging 依赖及其他传递路径；
- 已有 15 文件 overlay 的每项实际作用和升级影响；不得把必要 SDK/ABI 补丁仅隐藏在某次临时构建树中。

依赖图可以由脚本产生 JSON/YAML/文本，结合 `readelf`、`ldd`（对可信本地构建产物）、真实 loader/path probes 和进程映射。报告精确路径及证据，避免仅依据包版本名推断 ABI。

## 3.2 选择目标兼容矩阵

保持 OpenUSD v26.11.1 和已批准 OpenDCC pin 不变。基于官方文档、实际 pin 的 CMake 和源码、真实构建能力选择新的精确版本，而非盲目升级所有组件。

硬性目标：

| 组件 | 新目标 |
|---|---|
| OpenUSD | v26.11.1，同源构建生成新 ABI 对应的统一 SDK |
| OpenDCC | 保持已批准的独立分支 commit，在必要处使用可复现 patch/overlay |
| Qt | Qt 6，选择与 OpenDCC/PySide/Shiboken 配套的正式 release |
| PySide | PySide6，与目标 Qt 6 及 CPython 匹配 |
| Shiboken | Shiboken6 运行库、生成器及必要 tools，与 Qt/PySide 一致 |
| 直接使用 USD 的 CPython | 首选仍受支持的 Python 3.12.x 最新可用安全补丁，经验证后锁定精确版本；不得将 3.10 保留为新产品基线 |
| Agent CPython | 保持当前已有 3.12 runtime 及独立环境，不强制与 Native Runtime 合并，也不为本阶段改变 Agent 依赖 |
| TBB | 新 DCC 运行时采用经过验证的一个兼容 TBB 代际/ABI 构建；默认优先现有 oneTBB 2021.12 或经需要验证的兼容版本 |
| Embree | 选择与选定的 TBB 及现有 OpenDCC/OpenUSD API 兼容的构建版本 |
| OpenSubdiv / OCIO / OIIO / MaterialX 等 | 优先保留兼容版本；只有实际 ABI 或 build blockers 才定点升级 |
| C/C++ toolchain | 按 Qt 6、Shiboken6、OpenUSD、TBB 需要选择统一且受控的工具链；若 Clang 14/libclang 不满足生成器要求，则使用兼容新版工具链并锁定 |

Qt 6 版本优先考虑兼容且维护中的成熟版本，但不硬编码未经实验的 minor/patch。Python 3.12 是建议的共同基线；如果确实无法满足经验证的 native 依赖，可提出同样仍受支持的其他 Python 版本及影响，由用户确认例外。不得默认绕回 Python 3.10 或 Qt5。

必须区分 CPython 的 major/minor、具体 patch、SOABI、编译头文件及 libpython；Qt 的 release 版本、构建选项、库路径、C++ ABI 和 PySide/Shiboken 生成器版本。Qt C++ 库与 Python wheel 可能携带不同的 Qt 实例，禁止无声混用。

若需下载商业组件、取得特定许可证、安装系统级依赖或大幅扩大依赖范围，先说明并获得用户确认。仅使用合法可再分发/可审查的公开 OSS 构建来源，不默认用户持有商业授权。

将真实选型结果写入现有 authoritative native/runtime lock，并生成迁移前后兼容矩阵（可放 docs/architecture/NATIVE_RUNTIME_MODERNIZATION.md）。记录被弃选候选及实际原因，不建立多个互相冲突的版本权威源。

---

# 4. Task 02 — 解决双 TBB 依赖冲突

## 4.1 修复原则

目标不是让错误或警告消失在日志里，而是保证新产品 Native DCC 进程在已验证的实际运行路径上不混用两个互不兼容的 TBB ABI。

优先路线：

1. 确认旧版 libtbb.so.2 的真正来源（Phase 0.1 报告指向 Jammy Embree）。
2. 根据已 pin 源码实际 API，选择可兼容 OpenDCC 及 OpenUSD 的 Embree release/build，优先重新从源码编译 Embree，使用与新 OpenUSD SDK 相同的一套 oneTBB headers/libraries。
3. 如果能保留现有 Embree major（例如报告所用的 Embree 3），优先最小改造，不为追求新版本而无故引入 Embree 4/API 大迁移。若现有版本不支持目标 TBB，评估实际可行的补丁或兼容升级。
4. 同时检查 OpenSubdiv、其他 native dependency 和动态加载插件是否通过其他路径引入老 TBB；修正 include/library 查找顺序，并重新构建必要的受影响对象和二进制。
5. 正确使用 CMake targets、明确 native prefix、工具链和 runtime launch environment。所有集成进同一 DCC 进程的目标应共享一套批准发现的 TBB runtime。

允许经证据验证的最小架构调整，但不能以删除必要的视口/选择/几何能力、关闭本阶段既有核心渲染路径或回退 OpenUSD 版本来获得虚假成功。某个编译选项确实未被使用且只是可选第三方组件时，必须提供依赖链、行为回归及理由，才可将其 defer；不得为掩盖问题随意禁用 Embree。

若某未来非核心独立 worker 必须保留不同的 TBB ABI，必须通过**进程级隔离**实现，且不能将两套 TBB 混入新 Studio/DCC Worker 进程。本阶段优先消除核心 native 组的双 TBB；若需要较大架构调整才能做到，先提交实际阻塞与备选路径，请用户决定，不自行扩大范围。

禁止：

- 用符号链接、改名、伪造 SONAME、替换动态库文件或全局 LD_PRELOAD 欺骗加载器；
- 修改系统安装的 TBB/Embree 库来掩盖项目构建错误；
- 忽略 linker conflict warning 并声称问题已解决；
- 只验证静态 ldd，忽略真实启动后的 plugin/renderer load；
- 在替换某依赖后不重新验证所有相关头文件和链接产物。

## 4.2 验收与稳定性

在新版目标 runtime 和发行副本中实际运行以下探针：

- 真实 C++、Python pxr、Studio/Storm 交互、必要的 OpenDCC/本阶段覆盖插件加载；
- 实际加载的 libtbb 路径/SONAME、TBB version、加载来源，经进程 maps 或等价可信运行时证据确认每个被测核心 native 进程只加载批准的一套 TBB ABI；
- 静态依赖闭包和实际运行后无 libtbb.so.2 等旧 TBB ABI 意外进入新版核心 runtime；保留的 phase-0.1 回退目录可以有旧库，但不可出现在新运行路径里；
- 不再出现原双 TBB 依赖冲突的链接警告，不能只隐藏 warning；
- 构建后执行同构建 C++↔Python 互操作、Storm draw/picking/edit smoke；
- 执行可重复多线程/并行压力测试，覆盖真实的 Stage 构建、分层引用/更新、必要的几何/OpenSubdiv/Imaging 工作负载；如 Embree 确实参与测试功能，使用其实际调用路径验证。不把所有 Python 线程操作误当作 native TBB 并行工作负载；
- 重复打开/关闭与加载/保存测试 Stage（建议至少 30 个受控循环）；独立并行负载和重复 Studio/worker 生命周期测试；目标为至少一次有意义的连续稳定性运行（建议 20–30 分钟，按机器资源和真实 workload 设定，记录实际持续时间，不能用空等待凑时长）；
- 记录 crash/segfault、错误、警告、进程退出码、对象/属性断言、峰值 RSS 和是否存在持续异常内存增长。基线与压力测试使用独立临时目录和明确资源上限。

有限的压力测试只支持当前场景及测试时长的稳定性，不宣称已经形式证明所有长期并行行为无问题。若仍发生双 TBB 或无法验证核心路径，TBB Gate 保持 FAIL/BLOCKED，本阶段不得宣称完整通过。

---

# 5. Task 03 — 迁移 Qt 6 / PySide6 / Shiboken6 / Native CPython

这是本阶段的核心开发任务，不是评估未来方案。要求在 Linux 上将实际产品 Studio 和对应 DCC Worker 运行栈迁移至新版组合，并保证 Phase 0.1 行为闭环继续成立。

## 5.1 先复用上游现有兼容代码

当前 OpenDCC 独立分支的公开源码已有 Qt5/Qt6 选择、PySide2/PySide6、Shiboken 生成器及新版 OpenUSD 内置 Boost.Python 的兼容逻辑。请以实际 pin 受控 checkout 为准，读取必要 CMake、Qt UI、Python/QObject/pyside 绑定和 typesystem 源码。

不要根据 README 宣称 Qt 6 已经可用。真实完成 configure、build、install、启动、编辑及发布探针。

优先沿用当前项目的外层 CMake/build scripts、统一 SDK 锁、vendor 无修改/overlay patch 方式。对既有 15 文件 overlay 分类：仍需要、已被新版路径解决、适用条件变化、新增回归；保留最小必要 patch，不盲目复制所有旧改动。对于 vendor 必须修改的地方，记录精确原文件、改动、原因、ABI/API、验证及未来 upstream 合并方式。

## 5.2 统一 Python ABI 与 OpenUSD SDK 重建

- 必须提供新 CPython runtime 的真实解释器、开发头文件、libpython 和 SOABI。优先 Python 3.12.x 受支持版本。
- 从同一个 OpenUSD v26.11.1 源码和精确 commit 重建 Python 3.12 ABI 版本的统一 OpenUSD SDK，包含 C++ libraries、真实 pxr Python extensions、Hydra/Storm、必需 plugins/schema/resources。
- 使用新的 TBB 统一依赖和实际选择的 C++ 工具链，确保 OpenDCC、C++ probe、Studio embedded Python、DCC Worker 和其他直接使用 USD 的产品进程链接/加载这个新的 SDK build identity。
- 旧 Python 3.10 SDK 保留为独立 Phase 0.1 回退基线，不复制其 _usd.so 等原生扩展到新 Python，也不把两份 pxr 混入新产品 runtime。
- 保持 Agent CPython 与依赖环境独立；Agent 不应直接装入独立 usd-core。如需要调用 USD，沿用现有 Gateway/DCC Worker。
- 验证 uv sync/环境重建后仍加载同一批准 pxr/native library，不被系统包、wheel 或旧 prefix 覆盖。
- 新 SDK Install prefix 和 manifest 必须可独立定位、版本化、可与旧基线共存，记录 source pin、build options、ABI、文件来源/路径及 actual build identity。

不能仅把 `requires-python` 改成 3.12 而没有重建 pxr；必须验证 Native Python embedding 和 Python native extension 的真实二进制兼容性。

## 5.3 Qt 6 构建、部署与 Binding 迁移

明确 Qt 6 SDK 的来源、版本、可用 modules、qmake/qtpaths、CMake packages、开发头文件、二进制库和运行插件。按所选 PySide6/Shiboken6 版本官方构建要求选择匹配的工具链和 libclang；必要时从源码构建 PySide/Shiboken 及 generator tools。

若采用 PySide6 wheel，先确认它携带的 Qt 库与所构建 C++ Qt host SDK 的实际一致性以及 generator/headers 的来源。对于 C++ Studio + Python Qt binding 的同进程架构，不能默认任意 pip 安装的 PySide6 可与另一份 Qt6 安装安全共存；优先复用同一可追溯 Qt 构建，必要时源码构建 Python Binding。

重点审查和按实际错误修复：

- CMake Qt5/Qt6 target、OpenGLWidgets、SvgWidgets、Qt Multimedia 及实际模块变化；
- Qt Advanced Docking System 或既有 dock/panel 框架的 Qt6 兼容版本；
- PySide6/Shiboken6 library、generator/tools、typesystem XML、namespace、libclang、Qt/Python 绑定路径；
- Qt.py 或现有 Qt abstraction 对 Qt6 的支持，优先使用现有适配层；
- OpenGL context、QOpenGLWidget、viewport event/picking、Qt input/mouse enum、坐标转换、HiDPI、Qt signals/slots 与 TBB/其他宏冲突；
- menu/action、dock/panel、script/editor、settings、UI 线程/Qt object lifecycle；
- 真实 C++↔Python bridge、嵌入式 Python、OpenDCC Python/C++ package discovery、用户已有的 Hitchcock plugin；
- 如果已有 timeline、layer/outliner、transform 工具，是既有行为回归范围的一部分；不在本阶段添加完整新功能。
- Qt5 → Qt6 的用户 settings/project schema 兼容：不要覆盖现有 Phase 0.1 用户配置。使用独立测试 HOME/设定目录，对必要迁移提出可回退策略。

出现可选 Qt Multimedia 等现有非核心能力未验证时，记录实际状态和待办，不将未验证功能认定为通过。不得因无法构建某个 Qt6 模块而无声回到 Qt5。

## 5.4 Qt6 真实运行身份探针

至少输出并验证：

- Studio 自身真实二进制路径、编译期与运行期 Qt version、Qt plugin ABI；
- QtCore/QtGui/QtWidgets/OpenGL 相关实际加载库路径及 QPA plugin 来源；
- Qt Python API / binding 名、PySide6 version、Shiboken6 version、其实际 import/module/native lib 路径；
- Studio embedded Python 与 DCC Worker 的真实 CPython version、sys.executable/embedding identity、SOABI、libpython 与 pxr source；
- 真实 C++/Python OpenUSD 版本、SDK build ID、准许路径、TBB/Embree native dependency；
- 必要时测试新 runtime 对错误 Qt5/PySide2/SDK/Python ABI 路径能够 fail fast。

**发布和活动 runtime 必须实际使用 Qt6 + PySide6 + Shiboken6 + 新 CPython；Qt5/PySide2/Shiboken2/Python3.10 仅存在于隔离的已标记旧基线，不能出现在新产品进程实际加载图中。** 所有同一进程内的 Qt 6 库来自批准兼容构建；不得静默从另一套系统或 Python wheel 拾取 Qt 库。

若新版 Qt6/Binding 的核心 GUI 与 edit loop 未通过，修复范围须进一步定位，不将其写成已完成迁移。遇到必须切换上游、商业依赖或其他未授权架构的阻塞时停止相关任务并报告真实证据。

---

# 6. Task 04 — 建立正常优化的 Native Build 与性能基线

## 6.1 专用正式优化配置

Phase 0.1 报告中的 Release -O0 并不代表正常优化发布性能。查明 -O0 来源及为何出现（例如内存/临时故障定位/toolchain override），以新的独立 build/install prefix 生成完整优化 SDK/Studio 构建。

要求：

- 选定标准的 Release（正常编译优化，如 -O2 或 -O3；以工具链和项目实际默认值为准），必要时另提供 RelWithDebInfo 或 debug/diagnostic 配置，不以诊断配置冒充正式性能基线。
- 确保 OpenUSD、OpenDCC、项目自有 C++ SDK/probe 和需重编的主要依赖符合已锁定的配置；第三方库可遵循自身正式优化方式。
- 检查 `CMAKE_BUILD_TYPE`、`CMAKE_CXX_FLAGS`、target-specific options、toolchain/environment overrides、`compile_commands.json`/Ninja 真实编译及链接日志。对代表性核心源文件验证实际有效优化参数；扫描异常 -O0 或优先级覆盖；若确有局部源文件需要特殊选项，记录原因和范围。
- 不为了追求 benchmark 而禁用安全检查、改变 USD 语义、违反浮点约定或启用未经验证的 aggressive fast-math 等选项。不要求 PGO/LTO/GPU 后端切换等附加优化。
- 分开保留 Phase 0.1 原始 -O0 build/install/release 和新优化 build，不能覆盖旧产物。更新 build identity、CMake presets/选项、README、复建命令及资源限制。
- 根据当前机器内存/CPU 选择可承受的 Ninja 并发；真实 build 日志应保留。禁止编译失败后仅修改 manifest 标称 Release。
- 最终确认产品 Launcher、Studio、DCC Worker 与 staging 都实际使用同一个新版优化 USD SDK 和相应产品 native runtime，而不是误使用旧 -O0 版本或另一份系统 SDK。

可以在实现层面将 Task 02、03、04 的实际原生重编合并为一套目标构建，以减少重复的大型编译；在每次改动前记录可追踪根因和中间验证，不能将最终成功归因于没有证据的某个单点修复。优先完成所有已确认依赖后再开展全量优化构建。

## 6.2 真实基准测试（不承诺固定增益）

以 Phase 0.1 已有的 -O0 基线和当前机器 RTX 3080 Laptop GPU 为可追踪参考，建立新旧可比测试协议。明确哪些比较属于整套 stack 变更（旧 Qt5/Python3.10/TBB 对新 Qt6/Python3.12/TBB），哪些是同版本、同工具链、同依赖的纯编译优化比较。没有 matched build 不声称具体提升完全来自优化参数。

如资源允许，使用相同新 stack 的无优化/诊断 build 与优化 build 做小规模 matched comparison；若全量重复构建成本过高，可先报告原基线和新优化基线的对照及混杂因素，保留方法，不强制重复昂贵全量构建。必须有真实可复现的性能结果和实际编译优化证据。

测试 fixture 一律程序生成且可重建：

- 原 Phase 0.1 小场景用于回归；
- 构建中等规模与更大规模的 mesh/Prim/instance/transform/layer 测试场景，按当前硬件及内存选择规模；至少记录真实 Prim/mesh/points/triangles/instances 数量、分辨率和场景文件大小；
- 优先覆盖 authored Prim 与 instancing 两类，避免用单一简单样例推断生产级场景表现。

至少测量：

| Workload | 指标 |
|---|---|
| Stage open / composition | 首次/冷态及 warm 重复加载耗时、实际 prim 数 |
| USD authoring | 代表性大量 transform/geometry attribute 编辑时间 |
| Save / reopen / inspect | 耗时、真实语义/属性断言 |
| Native geometry / imaging | 代表性 mesh/composition/并行工作负载耗时及 RSS |
| Storm viewport | 实际绘制帧耗时或 FPS、初次可见时间、camera/transform 编辑交互响应 |
| Process lifecycle | 启动/关闭、稳定性、峰值 RSS；必要时记录 GPU memory |

建议每组 warm test 至少 5 次（实测样本、median 和实际波动；如有 p95 则提供足够样本数），记录硬件/driver、渲染 backend、窗口或渲染分辨率、场景规模、camera path、测试时长及计时方法。冷启动与缓存命中区分；不要清理系统缓存或影响其他用户进程来伪造 cold run。合理限制 CPU/GPU/内存使用。

视口 benchmark 需要测量真实绘制和相机/transform 更新，不能以 Python 空循环 FPS 代替。可用任务计时/现有 viewport 事件接口、实际帧完成证据、受控外部测量（以真实可用 API 为准）。记录是否启用 vsync、GPU 或 CPU 渲染 backend、显示分辨率、是否受窗口刷新率限制。不要用未定义或不可信的数字作为正式结论。

不设虚构的“必须 2 倍加速”或“任意场景 60 FPS”目标。发现显著回归，提供可复现证据并定位原因；新的优化构建在功能完整的前提下必须能够正常运行并形成可信性能基线。

---

# 7. Task 05 — Storm 实时交互验收与渲染器边界

## 7.1 本阶段渲染路线

Hydra 是 OpenUSD 的 imaging/rendering 接口及框架；Storm（HdStorm）是高性能 GPU 光栅化 render delegate，适合实时浏览、场景预览和交互编辑。它不是电影级物理路径追踪渲染器。

当前 Hitchcock 的优先目标是 DCC 核心基础，因此 **Storm 保留为唯一必需的现阶段 viewport renderer**。本阶段不引入 Cycles / Omniverse RTX / MoonRay，不重构现有 Scene Index 适配链。Cycles 可作为后续物理路径追踪实验候选，Omniverse RTX 也具备实时路径追踪与 Interactive Path Tracing 模式，但 NVIDIA GPU、SDK 集成、Hydra 接入方式、平台/许可等均需单独评估；不能因为拥有 RTX GPU 就认为能直接无修改把 OV RTX 载入 OpenDCC。

为未来 HGR 保留既有 Renderer Worker/Gateway/RenderJob、camera、frame/timecode、USD 场景引用及 AOV contract 边界。现在不开发 HGR、附加 AOV 或生产渲染器。

## 7.2 Qt6 + Storm 与 OpenDCC 实际回归

重放 Phase 0.1 的完整真实编辑流程（不仅仅启动和显示）：

1. Python DCC Worker 用新统一 SDK 创建 fixture、保存并关闭；C++ probe 独立读取并修改工作层。
2. OpenDCC Qt6 Studio 使用实际 HdStorm renderer 打开 fixture，在真实 GPU/显示环境中正常绘制。
3. 查看 camera/orbit/pan/zoom、实际 viewport picking、outliner/selection 结果；校验选中已知 Prim，而不是仅 UI list selection。
4. 实际 transform manipulator 操作，验证 Undo/Redo、对目标 Prim 保存变换，其他轴、非目标 Prim 不变，避免将自动化拖动偏差写成渲染故障；记录实际 viewport 尺寸与坐标。
5. 验证基础 UsdShade/UsdPreviewSurface material binding 和可见材质效果、必要 plugin 与 schema discovery、embedded pxr/PySide6/Shiboken6 调用。
6. Python 独立重开 Studio 保存结果，再通过 Gateway 修改另一个测试属性；Studio 显式 reload/reopen 并真实再次拾取、校验最终状态。
7. 验证原始只读 fixture SHA256 和源数据未变，无同层无协调并发写、无跨进程共享 Stage/Qt pointer。
8. 运行已有插件/panel 真实调用工作流，确保 GUI thread、UI event loop、worker、timeout/error 不回归。
9. 用新优化构建运行 Task 04 的 Storm viewport 性能场景，记录实际 GPU、OpenGL/Hgi backend、driver、delegate 身份、默认 Scene Index 路径、FPS/帧耗时/交互证据。

允许保持已验证的 legacy delegate → Scene Index 适配层。如果默认运行依赖 legacy fallback 环境开关才能成功，应明确失败原因，并保留本阶段的核心回归 Gate 为 FAIL/BLOCKED；不把强制回退写成正常迁移成功。直接 HydraOps 或完整 Hydra 2 native API 未验证仍标记未覆盖，不扩大本阶段任务。

如果实际执行环境无 GUI/显卡，记录真实 headless 测试和 blocker，请提供本机验收命令与证据要求，不生成仿真截图或用 mock 代替 GUI 验收。

---

# 8. Task 06 — Runtime / Build / CPack 回归（不扩大商业部署范围）

复用已建立的 CMake + uv + CPack 和 Runtime Manager 体系，确保新 stack 不破坏 Phase 0.1 的构建与发行能力。

- 更新 existing native locks、upstream lock（OpenDCC/OpenUSD source identity 保持原 pin）、runtime manifest、SDK build manifest、build scripts、platform config、launcher 和 package metadata。
- 新版本的 studio-native 与 dcc-worker 能在各自进程中加载统一新 USD SDK。Agent runtime 仍可在独立 Python 中完成现有 import/pip check/tool contract，Gateway 调用正常，不装独立 usd-core。
- 保持整个安装与运行过程可追溯、无全局 PATH/PYTHONPATH/LD_LIBRARY_PATH 污染，明确每个 runtime 的活动 build identity 及原生兼容组；不要求现在开发 Component Manager。
- 更新需要受 Qt6/Python3.12/Embree/TBB 迁移影响的 CMake install / staging 部署规则。确保收集必要 Qt6/PySide6/Shiboken6、Qt/OpenUSD plugins、pxr、libpython、正确 TBB 与真实依赖；根据实际安装布局验证 RPATH/RUNPATH、plugin 搜索路径、Qt deploy 行为，不携带活跃旧版 Qt5/CPython3.10/TBB ABI/独立 usd-core。
- 重新生成新的 Linux TGZ 和 DEB 测试发行包（版本按现有仓库规范，建议体现 0.2 开发版本）；保留 Phase 0.1 原包及 SHA256，比较新包文件清单。
- 在隔离临时目录、独立 HOME、清理开发期环境变量后执行实际 staging/TGZ/DEB 解包重定位测试，验证 Launcher、实际 Native/Python probes、SDK/TBB/Qt6/CPython 身份、真实 GUI/Storm/编辑闭环与插件加载。
- 若通过已存在的安全回退机制启动 Phase 0.1 独立旧安装，应验证仍可独立运行，不强制把新旧库组合；不能因为 Tag 存在就宣称旧安装已恢复运行。若旧产物未实际启动，报告回退证据边界。
- 记录真实产物路径、大小、SHA256、manifest、运行路径、系统依赖变化、动态加载扫描；不依赖编译机特有绝对路径。
- 保留既有许可证及 NOTICE；新引入/升级的 Qt6/Python/Embree/TBB 等应记录许可来源和需要进一步审查的内容。未经完整许可及发行审查，不声称可商业分发。

**本阶段明确 defer：** Debian 243 依赖项的精简、干净机/跨发行版全覆盖、系统级安装卸载、Windows/macOS 实际发行和签名、商业级更新服务/Component Manager。当前仅以本机独立解包运行和真实 SDK/Qt/TBB 路径检查为回归标准。不要为解决这些已延期事项大规模改造安装器，也不要把未测事项标为已完成。

---

# 9. Regression & Acceptance Gates

本阶段各 Gate 一律记录真实命令、退出码、运行路径、版本、实际证据与 PASS / FAIL / BLOCKED / SKIPPED。原 Phase 0.1 的 PASS 不自动继承为新版本的 PASS。不得伪造 test output、截图或 benchmark。

| Gate | 内容 | 验收标准 |
|---|---|---|
| H00 | Phase 0.1 freeze | 真实完成源代码基线 commit 和 annotated tag（或验证同一既有 tag），保留旧 SDK/产物和证据，明确 SHA；必须先于迁移修改 |
| H01 | Native ABI matrix | 真实依赖图、版本锁、Qt/Python/TBB/Embree/toolchain 兼容选型完整；OpenUSD/OpenDCC pin 保持 |
| H02 | TBB conflict resolved | 全新 core native runtime 实际构建和动态加载无旧 TBB ABI 混用及原冲突警告，真实并行/生命周期压力测试及结果 |
| H03 | Unified SDK migration | OpenUSD v26.11.1 使用受支持的新 CPython ABI 和目标 native deps 重建；C++、Python、Studio 同 SDK build identity |
| H04 | Qt 6 migration | Studio 真正 Qt6 + PySide6 + Shiboken6 + 新 CPython，实际编译/链接/安装和 runtime identity probe，无旧 Qt5/PySide2/Python3.10 回退 |
| H05 | Optimized release | 真实 Release 优化编译配置、compile evidence、产物/启动/打包路径一致；无未授权全局 -O0 |
| H06 | Cross-language & edit | C++/Python 互读互写、真实 Qt6 Studio picking、transform、Undo/Redo、保存、Gateway 编辑与 reload；只读资产 hash 不变 |
| H07 | Storm real-time | 真实 GPU/Storm 绘制、默认 Scene Index 适配路径、交互和基本材质/插件真实验收；视口性能基线，不通过额外 renderer 掩盖故障 |
| H08 | Performance baseline | 真实 stage/authoring/save/geometry/viewport 基准及环境，原 -O0 vs 新构建的可比边界清晰，必要的性能回归被归因 |
| H09 | Runtime/Agent regression | 新 DCC Worker uv/实际环境重建后正常、Agent runtime 独立，现有 import/Gateway/contract 无回归；不调用模型 |
| H10 | Linux package regression | 新 TGZ/DEB 真实生成和解包运行、重定位；Qt6/新 Python/SDK/TBB 单一批准路径有效；不冒充商业安装 |
| H11 | Functional/regression | 重跑已存在的 Phase 0/0.1 tests（报告原 130 项），新增 TBB/Qt6/ABI/optimized build/staging 适配 tests；保留负例和具体失败 |

Gate H00 是硬性前置条件。H02、H03、H04、H05、H06、H07 为本阶段核心功能验收，不得标记为仅源码验证、暂时保留 Qt5 或 -O0 而整体 PASS。H08 必须包含真实性能测量，但不设未经验证的固定速度倍率。H09–H11 保证既有集成不回归；未实测项单独说明。

最低负例及回归覆盖：

- 错误 USD build ID、错误 Python ABI、Qt5 路径/错误 PySide 插件、错误 TBB prefix、缺失必要 plugin，应明确拒绝或产生可解释错误；
- CMake 错误 SDK/Qt/TBB/Embree 搜索路径不能默默使用系统旧库；
- 新的 pxr 与嵌入 Python 只加载相同批准 SDK/Python ABI；
- OpenDCC Studio 选择、transform、Undo/Redo 与工作层正确保存；
- 新 Qt6 viewport 的 mouse coordinate / HiDPI / 控件操作（至少实际当前显示条件，其他为未验证）；
- 错误 Prim/参数、非法路径、revision 或 workload 冲突不破坏只读资产；
- 真实加载必要插件时无旧 TBB/Qt5 混用；
- 对新优化 build 独立运行完整原回归，包移动后重跑关键路径。

对于已有 tests 中因 Qt6 或 CPP ABI 更新而需要变更的部分，记录原功能、变更原因、新测试覆盖和实际结果；不得删除失败测试来达到通过率。新增低层 native tests 优先真实计算或实际运行 probes；mock 仅能验证接口或单元边界，不能代替核心 Native/GUI/SDK 验收。

---

# 10. 交付物

优先适配当前仓库已有文件约定，不重复创建新的权威文件或一个平行项目。

## 10.1 基线与代码

- Phase 0.1 的真实 Git commit、annotated tag 和确认记录；不 push。
- Phase 0.1 与 Phase 0.2 的 runtime/SDK build identity、旧产物路径和回退策略，保留必要 manifest/hash。
- 更新的 native dependency/runtime/SDK lock 和可复现构建入口。
- TBB/Embree 重建或其他经验证的必要依赖改造、真实动态库闭包探针及压力测试。
- Qt6/PySide6/Shiboken6/Python ABI 迁移及 OpenDCC overlay/patch；包括实际 new unified OpenUSD SDK。
- 正常优化 CMake 配置与构建证据、性能测试 fixture、结构化结果和运行日志。
- 新的 C++/Python/Studio/Storm probes、回归及负例测试。
- 新 Linux staging/TGZ/DEB 包和实际校验报告，不提交大型二进制至 Git。
- 与现有 Component/runtime manifest 兼容的版本化路径和活动 build 约定；不实现在线组件升级。

## 10.2 文档与报告

建议更新/新增以下内容（现有等价文档优先）：

- docs/architecture/NATIVE_RUNTIME_MODERNIZATION.md：真实 ABI 矩阵、依赖图、Qt6/Python/runtime migration、TBB 决策与证据；
- docs/architecture/UNIFIED_OPENUSD_SDK.md：新的 Build Identity、源 pin、统一 SDK 及 ABI/版本契约；
- docs/architecture/OPENDCC_USD_26_11_MIGRATION.md：更新 overlay 差异及 Qt6 迁移相关风险；
- docs/architecture/BUILD_AND_DISTRIBUTION.md：实际编译优化配置、复建/打包/重定位指令、明确延期事项；
- docs/architecture/ADR/ 的最小必要新增或更新：TBB 单 ABI、Qt6/Python 版本、Release 构建、Storm 视口与渲染器边界；
- 现有 README、AGENTS.md、VERSIONS、ROADMAP 等仅在有真实改变时更新，保留用户约定。
- PHASE_0_2_REPORT.md：完整实施、实证验收和下一步建议。

## 10.3 PHASE_0_2_REPORT.md 必须包含

1. **Phase 0.1 冻结结果**：实际 branch、commit SHA、annotated tag 与 tag 指向的 commit，提交范围、排除文件、原 SDK/产物位置/hash、回退边界。
2. 迁移前后精确版本与兼容矩阵：OpenUSD/OpenDCC SHA、新 SDK Build ID、Qt/PySide/Shiboken/Python ABI、TBB/Embree、C++ 工具链、优化配置；包括真实加载路径证据。
3. 双 TBB 根因、旧/新依赖图、实际选择和修复、链接器告警、进程动态映射、插件加载、压力测试 workload、持续时间、结果和剩余限制。
4. Qt6 迁移表：每项实际代码或构建变更、失败/修复/回归、现有上游兼容路径、Hitchcock patch、真实 GUI 及 Python binding 验证；说明是否移除旧活动 runtime 依赖。
5. 优化构建：真实 build flags、检查方式、性能测试场景/环境/样本/结果；区分整体 stack 变化与单一优化幅度，列出未验证项及回归。
6. Studio/Worker/C++/Gateway 真实编辑闭环、Storm renderer、默认 Scene Index 适配路径、截图/实际事件日志/数据断言、只读资产 hash 证据。
7. 新发行目录、TGZ/DEB 路径、大小、SHA256、依赖/插件探针、解包和重定位结果；承认哪些依赖、系统安装及商业发布尚未验收。
8. H00–H11 完整表，逐项列出真实命令、退出码、证据、PASS/FAIL/BLOCKED/SKIPPED，不将未执行项计作 PASS。
9. 实际工作量、新增 patch 和上游维护建议、未来通过同一 ABI 组升级的策略、回退方式及明确技术债务。
10. Phase 1 的继续条件和简洁 backlog（SDK Foundation / Old Sofa），不要开始 Phase 1。

---

# 11. 执行顺序与停止条件

1. **首先完成 Task 00 的 Git commit/tag；确认基线以后才能开始其他任务。**
2. Task 01 实测依赖并选择目标兼容矩阵，记录风险和必要的授权事项。
3. Task 02/03/04 可在同一独立构建周期内协调实现：先锁定新版工具链、CPython、Qt6、TBB 与兼容 Embree 等依赖，再构建新 ABI 的正常优化 SDK、OpenDCC 与 bindings；保留可单独归因的证据，避免把多个故障混为一谈。
4. Task 05 完成 Qt6/Storm/完整编辑闭环及实际性能基线。
5. Task 06 更新 package/staging、验证新运行布局并执行完整回归。
6. 提交报告并等待用户验收。除用户已明确授权的 Phase 0.1 冻结操作之外，不自行 push、发布到远端或打新的 Phase 0.2 tag；不要自动执行下一 Phase。

如果某个混合 ABI/runtime 的实际阻塞无法在现有授权下解决，尽可能完成其他独立工作，提交确切最小复现、日志、影响、备选路线和需要用户决定的事项。不得回到旧 Qt5/CPython3.10、旧 -O0 或双 TBB 路径来宣称本阶段完成。

本阶段完成后，Hitchcock 的正式新开发基线应当是：**OpenUSD 26.11.1 + 单一兼容 TBB ABI + Qt6/PySide6/Shiboken6 + 受支持 CPython + 正常优化构建 + Storm 实时视口 + 多 Runtime/Gateway**，并且能够通过本机真实回归及 Linux 发行测试。

---

参考资料（以实际 pin 版本和已选构建工具对应官方文档为准）：

- OpenUSD v26.11.1: https://github.com/PixarAnimationStudios/OpenUSD/releases/tag/v26.11.1
- OpenDCC 独立上游: https://github.com/opendccplatform/OpenDCC
- Qt for Python: https://doc.qt.io/qtforpython-6/
- Python 版本维护状态: https://devguide.python.org/versions/
- OpenUSD Hydra / Storm: https://openusd.org/26.08/intro.html
- Cycles（仅未来生产渲染候选，不在本阶段接入）: https://docs.blender.org/manual/en/latest/render/cycles/introduction.html
- Omniverse RTX（仅未来评估，不在本阶段接入）: https://docs.omniverse.nvidia.com/materials-and-rendering/latest/rtx-renderer_overview.html
- CMake/CPack: https://cmake.org/cmake/help/latest/module/CPack.html
