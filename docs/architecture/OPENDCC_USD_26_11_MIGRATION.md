# OpenDCC 到 OpenUSD 26.11 的迁移

继续使用 [Phase 0 决策](ADR/0003-opendcc-platform.md)的 opendccplatform/dev 固定树。源码位置 third_party/opendcc，构建时从 Git 对象导出，应用[增量补丁](../../scripts/unified/studio.patch)。不在 subtree 内改代码。旧版 overlay 仅用于复查 24.05。实际测试和失败日志见[专项报告](../../PHASE_0_1_REPORT.md)。

|现象或约束|处理及维护边界|
|---|---|
|宿主原有 FindPxrUSD 可拾取不匹配的环境|显式提供头、库、配置和 schema 工具，核对安装清单、编译数据库和进程映射。安装依赖收集排除 SDK 库，独立打包|
|Clang 14 不能在 lambda 捕获该结构化绑定|仅对 sceneIndexPluginRegistry.cpp 用 [Clang VFS](../../scripts/unified/clang14.cmake) 映射等价的 first、second 引用。新版编译器应先尝试撤掉|
|OpenSubdiv 3.4.4 头与 3.6.1 库混用|CPATH 先指 SDK，系统提取头放 CPLUS_INCLUDE_PATH。检查 pxOsd 符号及真实 UsdImagingGL 导入|
|Qt emit 宏破坏 oneTBB profiling.h|opendcc_lib 和 C++ 消费方先包含 tbb/profiling.h，保留 Qt 信号语法|
|glf/drawTarget.h 已移除|删除未使用 include，保留原视口与拾取代码|
|HdRendererPluginRegistry 与 HdRendererPlugin 参数变化|向 GetDefaultPluginId、IsSupported 传带 GPU 标志的 HdRendererCreateArgsSchema。仍由注册表选择，未硬编码替代 renderer|
|通知、着色和绑定|沿用上游 RevokeAndWait。OCIO 分支按 OCIO 版本选，使用 Qt6 的上游条件分支和显式 Shiboken6 imported targets。OpenUSD 不链接系统 Boost.Python|
|旧 Python 代码依赖 file_digest|改为分块 SHA256，保持 Artifact 格式和旧任务语义|

## 视口路径的判定

Studio 使用自己的 ViewportHydraEngine，并未直接实例化 UsdImagingGL.Engine 作为视口。不能用后者枚举成功或 USD 版本推断前者的执行路径。查阅锁定源码 src/lib/opendcc/app/viewport/viewport_hydra_engine.cpp、viewport_usd_delegate.cpp 及 OpenUSD pxr/imaging/hd/renderIndex.cpp 的构造流程。常规输入是 ViewportUsdDelegate，HdRenderIndex 默认将传统 prim 送入 HdLegacyPrimSceneIndex、合并和过滤链、terminal scene index，再由 HdSceneIndexAdapterSceneDelegate 服务兼容接口。独立的 SceneIndexManager/HydraOps 是另一种直接接入方式。

在 GetPickingTasks 执行后，按返回的 objectId 对 GetTerminalSceneIndex() 调用 GetPrim，记录实际 renderer、direct、terminal、路径及类型。direct 表示 OpenDCC 的 use_hydra2() 选择，terminal 表示实际末端是否存在。只有结合像素、命中路径、实际变换和末端类型才能判定本次兼容链路。未设置 legacy fallback 开关。保留 Scene Index 扩展点，不据此声明纯原生 Hydra 2 改造完毕。

## 范围

沿用最小宿主，具体排除项见 [host.sh](../../scripts/unified/host.sh)。Arnold、Cycles、Bullet、动画及表达式、节点编辑、Render View、崩溃上传、UV、绘制、雕刻、实例工具、Bezier、协作包均不作本次验收。保留选择、移动、相机、基本着色、层和面板。复杂拓扑、软选择和独立 HydraOps 未覆盖。升级时先比较注册表、场景索引适配器和拾取输出，再评估迁移到直接 Scene Index。旧接口移除是持续风险。

## Phase 0.2 适配边界

继承上游 Qt 版本选择、OpenGLWidgets、SvgWidgets、容器 XML 生成和 Qt 6 事件分支。只允许 Qt6，使用 ADS 4.3.1；为 wheel 中的头、类型系统、生成器和动态库补充 [CMake 导入](../../scripts/unified/bindings.cmake)。移除 Qt 5 诊断与旧绑定专用改动。私有源码从固定 Git tree 导出，以零模糊匹配应用补丁。调整 Unix 安装收集边界，由外层 ELF 扫描负责依赖。每次升级需复查生成器参数、PySide ABI、拖放、鼠标坐标与 Storm picking。[兼容组](NATIVE_RUNTIME_MODERNIZATION.md)列出证据路径。
