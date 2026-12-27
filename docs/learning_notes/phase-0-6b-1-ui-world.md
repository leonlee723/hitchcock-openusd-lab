# 0.6B.1 从真实手势到可审计修订

[源码定位](../decisions/phase06b1-opendcc-world-sdk.md) · [最小可执行示例](../sdk/WORLD_SDK_API_REFERENCE_0_6B_1.md)

CommandRegistry 负责发现原生命令。移动 ToolCommand 把按下、连续更新、释放组织成手势。UndoRouter 监听层编辑，若同时保存原生逆操作与业务恢复会撤销两次。这里在预览时隔离记录，使用 pybind 暴露的 UndoCommand 做历史导航。C++ 保留拾取和原生工具，Python 负责 UI 绑定，子进程经 Gateway 校验和发布。业务计算只有一份，direct 和界面都可以复验。

同一个主窗口调用 set_current_stage 可以换组合结果。检查 PID、窗口、缓存、当前层和像素才能证实刷新。重启仅验证持久性。预览保留临时变换，取消后应恢复，释放后等待确认才会产生一条记录。

## 实验中的失败

- probe1 窗口未就绪。probe2/3 的光标触发选择，补足 hover 和拾取缓冲更新后 probe4 才进入原生移动。
- ui1 自定义动作的快捷键重载不同，改用基类方法。ui2 读取了 Outliner 的非名称列，改为检查实际列。ui3 打通后，ui4 发现旧 QAction 已被 C++ 释放，增加 shiboken6.isValid。ui5 调整外部调用的 workerPid 记录，避免重复字段。
- ui6 的匿名层写入 customLayerData 后 empty 仍为真。以 ExportToString 对比初始内容，保留未知编辑，显式解决后再同步。
- round1Z 的审核弹窗期间心跳间隔达到 2069.978 ms。未确定系统层根因。换为主窗口内确认面板，保持 1000 ms 上限和显式确认，重新跑四个项目。详见候选报告和原始 events.jsonl。
