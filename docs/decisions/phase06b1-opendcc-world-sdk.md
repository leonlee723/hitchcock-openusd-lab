# 0.6B.1 原生命令接入决策

专用合成会话，独立启动，不切换到 legacy。保留原生菜单、Move 工具、USD Details 编辑器与主窗口 UndoStack。普通旧项目使用未经修改的启动器。发行包没有独立 Attribute Editor。USD Details 的 Metadata 页已有 VariantComboBox，采用仅含两种可见性意见的 displayState 变体。SDK 验证目标、token、最终可见性和来源，不提供任意变体编辑。

原生调用链从 third_party/opendcc/src 开始。python/opendcc/startup.py 经 actions/create_geometry_menu.py 创建 CreatePrimAction，create_prim.py 原槽调用 cmds.create_prim，经 base/commands_api/core 的 CommandInterface、CommandRegistry 和 CommandSyntax 进入 common_cmds/create_prim.cpp。受管会话重接原槽。common_tools 的 viewport_move_tool_context 和 viewport_move_tool_command 处理真实鼠标与变换，只允许匿名预览。usd_details_view.py 的 VariantComboBox.updateVariantSelection 原来经 UsdEditsUndoBlock 编辑选择，受管会话更换该提交方法。Outliner 的 toggle_column 另走 set_prim_visibility，必须封闭。

app/core 里的 Session.set_current_stage 插入 cache、更新 watcher 和 bbox/xform cache，再广播 CURRENT_STAGE_CHANGED 与 EDIT_TARGET_CHANGED。close_stage 解除旧 stage。UsdEditUndoWatcher 和 undo/state_delegate、router、block、inverse 对原生编辑生成 inverse。undo/stack.cpp 的 push(false) 能接收 Python 绑定的 UndoCommand。异步请求未确认前不能让原生 index 提前成为持久事实。采用原生菜单和受控映射，匿名预览不记原生持久逆操作。每次切换核对层、清理旧 cache、重建 selection 和 camera。

优先现有 Qt 与 pybind 接口。独立 SDK 子进程使用原 Gateway 和 USD Host，GUI 仅传小型意图与审批，不加载另一套 pxr。CommandRegistry 全局替换不能覆盖 C++ 直接工具写入和 Qt 字段槽，故不用全局替换。暂不重编宿主，保留锁定的原生二进制。
