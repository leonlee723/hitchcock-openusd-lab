# Phase 0.5 · 从 Stage 的参数请求值

源码根为 .lab/src/usd，v26.11.1，96c1989167d2aaab5bd34627f32a321a6b79866b。按版本阅读 [官方源码](https://github.com/PixarAnimationStudios/OpenUSD/tree/96c1989167d2aaab5bd34627f32a321a6b79866b/pxr/exec)，本机核验文件见 [source.sha256](../../reports/phase-0-5/source.sha256)。[重放](../../experiments/compute05/README.md) 和 [测量记录](../../reports/PHASE_0_5_REPORT.md) 将调用结果与构建/渲染状态分开。

## API 与证据矩阵

下列 exec 子路径均相对 pxr/exec。这里的公开仅指可从已安装头文件使用，不推断稳定 ABI。此锁定版没有用于本实验的 pxr.ExecUsd Python 接口。Python 仅读写普通 USD、驱动任务、独立算解析值及通过专用 ctypes 入口测同核复制。

|入口|范围|如何验证与限制|
|---|---|---|
|cmake/defaults/Options.cmake、pxr/exec/CMakeLists.txt|构建开关|常规配置默认 ON，正式锁明确 OFF。esf/esfUsd 表达场景输入，ef/vdf 为求值基础，exec/execUsd 为注册和 USD 入口。execGeom 和 execIr 提供既有计算。仅候选启用|
|execUsd/docs/overview.md、tutorial1ComputingValues.md、tutorial2DefiningComputations.md，extras/exec/examples|官方教学材料|用于定位 API，未把阅读例子计为通过。上游运行另取 execUsd/testenv 的七个 C++ 文件|
|execUsd/system.h、valueKey.h、request.h、cacheView.h|公开 C++|对象加 token 是请求键，输出按请求下标访问。BuildRequest 建立兴趣，显式 PrepareRequest 可提前准备；Compute 也会处理必要准备。请求可移动，按 IsValid 判断失效；系统持有 Stage。CacheView.Get 返回 VtValue，未求值索引可诊断并返回空|
|exec/registerSchema.h、computationBuilders.h、typeRegistry.h，vdf/context.h、readIterator.h|注册与取值|codeless singleApply API 提供属性，独立 library plugin 注册计算。按 schema identifier 声明，插件加载与 schema 注册回调和计算次数分别测。Tf/Plug 在进程内发现，未在原产品注册|
|execUsd/requestImpl.cpp、exec/requestImpl.cpp、vdf/scheduler.cpp，exec/systemDiagnostics.h|内部实现与诊断|Compile 在 _RequiresCompilation 判断之后才发 trace；有效 schedule 可跳过重排。仅用追踪、GraphNetwork 和真实回调观测。编译、调度、求值次数不能互相代替|
|pxr/usdImaging/usdExecImaging、usdImagingGL/engine.cpp|候选插件，部分私有实现|下述工厂只探测官方适配器。未开发自定义 scene index，原宿主仅重开标准文件|

## 实验要点

最小 C++ 用法节选，完整九键与通知见 [graph.cpp](../../experiments/compute05/graph.cpp)。先显式注册资源，加载插件，验证 schema 和参数，再请求。初始期望 /World/A 左下角 (-1,-0.5,0)。读取 Stage 上的 points 并不能得到请求输出。

```cpp
ExecUsdSystem system(stage);
std::vector<ExecUsdValueKey> keys;
keys.emplace_back(prim,TfToken("labPoints"));
auto request=system.BuildRequest(std::move(keys));
system.PrepareRequest(request);
{
    auto view=system.Compute(request);
    VtValue copied=view.Get(0);
}
```

- labPoints 用 width/height 生成四角。labBounds 逐点取 min/max。labWorld 仅给局部包围盒加 X 平移。labFar 依赖四角、int 数组和 level。Marker 单独求两倍权重。A/B 用内建 computePath 识别诊断槽，避免把 B 误计为 A。合法输入仅一个固定拓扑矩形，faceVertexCounts 与 opOrder 是固定前提，不支持运行中更换。无自动任意仿射、通用曲面、动态拓扑承诺。
- 预检遇 E02，computationBuilders.h 拒绝 VtArray 作为普通结果。对照 testExecUsdAttributeValueInput.cpp，USD 数组以 AttributeValue<int> 声明，通过 VdfReadIterator<int> 取元素。输出用 ExecTypeRegistry 显式登记 std::vector<GfVec3f> 与本地 Result。E01，GfVec3f 无可用 range begin，逐分量复制。Clang 还提示上游 CacheView 默认构造受 const span 限制，只用 Compute 返回的视图。
- 失效通知可以合并，已报告的区间须再次 Compute 才会续订兴趣。串行 owner 改 session layer，区分已存非依赖值、provider 撤销、ChangeTime。回调不编辑 Stage、不重入 Compute、不抛出跨边界异常。错误槽为非零时丢弃整帧，即使下游接到默认值也无发布路径。时间用 24 timeCodes/s，t1 与 t2 相差 1/24 秒。
- 对照包括 Python 解析边界、普通 C++ 同核逐字节和网格几何约束。输入是二进制精确的小整数与 1/4 倍数，四角、平移、权重、索引精确比较。OSD float32 解析极值给 1e-6 m 绝对容差，容纳数个单精度舍入单位。边界每一级将四角归一化距离缩减 4^-i，边中点从第二级起缩减。各面拆成两三角检正向面积、边界边数和 +Z 法线。共同算法可能共同出错，故保留独立约束。
- PXR_WORK_THREAD_LIMIT 见 pxr/base/work/threadLimits.cpp。设置 1 或 4 指定 Work 并行度，默认档移除变量。线程采样包含框架和辅助线程，不能当核心占用。CPU 时间按进程，采样峰值可能漏短暂线程。

## SceneIndex 缺口

pxr/usdImaging/usdImagingGL/engine.cpp 的 USDIMAGINGGL_ENGINE_ENABLE_EXEC_SCENE_INDEX 默认 false。_CreateExecSceneIndices 按 Plug 类型取工厂，启用时将 computed 分支优先合并。direct.cpp 独立按相同工厂入口取 index、SetStage、SetTime、ApplyPendingUpdates，读 HdXformSchema 和 HdPrimvarsSchema。它没有启动完整 GL 引擎。

usdExecImaging/CMakeLists.txt 要求 EXEC，plugInfo.json 描述 UsdExecImaging_StageSceneIndex。stageSceneIndex.cpp、request.cpp、computedDataSource.h 将已声明计算暴露给 Hydra。adapterRegistry.cpp 只选择 geomXformablePrimAdapter 或 irXformablePrimAdapter，前者的 USDEXECIMAGING_ENABLE_USDGEOM_XFORMABLE_ADAPTER 默认启用，依赖 xformOp:transform，不能推广到任意 xformOpOrder。只实际测了 Geom 分支。没有为 labFar 注册 points 数据源的通用入口。若将来需要，最小增量应让适配器绑定计算键，将拷贝结果转换为 primvars:points 和相配的 topology/extent，映射 dirty locator 与时间采样，验证先后次序、Storm 帧和 host ABI，再讨论启用。

### 候选构建的实际阻塞与修复

E02。前述 Clang 默认构造警告在编译 exec/requestImpl.cpp:518、540 时升级为错误。两个失败分支都需要构造无效 Exec_CacheView。tf/span.h 的 TfSpan 已以 nullptr 和 0 表示空区间。只对两个 const span 成员加 {} 显式值初始化，保留默认构造、成员布局和控制流。[补丁差异](../../reports/phase-0-5/cache-view.diff) 对应 [Clang VFS overlay](../../experiments/compute05/cache-view.cmake)。覆盖当前直接/间接使用该头的 exec、execUsd、usdExecImaging，安装同一份候选头，外部测试也用该头。升级时需重新核查所有消费者、编译器和上游修复，原头摘要不符立即阻止套用。未更改原工程锁和官方源码。

E02。首次链接 graph 时即使 libusd_exec.so 已生成，ldd -r 仍有 30 个未解析引用。nm 显示 Vdf_VectorImplContiguous<double> 构造为本地 t 符号。vdf/api.h 的 VDF_API_TYPE 在 Clang 展开为 arch/export.h 的 type_visibility，仅类型信息可见。对 Boxed、Contiguous 两个显式模板实例化编译单元在 -fvisibility=hidden 后追加 -fvisibility=default。未关闭链接检查。候选额外导出的符号需要上游确认和 ABI 复测。link.sh 对七个 ELF 跑 ldd -r。上游 Recompilation 和 RequestExpiration 虽返回 0，仍有 10 条 invalid prim predicate 诊断。保留日志，不据此声称无诊断，未修改其测试或上游逻辑。

E03。第一次本地端到端数值正确，但 TfType 类型名和 alias 相同会产生 AddAlias 冲突。直接索引自动加载时另出现空名字的重复注册。改用 HitchcockLabPatchAPI/HitchcockLabMarkerAPI 类型与 LabPatchAPI/LabMarkerAPI schema 别名，在建系统/索引前加载 library，正向任务 stderr 出现 Coding Error 或 Runtime Error 即失败。未证明任意自动加载时序安全。复测采用两个相同数值序列，第一次覆盖 session 属性时和预先创建同值 session 意见时，编译/调度次数分别为 5/5 与 1/1，九节点计算增量保持一致。不能把编译次数当成全图重算次数。
