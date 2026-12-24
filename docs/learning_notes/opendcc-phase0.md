# OpenDCC Phase 0 · 从图层到独立重开

以本机 96c1989 下 pxr/usd/usdGeom/testenv/testUsdGeomPrimvar.py、testUsdGeomXformable.py、usdLux/testenv/testUsdLuxLight.py 及 usdImaging/usdAppUtils/rendererArgs.py 为入口。[探针](../../reports/opendcc-phase0/probes.log)验证 Mesh、AddTranslateOp、constant primvar 和 delegate 枚举。最小例子为在内存 Stage 定义 Mesh 后调用 `UsdGeom.PrimvarsAPI(mesh).CreatePrimvar("weight", Sdf.ValueTypeNames.Float, "constant").Set(.25)`，重开后 Get 应为 0.25。constant 只存一个标量。

工作根层覆盖相对 sublayer 的 translate，xformOpOrder 从原层取得。GetPropertyStack 应先返回工作层，再返回 fixture。单独读源文件不能证明这一点。第一次提前释放内存 Stage 后再设置 subLayerPaths 报 Boost.Python 参数错误（E02，见 first-sdk.log）。改用独立 CreateAnonymous 层和 TransferContent，保留有效所有权，避免在无目录的匿名 Stage 上提前解析相对路径。工作层只接受生成器可精确重建的文本，手工 override 必须另存。

E02 构建发现先后缺 USD_LIBRARY_DIR、Python 开发前缀，显式传入现有目录后到达 doctest，未跳过检查。E12 当前 Blender 目录和冻结快照不同，归档另验。E05 首次顶视相机 5 m 时右侧裁切，改为 9 m 后复验两图完整。首轮日志 clipped.log，最终结果见 [报告](../../PHASE_0_REPORT.md)。未测模型 token、推理参数或生成模型画质。

## G2、G4、G5 本机复验

E02 包括 USD 的 testenv 头和 Python 文件误排除、ADS 版本与 Qt 私有头、Clang Threads、QtQml、lrelease、翻译目录及 pybind11 smart_holder。构建副本必须从 Git 根归档，生成差异时固定 locale。E02 也包括 24.05 缺 GetCompositionErrors 和 Qt.py 未导出 QOpenGLWidget。改用 ComputeAllDependencies、GetLayerStack(False) 及 PySide2 的控件类型。E09 包括 USD 解析器找不到完整插件目录、OCIO 默认输入缺失及 GLSL 函数签名错误。见[失败记录](../../reports/opendcc-phase0/native/build-excerpts.log)及[修复依据](../architecture/ADR/0002-studio-linux.md)。

最小实验为调用 core.create_panel("hitchcock", True)，通过面板发起 scene.inspect，再以返回的 revision 提交修改。显式重开后用 ComputeLocalToWorldTransform 读取组合位置。对同一 Top 相机调用 grabFramebuffer 检查图像，用 QWidget.grab 单独记录浮动面板。预期 x 从 0 变为 0.55，底层文件不变。参见[执行步骤](../architecture/RUNTIME_ARCHITECTURE.md)和[实测事件](../../reports/opendcc-phase0/native/bridge/events.jsonl)。

## opendccplatform/dev 升级

执行 `bash scripts/opendcc/upgrade.sh --check`，对照锁定提交及上游默认分支。两个仓库的 main 在本次检查中完全相同。迁移依据与复验见 [ADR 0003](../architecture/ADR/0003-opendcc-platform.md)。

E02 包括 Qt5 工具路径、[缺少 QtMultimediaWidgets](../../reports/opendcc-phase0/platform/probe-first.log)、USD 24.05 通知注销接口、Shiboken 2 对头文件诊断与返回值所有权的处理，以及插件导入路径变更。完整绑定头配合局部诊断指令已通过，无需使用精简类声明。新增探针按 app/viewport/wrap_viewport_manipulator.cpp 的绑定构造 core.ViewportMoveManipulator()，调用 set_locked(True) 后读取 is_locked()，再复原 False。配合进程库路径核验，避免复用旧安装造成误判。此探针不验证交互拖动。
