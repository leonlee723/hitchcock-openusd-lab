# 历史导航

当前项目 history 持久保存 request、parent、review、approval、root 和 files。历史链需回溯到注册时的初始内容。命令对应的 pre/post 仅为会话导航索引。原生菜单绑定 UndoStack，Navigation 继承 cmds.UndoCommand，调用时先退出原栈锁，再异步发起 restore。预览关闭 native stack，避免 watcher 的 inverse 和 World 发布双计。切换或失败后从确认过的 rows 与 cursor 重建栈，push 的 execute 为 false，恢复 cursor 时屏蔽回调。原生日志里的内部 push/undo 次数不能当作发布数。

连续三项编辑得到 r1、r2、r3。撤销追加 r4、r5、r6，分别引用 r2、r1、r0。重做 r7–9 恢复前三项。r10 撤回属性后 r11 新编辑截断 redo，旧 revision 保留。外部 r12 到达后原栈失效。r13 在匿名层有未保存内容时仍是磁盘真源，UI 待显式处理后同步。重开保留已发布内容，不恢复跨进程 redo。

每次发布增加 patch 与 root 两层。起始 3 层，18 次后 39 层，第 19 次会超过 40 层，在提交前拒绝。回退复用旧闭包仍可执行。单层 256 KiB、消息 64 KiB、指针 4 MiB 上限未放宽。建议 0.9a 研究对经审核的派生意见分段建立 checkpoint，保留原引用、变体、样本、属性来源映射与旧 revision 可达性。用独立组合读回和回退验证后再切换，不能直接 flatten 源层。
