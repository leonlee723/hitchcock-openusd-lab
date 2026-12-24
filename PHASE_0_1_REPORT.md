# Phase 0.1 · 统一 OpenUSD SDK 与 Linux 发行验证

2026-12-24，Ubuntu 22.04 x86_64。只验收本阶段 Linux 测试范围。未启动 Phase 1、真实模型或新渲染器。

## 基线和身份

复用 [Phase 0](PHASE_0_REPORT.md) 和 [ADR 0003](docs/architecture/ADR/0003-opendcc-platform.md)。[开始状态](reports/phase-0-1/baseline.log)已有修改及未跟踪工作。仍在 integration/opendcc-phase0，HEAD 7526c92325b9bd95f0a1a78c4c5876bbfd0757a9，未清理或提交。未重新选型、拉取或变更 [opendccplatform/OpenDCC](upstream.lock.yaml) dev，继续使用 third_party/opendcc 的 squash subtree，SHA 270d2f69f8e74541662cb548473f9b0f62d7fdb0。Git 树 0c5685fd6dfaa937084b4925a460016e5919d0f1，无 vendor 改动。

旧 [Studio](reports/opendcc-phase0/platform/bridge/events.jsonl) 从 .lab/studio-deps/prefix/lib/python 加载 24.05，旧 [Python](reports/opendcc-phase0/abi.log) 从 .lab/install/usd-96c1989-gcc12-py312/lib/python3.12/site-packages 加载 26.11。已有打开、桥接、单物体平移与重载，新版补充同构建验证、视口拾取、手柄编辑及重定位。旧安装和 DC-00 冻结输入保留。

|项目|实际版本和路径|
|---|---|
|OpenUSD|[v26.11.1](https://github.com/PixarAnimationStudios/OpenUSD/releases/tag/v26.11.1)，提交 96c1989167d2aaab5bd34627f32a321a6b79866b，[tag](reports/phase-0-1/tag.log)与[归档比对](reports/phase-0-1/source.log)覆盖 13,038 个文件|
|SDK|[usd-v26.11.1-7581aa85e3918720](reports/phase-0-1/usd-sdk-manifest.json)，.lab/u/build-usd → .lab/u/sdk，2,545 个文件。宏 2611 与 (0,26,11) 对应，补丁号另核对源码|
|原生工具|Clang 14.0.0，C++17，libstdc++ ABI 1，CMake 3.31.10，Ninja 1.13.2，Release -O0，共享库。TBB 2021.12.0，OpenSubdiv 3.6.1，内置 pxr Boost.Python|
|C++|.lab/u/build-probe → .lab/u/bin/usd-probe，maps 为 .lab/u/sdk/lib/libusd_usd.so 和 libtbb.so.12.12|
|Worker|.lab/u/worker/bin/python，CPython 3.10.12，cpython-310-x86_64-linux-gnu。pxr 在 .lab/u/sdk/lib/python3.10/site-packages，绑定 pxr/Usd/_usd.so。书桌生成和校验复用此入口|
|Studio|.lab/u/build-host → .lab/u/host/bin/dcc_base.bin，每次复制可执行文件到独立运行目录。libpython3.10.so.1.0 和 Qt 5.15.3 位于 .lab/u/host/lib，同一 sdk 下的 pxr、libusd 和 plugin/usd/hdStorm.so。PySide2/Shiboken2 5.15.2，Qt.py 2.0.5，pybind11 3.0.1|
|无 USD 的进程|受管 Python 3.12.12 分别导入 Strands 1.70.0 与 OpenHands SDK/Tools 1.73.1。通过 Gateway 使用 USD，无独立 usd-core 产品依赖。renderer-worker 预留|

[构建与 ABI](reports/phase-0-1/build.log) · [uv 和实际导入](reports/phase-0-1/runtime.log) · [SDK 合同及升级回退](docs/architecture/UNIFIED_OPENUSD_SDK.md)。旧环境只作为测试驱动、历史实验和工具来源。真实 Agent import 与 pip check 已运行，未调用模型。

## 迁移工作量与风险

本次复用依赖缓存，SDK 和宿主各经历三轮构建尝试，包含增量修复。完整日志在 .lab/u/usd{1,2,3}.log 和 host{1,2,3}.log。首轮 SDK Ninja 计划 4,540 步，宿主 428 步。宿主 overlay 修改临时副本中 15 个文件。[失败摘录](reports/phase-0-1/failures.log)、[源码变更](scripts/unified/studio.patch)、[迁移表](docs/architecture/OPENDCC_USD_26_11_MIGRATION.md)、[实验笔记](docs/learning_notes/opendcc-phase-0-1.md)。

|问题|处理|验证|
|---|---|---|
|旧前缀搜索及绑定混用|显式 CMake 变量、独立前缀、SDK 校验、Python 隔离|错误 ID、版本、ABI、缺失插件和错误 CMake 路径均拒绝|
|Clang 14 捕获限制，OpenSubdiv 头库错配|VFS 替换局部引用，纠正搜索顺序并重编 5 个对象|符号为 3.6.1，UsdImagingGL 加载成功|
|旧 Hydra 声明、Qt emit、Shiboken|删除未用 drawTarget 头，显式传渲染器 schema，先解析 TBB 头|宿主编译安装和实际交互通过|
|单一进程可能同时加载两个 TBB SONAME|OpenUSD 用 .12，Jammy Embree 仍需 .2，链接器给出冲突警告|有实际映射和重复启动证据，未证明长期并行稳定性|
|发行副本有绝对 RUNPATH，间接引用本机 CUDA 路径|仅调整 staging 中 103 个 ELF，记录原摘要，携带 Jammy OpenCL ICD loader|静态扫描和解包运行分开验证|

保留身份检查、受控启动和交互测试。工具链和 renderer API 补丁需在升级时逐条复核。未重写旧 delegate，未更改上游 pin。可选插件、旧 crate 和回退范围见上方迁移表与 SDK 合同。

## 真实编辑证据

[工作层及原件](reports/phase-0-1/fixture/)由单物体用例扩展。Z-up、每单位 1 米、24 fps、11 个 Prim，Tile 为 2×1 米四边形，weight 0.25，绑定 Blue，另有 Marker Cube、顶视相机和灯。只读 fixture.usda SHA256 为 f016da75e27f5da865246a6ba2d82fdb41a3b27d9cd3fe8c63390d5295b4e8d7，全程一致。顺序交接工作层，每次独立打开，未共享内存对象。

|保存点|Tile X，米|Marker XYZ，米|
|---|---:|---|
|Python initial.usda|0|(1.5, 0, 0)|
|C++ cpp-edit.usda|−0.5|(1.5, 0, 0)|
|Studio studio-edit.usda|−0.05785638280661737|(1.5, 0, 0)|
|Gateway work.usda 与 Studio 重载|−0.05785638280661737|(1.5, 0.65, 0)|

[操作日志](reports/phase-0-1/slice3.log)记录实际 opendcc.cmds.move、Undo、Redo 和存盘。[UI 线程事件](reports/phase-0-1/studio/events.jsonl)记录独立 Worker 回读、面板请求、重载和二次拾取。拖动按屏幕像素执行，窗口尺寸会改变世界位移，验证目标是实际 X 改变、其他轴和非目标值不变及重开一致。

NVIDIA GeForce RTX 3080 Laptop GPU，OpenGL 4.6.0，驱动 580.196.07。顶视相机下切换 Enable Scene Materials，取样由红 (255,108,108) 变蓝 (120,198,238)。实际 HdStormRendererPlugin 拾取返回 Tile 和 Marker，direct=0、terminal=1，末端 primType 为 mesh。默认链经旧 delegate 适配到 Scene Index，无 fallback 环境开关。独立 HydraOps 直接输入未测。已检查以下截图。

[显示色](reports/phase-0-1/studio/display-color.png) · [启用材质](reports/phase-0-1/studio/before.png) · [移动手柄](reports/phase-0-1/studio/selected.png) · [保存后](reports/phase-0-1/studio/studio-edit.png) · [重载后](reports/phase-0-1/studio/after.png) · [Studio](reports/phase-0-1/studio/window.png) · [面板](reports/phase-0-1/studio/panel.png)

## 测试发行

最终输出位于 `.lab/u/release.NSgFYGr8/`。内测安装目录为 stage，文件有效载荷含清单 1,556,341,062 字节。顶层 manifest.json 记录 5,029 个文件，另有其自身。检查 [CPack 记录](reports/phase-0-1/package2.log)、[DEB 元数据](reports/phase-0-1/metadata.txt)、[摘要](reports/phase-0-1/SHA256SUMS) 和[依赖与运行后验证](reports/phase-0-1/distribution.log)。完整包清单为输出目录下 contents.txt。Hitchcock 包版本 0.1.0，Debian 包名 hitchcock-studio-test，amd64，目标 /opt/hitchcock-test。发行包只含 DCC 功能，不含构建环境、Agent 或模型。

初版 release.DYexHeDI 的 TGZ 与 staging 能运行，但 [DEB 首测](reports/phase-0-1/first/deb-first.jsonl)在大视口拖到了自由移动区域，发现非零 Z，未保存。保留旧结果，不作为交付包。修正手柄取点后在 2466×1207 [重新测试](reports/phase-0-1/slice4.log)，X 变为 −0.3175745502663362，Y、Z 均为 0，重新生成两种格式。

安装副本只保留相对运行路径。源码文件名仍可能作为编译期诊断字符串出现在日志，加载路径以进程 maps 为准。运行需要 X11/GLX、驱动及声明的系统包。动态扫描列出 279 个系统库，DEB 声明 243 个包，包含本机特定的传递依赖。许可证与 NOTICE 见 stage/licenses 和 stage/sdk。临时新 HOME 产生首次设置文件提示，Qt 多媒体服务不可用，本次不涉及媒体播放。未安装到系统，没有执行维护脚本。

|packages 下的文件|字节|SHA256|
|---|---:|---|
|hitchcock-0.1.0-linux-amd64.tar.gz|356332334|435b2a590d421999d40e9e7faf9a9716bdc8a0238c3960ea073923f03f68179c|
|hitchcock-0.1.0-linux-amd64.deb|356318012|e556477b9c42dc94ad1bb77c27b4891369bcf8d3390a493da9c999405075a350|

stage/manifest.json 的 SHA256 为 58e1984e2d3cf01ea6ccb7608217e5bac0227f3fdbb2a45ef1d574ab4e4bafb0。校验步骤清空开发期环境变量，独立设置任务目录、HOME、显示和授权文件。分别记录 [staging](reports/phase-0-1/stage-smoke.log)、[TGZ 解包](reports/phase-0-1/tgz-smoke.log) 与 [DEB 解包](reports/phase-0-1/deb-smoke.log)。

运行后复核三处各 5,030 个文件，含清单，字节数及哈希一致。已检查 [stage](reports/phase-0-1/stage-after.png)、[TGZ](reports/phase-0-1/tgz-after.png)、[DEB](reports/phase-0-1/deb-after.png) 的重载画面。两处解包的实际映射和最终位置见 [TGZ 事件](reports/phase-0-1/tgz.jsonl)与 [DEB 事件](reports/phase-0-1/deb.jsonl)。

## U01–U11

从仓库根执行。[完整命令、前置条件和平台差异](docs/architecture/BUILD_AND_DISTRIBUTION.md)。表中 `u=scripts/unified`，`r=.lab/u/release.NSgFYGr8`，列出修复后的退出码。各轮失败另保留，非法请求预期返回 1。

|Gate|命令|退出码|结论及证据|
|---|---|---|---|
|U01 基线|.venv/bin/python scripts/opendcc/verify-native.py|0|PASS · [来源核验](reports/phase-0-1/runtime.log)及[Git 树](reports/phase-0-1/build.log)|
|U02 目标|.venv/bin/python scripts/unified/verify-source.py|0|PASS · [tag](reports/phase-0-1/tag.log)、[源码](reports/phase-0-1/source.log)|
|U03 SDK|bash $u/usd.sh 和 bash $u/probe.sh，随后运行 U06|0、0|PASS · [安装](reports/phase-0-1/build.log)、[CMake targets](reports/phase-0-1/probe1.log)和双语言运行|
|U04 宿主|bash $u/host.sh|0|PASS · [编译安装](reports/phase-0-1/build.log)、[进程映射](reports/phase-0-1/replay/libs.log)|
|U05 Python|bash $u/sync.sh 和 bash scripts/opendcc/probe.sh|0、0|PASS · [离线 uv sync 后导入、路径和 SOABI](reports/phase-0-1/runtime.log)|
|U06 互操作|bash $u/slice.sh headless|0|PASS · [独立创建、交叉读写](reports/phase-0-1/headless2.log)，负例见 U11|
|U07 编辑|bash scripts/opendcc/gui-test.sh 和 bash $u/slice.sh|0、0|PASS · [原宿主及桥接](reports/phase-0-1/gui1.log)、[新场景](reports/phase-0-1/slice4.log)|
|U08 视口|bash $u/slice.sh|0|PASS · [拾取与末端索引](reports/phase-0-1/slice3.log)、[材质和移动](reports/phase-0-1/studio/events.jsonl)。限定默认适配链|
|U09 staging|bash $u/relocate.sh $r stage|0|PASS · [独立 HOME](reports/phase-0-1/stage2.log)、[实际路径](reports/phase-0-1/stage.jsonl)|
|U10 测试包|bash $u/package.sh，bash $u/relocate.sh $r tgz 和 deb，.venv/bin/python $u/audit.py $r|0、0、0、0|PASS · [TGZ](reports/phase-0-1/tgz2.log)、[DEB](reports/phase-0-1/deb2.log)、[事后复核](reports/phase-0-1/distribution.log)|
|U11 回归|bash environments/core.sh python -B -m pytest -q -p no:cacheprovider，.venv/bin/python scripts/opendcc/replay.py .lab/u/replay2|0、0|PASS · [130 项](reports/phase-0-1/tests2.log)、[两次 usdchecker、Storm 渲染及冲突](reports/phase-0-1/replay2.log)、[前](reports/phase-0-1/replay/before.png)与[后](reports/phase-0-1/replay/after.png)。重放需新的空输出路径|

## 验收边界

主线为本专项 Linux 本机 PASS。Cycles NOT_RUN，OpenExec NOT_RUN。系统级安装卸载、完全干净机、跨发行版、Windows/macOS、商业签名与分发、复杂拓扑、软选择、直接 HydraOps 和模型端到端均 SKIPPED，未作为本阶段已通过能力。建议先补齐原 Phase 0 的 G0 资料并评审依赖清单及双 TBB 风险。等待用户验收和明确授权后再启动 Phase 1。
