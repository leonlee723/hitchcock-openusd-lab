# Hitchcock OpenUSD 专项 Phase 0.2 验收报告

2026-12-24，Ubuntu 22.04 amd64 内测。工程根目录为 `/home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab`，下文命令均在此执行。证据位于 [phase-0-2](phase-0-2/)，大型构建缓存留在本机。

**原生主线 PASS，H00–H11 均有本机证据。** 当前验收范围是 Linux Qt 6 Studio、DCC Worker、C++ 与 Storm 的程序化编辑闭环及本机解包。Cycles 为 NOT_RUN，OpenExec 为 NOT_RUN。未启动 Phase 1。

## 1　冻结和回退

在 integration/opendcc-phase0 上先核对 Git、工作树、来源、既有报告和本机产物。原 index 为空。按任务白名单提交了上轮工程、入口与锁、Studio 适配、测试及其必要输入、文档和轻量证据，含测试依赖的项目相对路径 VS Code 设置。共 248 文件，新增 18,472 行，删除 21 行。排除先前未完成的 AGENT_HARNESS、ARCHITECTURE、COMMUNICATION_PROTOCOL、INTEGRATION_GUIDE、ROADMAP 编辑，v0.3 附加笔记与报告、其他 desk/agents 实验、prompts、虚拟环境及本机构建。未清理用户工作树。

* 提交 `6ddc3d0f1f83b413f278631f11d4713b21084929`。随后创建的本地 annotated tag `phase-0.1` 对象为 `9aff9c661837c59f4f7b015a0ab94c0b87f7afeb`，解引用等于该提交。未签名，未推送，未创建 0.2 提交或标签。[冻结时清单](phase-0-2/freeze.log)与[复核](phase-0-2/baseline.log)。
* 保留 `.lab/u/sdk`、`.lab/u/host` 与 `.lab/u/release.NSgFYGr8`。旧 SDK manifest SHA256 为 `ac471b75b88425e247ad9b2bd209452ba2c4df924bf8a319337aedb5325142b8`。旧 TGZ 为 `435b2a590d421999d40e9e7faf9a9716bdc8a0238c3960ea073923f03f68179c`，DEB 为 `e556477b9c42dc94ad1bb77c27b4891369bcf8d3390a493da9c999405075a350`。均由旧 SHA256SUMS 复核。切换前重放了[原生闭环](phase-0-2/old.log)和[进程事件](phase-0-2/old.jsonl)。
* 回退时在独立目录检出该标签，配合旧版完整前缀，或使用旧包独立解包目录，新建 HOME 和任务路径。基准从旧 stage 实际启动；未执行系统级降级、替换当前工作区或混用库。旧双 TBB 风险仍然存在。

## 2　ABI 与依赖来源

|范围|0.1|0.2|
|---|---|---|
|OpenUSD|v26.11.1，96c1989167d2aaab5bd34627f32a321a6b79866b|原 pin，PXR_VERSION 2611，Usd.GetVersion 为 0.26.11|
|OpenDCC|opendccplatform/OpenDCC dev，270d2f69f8e74541662cb548473f9b0f62d7fdb0|同一 subtree，tree 0c5685fd6dfaa937084b4925a460016e5919d0f1|
|SDK 配置|usd-v26.11.1-7581aa85e3918720|usd-v26.11.1-ec284aa60e6c60ce，开发前缀 .lab/h/sdk|
|原生 CPython|3.10.12，cpython-310-x86_64-linux-gnu|3.12.16，cpython-312-x86_64-linux-gnu，libpython3.12.so.1.0|
|Qt / PySide / Shiboken|5.15.3 / 5.15.2 / 5.15.2|均为 6.8.3，Qt.py 2.0.5，ADS 4.3.1，QPA xcb 395264 即 0x60800|
|并行与几何|oneTBB 2021.12.0 外加旧 ABI，Embree 3.12.2|oneTBB 2021.12.0，接口 12120，Embree 3.13.5 AVX2，OpenSubdiv 3.6.1|
|图像|Jammy OIIO 2.2.18|2.2.18.0+dfsg 重新构建 ImageBuf 依赖，保留 OCIO 1.1.1、OpenEXR/IlmBase 2.5.7|
|工具链|Clang 14.0.0，Release -O0|Clang 14.0.0，C++17，libstdc++ ABI 1，CMake 3.31.10，Ninja 1.13.2，Release 优化|

按 [Python 维护状态](https://devguide.python.org/versions/)及 uv 0.13.15 可安装的 3.12 补丁选定 3.12.16。解释器自身由 Clang 23.1.3 构建。编译头和共享库取自同一安装，使用链接该库的 Py_BytesMain 入口消除嵌入差异。pxr 使用内置 Boost.Python。Qt 选 [6.8 Linux](https://doc.qt.io/qt-6.8/linux.html) gcc_64 与 [Shiboken 同版工具](https://doc.qt.io/qtforpython-6.8/shiboken6/gettingstarted.html)，以可得的 OSS 二进制和实测兼容性为依据，不承诺商业 LTS 补丁覆盖。七组 Qt 库在 SDK 和 PySide wheel 的哈希逐对相同，[对照](phase-0-2/qt-hashes.log)。构建脚本使用 [原生锁](../runtimes/native-deps.lock.yaml)、[归档摘要](../runtimes/qt6.sha256)、[wheel 锁](../runtimes/studio-qt6.lock)、[进程合同](../runtimes/runtime_manifest.yaml)，Agent 仍在独立 3.12.12 环境。

[旧 ELF](phase-0-2/old-edges.json)与[新 ELF](phase-0-2/elf-edges.json)逐文件列出 NEEDED、SONAME、GNU Build ID 和搜索路径，空数组表示该字段未声明。新 stage 共 333 个 ELF，宿主 ID 为 e4da78c957f9096cd3836db14d24a28df017ce7f，hdStorm 为 8b918ffdd4e61de15c9227db08ce6aaeb637b108。开发时 env -i 注入 SDK、host/lib、host/plugin、绑定目录、独立 extra/image、Qt、Python，最后才到 Jammy 补充库。包内仅保留相对 RPATH 和批准目录。PySide 的 DT_RPATH 能优先找到自己的 Qt，因此开发和发行均使用排除 wheel Qt 的运行模块清单。最终由[真实映射](phase-0-2/studio.jsonl)核对，不能以 ldd 替代。安装前缀按版本整体切换。[输入与哈希](phase-0-2/inputs.log)、[头文件扫描](phase-0-2/headers.log)、[编译命令示例](phase-0-2/compiler.json)。

## 3　TBB 与持续运行

[旧链路](phase-0-2/old-tbb.log)有三个入口。dcc_base 和 libopendcc_core 直接依赖 Jammy Embree → libtbb.so.2；它们还依赖 OIIO → OpenCV core、OpenVDB 8.1 → 同一旧库。USD、Hydra 和 Storm 已经需要 libtbb.so.12。仅替换 Embree 后链接器仍告警，装配程序也[拒绝了旧库](phase-0-2/assemble1.log)。

保留 Embree 调用，重编并链接 SDK 的 TBB::tbb。按 OpenDCC texture_plugin.cpp 需要保留 ImageBuf、cut、resample 和 get_pixels；重编 OIIO 关闭 OpenCV、OpenVDB、TBB，不装格式插件。当前案例不验证视频、VDB 或任意外部纹理解码。最终宿主与 hdStorm 均解析至 SDK libtbb.so.12，原警告消失。libtbbmalloc.so.2 是同版分配器的独立 SONAME，和旧调度库 libtbb.so.2 有区别。没有重命名、伪造 SONAME 或预加载替换。

[压力程序](../scripts/unified/probe/stress.cpp)以 oneTBB 限制并行度为 4，每轮 8 个隔离任务。每次写 48×48 网格 USDC，分层引用与变换后导出 USDA，重开验证点和矩阵，HdMeshUtil 得到 4,608 个三角形，Embree 构建场景并检查 48 条射线的命中和距离。初次精确比较遇到 1.999999881，改为绝对误差小于 1e-6，命中 ID 不放宽。[原始失败](phase-0-2/ray.log)。临时目录复用各槽位文件，计时基于真实工作。另测 SdfPrimSpecHandle 跨越层销毁后变为 dormant。

第一轮 [1,200 秒记录](phase-0-2/stress3.log)退出 0，1,027,392 次，RSS 从 54,052 到 578,792 KiB，判为内存回归。去掉射线和改用磁盘层后仍增长。独立诊断二进制使用 google-perftools 2.9.1 堆采样，[分配栈](phase-0-2/heaps.log)集中于 Sdf_IdRegistryImpl::Identify。锁定源码在低于清理阈值时保留零引用对象，析构时仅解除关联。对照现有回收分支，用[独立 VFS 修补](../scripts/unified/sdf-identity.cmake)在持锁析构时删除零引用项，存活句柄仍走 _Forget。未改源归档。先做[90 秒隔离对照](phase-0-2/iddiagnose.log)，再将补丁哈希纳入最终 SDK，重新链接并验收。[诊断方法与限制](../docs/learning_notes/phase-0-2-native.md)。

最终[同负载 1,200 秒](phase-0-2/stress5.log)完成 2,058,640 次，4 个线程，退出 0，无崩溃或断言失败。RSS 在 60 秒为 60,812 KiB，720 秒为 61,608 KiB，结束为 61,708 KiB，峰值 63,004 KiB。未再观察到持续线性增长。两次运行的并发编译负载不同，循环数不用于计算加速比。三份发行副本各另跑 240 次。只能说明当前独立层、时长和负载下的表现，不能保证任意共享写入或无限期运行。

## 4　Qt 迁移与优化修复

[构建与失败摘要](phase-0-2/build.log)，原始日志在 `.lab/h/*.log`。按 CODING_LAB 归类，依赖、类型表和 ABI 归 E02，坐标换算归 E05，直接实例化 gprim 的显示问题归 E09，浮点断言、优化崩溃与持续内存增长归 E11。首轮因未提供 Jinja2 未安装 usdGenSchema，锁定后重配。随后 Gf 导入在 wrapMath → _Py_Dealloc 崩溃。[栈](phase-0-2/gdb.log)和[最小对照](phase-0-2/keywords4.log)显示相同 -O2 的默认参数表达式开启严格别名时退出 139，关闭时退出 0。全量重编，未以 -O0 绕过；当前证据不足以单独认定编译器缺陷。

|原 overlay 位置|保留、移除或新增原因|
|---|---|
|Packages.cmake|保留 USD 依赖裁剪和线程目标，改用显式 TBB、Embree、Qt6、ADS 和 wheel imported targets，禁用 PySide2 搜索|
|InstallDependencies.cmake、FindPxrUSD.cmake|保留 SDK 路径与清单检查，Unix 依赖收集改由外层装配器统一负责|
|dcc_base/main.cpp|保留关闭命令服务，新增编译期和运行期 Qt 记录|
|opendcc/CMakeLists、app/CMakeLists|保留最小 display_driver_api 与链接，Render View 不启用|
|viewport_color_correction.cpp|保留 OCIO 1.x 分支|
|viewport_engine_proxy.cpp、viewport_hydra_engine.cpp/.h|保留 26.11 renderer 参数、旧头移除、默认拾取和 terminal Scene Index 追踪|
|wrap_dnd_callback.cpp|保留 pybind11 3 trampoline 生命周期适配|
|viewport/bind/viewport.h、usd_layers.h、usd_outliner.h、usd_layers.xml|上游 Qt6 和生成器路径已处理头顺序、容器及 MIME 规则，移除四个旧修补|
|新增 dcc_base/CMakeLists、ui/wrap_shiboken.cpp|libpython 优先于 Shiboken，避免[静态方法符号冲突](phase-0-2/gdbhost2.log)。按 6.8 头使用 TypeInitStruct 和 TypeStructs，未强转指针|

原 15 文件保留或调整 11 个，新增 2 个，最终 [13 文件 overlay](../scripts/unified/studio.patch)。继续使用上游 Qt6 模块拆分、类型 XML 与条件分支。Shiboken 自带 LLVM 18 解析器读取 14 的 intrinsics 报错，仅为生成器单独提取 18.1.3 头，[重测](phase-0-2/bindcheck.log)。QtOpenGLWidgets、QMouseEvent、PySide6、Shiboken6 探针和面板调整位于项目侧。Qt 5、Python 3.10 和旧 TBB 仅供历史缓存、基线及负例，未进入新产品加载图。

旧版 usd.sh 和 host.sh 显式覆盖 CMAKE_CXX_FLAGS_RELEASE 以降低编译开销。新建 .lab/h 下的构建和安装目录。审查 compile_commands.json、.ninja_log 和对象文件，实际 USD 2,032 项 -O2、89 项 -O3，宿主 351 项和探针 2 项 -O2，Embree 169、ADS 25、OIIO 67 项 -O3。OIIO 编译库子集，生成数据库另有未编目标。全部检查 NDEBUG，未发现 -O0。SDK/宿主/探针均加 -fno-strict-aliasing，复用 GCC 12 Release 的 oneTBB 与 OpenSubdiv。

## 5　Storm 与编辑闭环

[完整日志](phase-0-2/slice7.log)、[事件和加载路径](phase-0-2/studio.jsonl)、[视口序列](phase-0-2/sequence.jpg)、[面板](phase-0-2/panel.png)。Worker 在独立任务写入，C++ 重开并把 Tile X 从 0 调至 -0.5，Python 再次验证。Studio 使用 NVIDIA RTX 3080 Laptop GPU，OpenGL 4.6.0 NVIDIA 580.196.07，映射 hdStorm 与 hgiGL。拾取返回 HdStormRendererPlugin、direct=0、terminal=1，Tile、Marker 为 mesh。属于默认 legacy delegate → Scene Index 适配，未设置强制回退，未验证原生 Hydra 2 或 HydraOps。

相机 /World/Cameras/Top。首轮在 125% 缩放下直接传入设备像素，选中后[未产生位移](phase-0-2/drag-failed.jsonl)。修复后投影和 picking 用物理像素，鼠标除以设备像素比后送入控件。开发视口 2518×1159，颜色由 (255,108,108) 变为 (121,199,239)，确认 UsdPreviewSurface 绑定与实际蓝色画面。选中、手柄拖动、撤销和重做比较整个工作层文本，X 到 -0.30985535，Y/Z 未改，非目标 Marker 不变。保存后独立 Worker 查看，Gateway 修改 Marker 到 (1.5,0.65,0)，Studio 重载并再次拾取。原 fixture SHA256 全程为 `f016da75e27f5da865246a6ba2d82fdb41a3b27d9cd3fe8c63390d5295b4e8d7`。发行副本因视口不同位移幅度不同。只覆盖本机实际 DPI。QTimer 在 GUI 线程驱动，面板用 QProcess。已检查[旧面板](phase-0-2/gui2.log)及[回放画面](phase-0-2/replay.jpg)。

## 6　性能

[完整数值](phase-0-2/comparison.json)、[原始日志](phase-0-2/benchmark/)、[退出码与场景哈希复核](phase-0-2/compare1.log)、[帧对照](phase-0-2/viewport.jpg)、[机器与显示](phase-0-2/hardware.log)。11 代 i7-11800H、约 62.6 GiB 内存、RTX 3080 Laptop 16 GiB。X11 桌面 8320×2160，多屏 165/60/60 Hz。结束编译和两轮压力测试后串行执行，工作线程限制 4。运行目录 `.lab/h/comparison.yWO4OiuH`。各组首个样本独列，随后 5 次热测，表中单位 ms。未清理系统缓存。首次加载包含同进程生成 fixture 的缓存影响，不能等同冷盘。

沿用专项 Z-up 的程序化测试坐标，非主线资产规范变更。把 Mesh 放到引用的 Xform 下，解决直接实例化 gprim 的 Storm 警告。每组一份源网格，一半实例、一半可独立编辑的引用。下表 Prim 数为 Traverse 默认结果，展开的几何数包括实例代理，不等于实际分配量。

|阵列|Prim|Mesh / 实例|点 / 三角形|网格层 / 场景层 / 编辑结果字节|
|---|---:|---:|---:|---:|
|16×16|386|256 / 128|73,984 / 131,072|4,512 / 12,206 / 6,152|
|40×40|2,402|1,600 / 800|1,742,400 / 3,276,800|14,120 / 71,670 / 31,669|

|安装及阵列|首次打开|热打开|批量编辑|导出|重开|逐对象检查|组合包围盒|
|---|---:|---:|---:|---:|---:|---:|---:|
|0.1 · 16|46.43|43.79|161.11|47.39|47.04|86.85|67.44|
|0.1 · 40|250.70|241.44|944.19|275.96|247.41|571.19|413.84|
|0.2 · 16|2.58|2.75|5.77|2.78|2.71|6.69|1.91|
|0.2 · 40|12.81|11.90|34.98|14.04|11.65|44.78|11.40|

写入所有放置变换与非实例网格显示色。USDC 重开后检查组合错误、变换、显示色、顶点、索引数量及非空边界。两档合计进程时间 30.63 → 1.85 秒，峰值 292,712 → 123,328 KiB。新版另跑 6 次 C++ 原生几何与层组合，每次 240 个任务，热态中位 137.68 ms，范围 134.53–141.31 ms，进程峰值最高 56,720 KiB。旧安装没有同一压力程序。开发 Worker 30 次启动、真实 probe 与关闭全部成功，中位 387.15 ms，包含同期测试负载。

|视口及阵列|首个蓝色网格可见|相机最小 / 中位 / 最大|变换最小 / 中位 / 最大|总秒 / 峰值 KiB|
|---|---:|---:|---:|---:|
|0.1 · 16|4701|413.89 / 1009.31 / 1011.20|1008.91 / 1009.63 / 1009.73|25.86 / 923372|
|0.2 · 16|2418|3.15 / 3.37 / 3.62|2.30 / 2.39 / 3.49|5.94 / 545688|
|0.1 · 40|6304|889.74 / 1028.78 / 1030.01|1028.71 / 1029.84 / 1030.67|28.04 / 940344|
|0.2 · 40|2530|6.53 / 7.19 / 7.26|11.73 / 25.24 / 27.57|9.92 / 576532|

两版打开同一输入，读后 SHA256 不变。固定 960×540 设备像素，Qt5 DPR 1、Qt6 DPR 1.25。两者均映射 hdStorm 和 hgiGL，帧上下文报告 NVIDIA，swapInterval 请求值 1，驱动实际同步与屏幕刷新限制未独立测量。首次时间从启动前到观察到足量蓝色像素，含加载、定时器和读回。相机 /World/Top 在会话层绕 Y 旋转、平移和调焦，再移动中央非实例物体。每次等事件循环产生不同的 framebuffer。已查看每组首帧、相机末帧、位移末帧，图中按小旧、小新、大旧、大新排列。

旧版更新延迟多集中于约 1 秒，存在明显调度等待，未分离窗口刷新、Qt 事件和绘制成本。新版大场景变换的波动高于相机更新。不能将端到端延迟倒数作为屏幕 FPS，也不能把变化单独归功于编译优化。未重复构建整套同依赖 -O0 对照；比较包含 Qt、Python、TBB、OIIO、宿主和 DPI 差异。未做 GPU 显存跟踪或生产场景外推。


## 7　Linux 内测发行

[装配记录](phase-0-2/package1.log)、[重定位](phase-0-2/relocate1.log)、[运行后审计](phase-0-2/audit1.log)、[三份画面](phase-0-2/packages.jpg)、[清单差异](phase-0-2/delta.json)。输出目录 `.lab/h/release.2EvId81w`。

|文件|字节|SHA256|
|---|---:|---|
|packages/hitchcock-0.2.0-linux-amd64.tar.gz|165517720|e71519eadcd92104be456fdf23a717d7a1cc70dfed85019201aa542acee01c49|
|packages/hitchcock-0.2.0-linux-amd64.deb|165553390|93af00fd8ff164028d1ee525dc2bdafc6f17085b56a26d971278e9137d9cc990|

stage/manifest.json 的 SHA256 为 `4677a6feb8ce996782e9ab7d316949dddd9bf1ce6b230d242080cf6391e9c885`。初装配 NumPy 私有 libquadmath 未解析，补齐 numpy.libs 搜索路径。首次临时目录未提供多媒体后端，正式包收集 Qt 自带 FFmpeg 插件。108 项 RPATH 调整仅作用于副本。清单从 5,029 项变为 5,277 项，删除 1,073、新增 1,321、同路径改变 811。系统库从 279 到 91，Debian 依赖从 243 到 80，主要是去除 OIIO 可选依赖的结果，未作系统包精简专项。

三份安装使用各自 HOME 和数据目录、清空继承环境，启动前后校验，每份含 manifest 共 5,278 文件、608,951,191 字节。详见 [stage](phase-0-2/stage.jsonl)、[TGZ](phase-0-2/tgz.jsonl)、[DEB](phase-0-2/deb.jsonl)。保留首次空配置警告、PulseAudio 连接失败和构建警告。未验收音视频功能、系统安装卸载、干净机、其他平台、签名、在线升级或商业再分发。包内 144 份许可相关文件仍需逐项复核，尤其 Qt、FFmpeg、第三方传递库和源码提供义务。来源与限制见[原生运行时说明](../docs/architecture/NATIVE_RUNTIME_MODERNIZATION.md)。

## 8　验收表

命令从仓库根执行。下表 U 表示 `bash scripts/unified/` 后直接拼接脚本名，P 表示 `.venv/bin/python`。R 表示上述发行目录。完整命令见[构建步骤](../docs/architecture/BUILD_AND_DISTRIBUTION.md)。通过行记录最终退出码，前述失败仍留档。

|Gate|判定|命令与退出码|主要证据|
|---|---|---|---|
|H00|PASS|git commit、git tag -a phase-0.1、git rev-parse、sha256sum -c，0|[冻结](phase-0-2/baseline.log)|
|H01|PASS|P scripts/opendcc/verify-native.py，P scripts/unified/native_audit.py R/stage，0|[依赖](phase-0-2/elf-edges.json)|
|H02|PASS|U embree.sh、oiio.sh、stress.sh 0、stress.sh 1200，0|[压力](phase-0-2/stress5.log)|
|H03|PASS|U usd.sh、probe.sh、worker.sh probe、slice.sh headless，0|[跨语言](phase-0-2/slice6.log)|
|H04|PASS|U ads.sh、host.sh，bash scripts/opendcc/gui-test.sh，0|[Qt 运行身份](phase-0-2/studio.jsonl)|
|H05|PASS|P scripts/unified/native_audit.py，0|[实际编译](phase-0-2/compiler.json)|
|H06|PASS|U slice.sh，0|[拖动与重载](phase-0-2/slice7.log)|
|H07|PASS|U slice.sh、viewport.sh，0|[视口](phase-0-2/sequence.jpg)|
|H08|PASS|U compare.sh .lab/u/release.NSgFYGr8/stage R/stage，0|[性能](phase-0-2/comparison.json)|
|H09|PASS|U sync.sh，bash scripts/opendcc/probe.sh，P scripts/unified/lifecycle.py，0|[真实导入与锁](phase-0-2/agent2.log)，[生命周期](phase-0-2/lifecycle2.log)|
|H10|PASS|U package.sh、relocate.sh R，P scripts/unified/audit.py R，0|[审计](phase-0-2/audit1.log)|
|H11|PASS|bash environments/core.sh python -B -m pytest -q -p no:cacheprovider，P scripts/opendcc/replay.py .lab/h/replay2，0|[测试](phase-0-2/pytest3.log)，[Gateway](phase-0-2/replay2.log)|

原 130 项保留。原 DCC、desk、SDK 测试仅更新活动路径与错误 ABI 对照，使用系统 3.10 做拒绝样本。新增 20 项覆盖错误 ABI、错误 Qt/TBB/Embree/OIIO/Python/SDK 前缀、编译优化、原生并行与 ELF staging。首轮 147 通过、1 项缺 staging 跳过，后补 OIIO 检查并重跑。保留错误 ID、缺插件、错误 Prim、路径、冲突及只读保护。独立 Core/Strands 1.70.0 与 OpenHands SDK、Tools 1.73.1 分别完成 48、178 包离线检查和导入。运行工具合同、错误和超时回归，未使用真实模型或 API 密钥。模型、付费服务与云端评测均未运行。

## 9　升级与后续

维护成本集中在整套重编、原生依赖传递、Shiboken 版本、符号解析与屏幕缩放。保留 opendcc-upstream → dev 的既有 Git 链路，按已批准的升级流程评审 subtree SHA。建议向上游独立提交 Sdf 生命周期复现、Shiboken 类型表和高 DPI 用例，未对外发送。更换编译器、Qt/Python、TBB 或上游 pin 时用全新前缀重建并复跑 H01–H11，逐个尝试移除补丁。单机成功不保证其他驱动、长期并行或完全离线冷启动。系统缓存、旧 Jammy 提取树和未从空机复建是主要复现边界。

Phase 1 需用户验收本报告后再启动。建议先做 SDK Foundation 的组件身份、书写权限、资产引用和回归夹具，再为 Old Sofa 建立参数、部件、材质与镜头验收计划。本次未开始这两项。
