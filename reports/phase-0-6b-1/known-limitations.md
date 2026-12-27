# 范围与未决项

- Linux 专用合成会话，限制在单一受控父节点下。没有任意项目授权、系统级写保护、多用户认证或断电恢复承诺。旧项目使用原入口。未做手动任意插件、动态菜单或所有键位的穷举测试。
- 保留相机和受管目标选择，不保留任意布局和跨重启 redo。只支持普通平移、不带变换的祖先和指定显示变体。禁用保存、导出、层编辑、剪贴板、删除、任意脚本和其他未迁移写动作。未迁移操作详见[清单](../../docs/sdk/OPENDCC_COMMAND_MIGRATION_MATRIX_0_6B_1.json)。
- 每次请求新进程。统计包含进程启动和注入延迟。attach 不含审查、派发、轮询和首帧完整呈现。单机小场景无帧率或生产吞吐承诺。显存为整卡采样。主进程 CPU 含已回收子进程，未计仍在运行的子进程，低于完整工作量。RSS 不计整个进程树。其他非 GUI 作业仅存 wall/RSS，不能从 wall 还原 CPU。并行 CPU 测试和库存读取可能影响延迟。
- 默认 metric depth、motion blur、MaterialX 原生图与 sRGB、GPU direct/concurrency、通用 Cycles、Genesis/Quadrants 的原有限制继续有效。OpenExec 未成为主路径。旋转、缩放与常驻进程未运行。
- 资源边界仍是 40 层。checkpoint 必须验证旧意见来源和回退闭包，见[历史设计](../../docs/architecture/WORLD_NATIVE_UNDO_REDO_0_6B_1.md)。下一步为用户审核，单独 Closeout，之后才考虑 0.7。
