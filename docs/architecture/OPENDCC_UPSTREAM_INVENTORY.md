# OpenDCC 源码清点

[锁定的上游源码](https://github.com/opendccplatform/OpenDCC/tree/270d2f69f8e74541662cb548473f9b0f62d7fdb0)与 integration/opendcc-phase0 的 third_party/opendcc 同树。主工作树当前可直接从 third_party/opendcc 进入。以下路径均相对该子树。除平台声明外，表内证据为 **SOURCE_VERIFIED**。Linux 最小宿主为 BUILT。仅启动、加载 USDA、Storm 顶视、Prim 选择、Python 包与浮动面板、UI 线程回调和显式重载为 [SMOKE_TESTED](../../reports/opendcc-phase0/platform/gui.log)。上游通用保存、无头调用和上游测试未验。

|组件|入口、编译条件及实际边界|处理|
|---|---|---|
|dev 新增入口|app/viewport/wrap_viewport_manipulator.cpp、src/python/opendcc/viewport_layout.py、usd_editor.usd_layers 和 usd_editor.usd_details_view 包|分开检查绑定和实际交互，不推断完整可用性|
|构建安装|CMakeLists.txt 项目 0.4.0.0，cmake/defaults/{CXXDefaults,Options,Packages}.cmake，InstallDependencies、InstallStartupConfigs。src/bin/dcc_base/CMakeLists.txt 在 Linux 安装 dcc_base.bin 和 cmake/macros/launch_script.sh|独立 source root。启动脚本加载 opendcc_setup.sh，默认 configs/opendcc.usd_editor.toml.in 调用 opendcc.startup|
|主窗口及扩展|src/bin/dcc_base/main.cpp 创建 QApplication，src/lib/opendcc/app/ui/{application_ui,main_window,main_window_timeline}.cpp，src/python/opendcc/{startup,file_menu,layouts}.py，src/packages/opendcc.ui.script_editor/python/opendcc/ui/script_editor/__init__.py 注册 PanelFactory|C++ 主循环、Dock 与 Python 菜单/编辑器共存，仅 GUI 线程。脚本编辑器不暴露为 Tool|
|包|src/lib/opendcc/app/core/application.cpp 注册 packages/*，base/packaging 下 filesystem_package_provider.cpp、toml_parser.cpp、package_loader.cpp（相对 src/lib/opendcc）解析依赖、python.path、native.load 和 python.entry_point，导入子类并 initialize|沿用 script_editor 的 Qt.py 和 PackageEntryPoint，不写 vendor|
|Stage 与编辑|app/core/{session,wrap_session,stage_watcher,usd_edit_undo_command}.cpp，src/python/opendcc/stage_utils.py 处理根层 Reload、StageCache、set_current_stage|GUI Session 拥有活动 Stage。层上编辑是否落盘须独立复验|
|命令与录制|base/commands_api/core/router.cpp，python_bindings/wrap.cpp，app/core/undo/stack.cpp 的 generate_python_cmd_str 和 UndoCommand|支持记录命令字符串和 Undo 栈，不保证重放确定性或跨进程撤销|
|Hydra、选择、软选择和操纵器|app/viewport/{viewport_hydra_engine,hd_selection_ext}.cpp、app/core/rich_selection.cpp，src/packages/opendcc.usd_editor.common_tools/lib/opendcc/usd_editor/common_tools/viewport_move_tool_command.cpp|视口和选择为交互状态，移动命令需另验 EditTarget|
|UV|src/packages/opendcc.usd_editor.uv_editor 下 lib/opendcc/usd_editor/uv_editor/uv_scale_command.cpp 调用 primvar.Set，UV_EDITOR|可作交互编辑候选，检查 faceVarying 域|
|Bezier、Sculpt|同前缀 bezier_tool、sculpt_tool 的 package.toml 均有 Python 和 native 入口，bezier_curve.cpp 写 wrap，mesh_manipulation_data.cpp 更新 extent，BEZIER_TOOL、SCULPT_TOOL|曲线、笔刷候选，点和宽度持久化未验|
|PointInstancer、Primvar|point_instancer_tool、paint_primvar_tool 各自 package.toml，前者 tool_context.cpp 写 positions 和 protoIndices，后者 paint_primvar_tool_context.cpp 有 primvar.Set，POINT_INSTANCER_TOOL、PAINT_PRIMVAR_TOOL|实例索引、绘制域和保存需对照|
|Texture Paint、UsdShade|texture_paint/package.toml 为 native，texture_paint_stroke_command.cpp 使用 OIIO 和 write_to_files 参数，TEXTURE_PAINT_TOOL。DCC_NODE_EDITOR 控制 usd_node_editor、material_editor，后者 Python MaterialNodeEditorEntryPoint 创建模型和面板|外部纹理文件、节点网络和渲染等价分验|
|HydraOps|src/packages/opendcc.hydra_op/lib/opendcc/hydra_op/scene_index_manager.cpp，另有 schema、translator，DCC_BUILD_HYDRA_OP 默认关|运行时 SceneIndex 修改不能推定为持久 USD，需显式 bake|
|AnimX、Bullet|src/packages/CMakeLists.txt 的 opendcc.vendor.animx、anim_engine.* 和 opendcc.usd_editor.bullet_physics，DCC_BUILD_ANIM_ENGINE、DCC_BUILD_BULLET_PHYSICS|本次关闭，求值和模拟另验后烘焙|
|RenderView、CLI|src/bin/{render_view,usd_render}，后者 main.cpp 调用 UsdRenderApp.exec，DCC_BUILD_RENDER_VIEW，usd_render 另要求 USD > 0.19.11|OCIO/OIIO 必需。Arnold、Cycles 及代理已关闭。无宿主输出证据|
|Delta IPC|src/lib/opendcc/usd/usd_ipc_serialization/usd_edits.h 定义 SET_FIELD、SET_TIMESAMPLE、CREATE_SPEC 等和 apply，usd_live_share/live_share_session.cpp、src/bin/usd_ipc_broker，LIVE_SHARE|可研究增量通知，不作为写锁或冲突解决|
|测试|tests/app/viewport/test_tool_api.py、cmake/macros/MakeTests.cmake、DCC_TESTS_GUI，DCC_BUILD_TESTS 默认 OFF，DCC_TESTS_USD_RENDER 默认 OFF|NOT_RUN，doctest 查找不受开关控制|

表中 app/、base/ 相对 src/lib/opendcc，工具短名相对 src/packages/opendcc.usd_editor.，工具大写开关前缀 DCC_PACKAGE_OPENDCC_USD_EDITOR_。平台 README 为 DECLARED，Linux、Windows 声明支持，macOS 进行中。源码有 WIN32 manifest、MSVC PDB 和 UNIX AND NOT APPLE 包装脚本分支。macOS 需另验 bundle、dylib 路径、Qt 插件及图形后端。未做跨平台构建。

## 依赖与许可

[本机发现结果](../../reports/opendcc-phase0/host.log)和[最小配置依赖锁](../../runtimes/native-deps.lock.yaml)分列。Packages.cmake 强制查找 USD、doctest、TBB、GLEW、ZMQ、Eigen3、Embree 3，USD ≥ 0.22.05 还查 IGL。Python 3 路线需要解释器、开发库、pybind11、Boost 和匹配的 Python 组件。Qt5 Core/Gui/Widgets/OpenGL/Svg/Multimedia/Network/LinguistTools、qtadvanceddocking、PySide2/Shiboken2、Clang 与现有预览 Qt6 不通用。另需 OpenGL、OpenMesh、Imath、OpenEXR、sentry、OSL、OpenSubdiv、OCIO、OIIO。Graphviz 随节点编辑器，Bullet、PTex、Alembic、OTIO 等按条件引入。MaterialX 路径由 Application 设置，未实测库版本或加载。

根 LICENSE.txt 为 Apache-2.0，保留 NOTICE.txt 和 THIRD_PARTY_LICENSES.txt。后者逐项含 OpenUSD TOST、Apple 示例、CLI11、cpptoml、cppzmq、eventpp、filesystem、jsoncpp、any-lite、tiny-process-library、robin-map、AnimX、QtSingleApplication、maddy、qtconsole。尚未取得的开发包没有可核验的本机版本或随包许可，尤其 Qt/PySide、Dock、编解码库须在锁定具体发行包后逐包复核。当前不批准商业分发。
