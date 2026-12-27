# OpenDCC 业务命令接入

[决策与源码位置](../decisions/phase06b1-opendcc-world-sdk.md) · [迁移清单](../sdk/OPENDCC_COMMAND_MIGRATION_MATRIX_0_6B_1.json)

```text
OpenDCC main thread
  CreateGeometryMenu → CreatePrimAction.triggered
  move_tool → ViewportMoveToolCommand.finalize → release
  UsdDetailsView → displayState VariantComboBox
  Edit → UndoStack → Navigation
                    ↓
     Bridge.submit → QProcess → client_cli → managed_client.Session
                                             ↑
                              typed caller ──┘
  Session → Gateway v3 → worker.sh / boot.py → WorldProject
     ↑                                          ↓
     └── review → test-only confirmation → short CAS switch
  inspect → receipt → OpenDCC Session.set_current_stage → Storm
```

既有 C++ 的 CommandRegistry 注册 move，CommandInterface::finalize 结束手势。Python 经 pybind 访问原生 UndoCommand 与主窗口动作。真实菜单的 CreatePrimAction 仍然存在，受管进程断开原始 create_prim 槽，两个 Cube 动作改用同一提案。移动保留原生工具和选取缓冲。详情页保留原有控件及 currentIndexChanged，受管方法提交 typed 意图。实际包没有单独的通用属性面板，显示字段由受限变体映射到标准 visibility。

[Bridge](../../experiments/world06b1/gui/bridge.py) 在主线程只处理轻量事件、面板、审批与小场景替换。[进程入口](../../experiments/world06b1/client_cli.py) 使用候选 .venv 和白名单环境，不继承 Qt 的库路径。服务再按原 launcher 启动正式 dcc-worker。GUI 进程不计算网格、身份或惯量。QProcess 以 id 和 session 匹配回复，一次最多一个请求。每个子请求有 30 秒 watchdog。submit 保存 revision、gesture 和选择，计划失效时不提交。confirm 可能已经切换指针，丢失响应进入 unknown 再 inspect。未通过校验时停止自动提交。每次请求都启动进程，延迟记录包含冷启动开销。

主窗口的自动化由 [Qt 驱动](../../experiments/world06b1/gui/dcc_user_setup.py) 执行，QAction.trigger、QMouseEvent 和 QTest 键盘动作实际进入原控件。程序切换和菜单绑定只存在于受控启动的进程。旧宿主源码、工具注册表、第三方树和正式 Runtime 均未重建。
