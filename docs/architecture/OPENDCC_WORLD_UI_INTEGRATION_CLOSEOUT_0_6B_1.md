# 0.6B.1 · 独立受管窗口

Linux 本机单用户合成项目，ordinary.cpu、Protocol 3、managed-lab@1。工作区在项目 .lab 下一层独立目录内，新增 synthetic-ui@1 登记记录绑定 canonical store、SDK 与当前 World identity。离线 provision 只生成新的 Y 或 Z 合成场景。每个 session 另有只读 grant，绑定 spec、初始闭包、parent、operations、actor、role、四小时期限。服务端独立复核，原 .lab/world-lab 只供历史合同使用。没有用户项目导入、对抗同用户写入的安全保证或跨版本 grant 迁移。

[入口](../../scripts/opendcc/managed_world.py)按已审 release manifest SHA-256 唯一解析，核对 Host、Storm 和 USD 核心二进制。临时 HOME、缓存和副本启动独立进程。正式 setup 检查实际 native mappings；Context 校验源码身份。Qt 进程只加载打包的 pxr。每个请求通过有界 JSON 和独立 QProcess 调本树 Session、Gateway 及正式 dcc-worker，30 秒超时。只开放 inspect、plan、confirm，普通启动不加载测试辅助脚本。review 显示实际 scope，Apply 绑定一次 gesture。原协议和 registry 不扩展。

|原生入口|本期映射|边界|
|---|---|---|
|CreateGeometryMenu / Cube QAction|create_box@1|名称与三维尺寸、中心以米录入，直属子路径|
|Move ToolCommand|translate@1|受管单选，只有简单静态 translate|
|USD Details / displayState|visibility@1|匹配当前 Stage 与选中 Prim 的 shown / hidden|
|UndoStack|restore 历史修订|校验 allowed parent、目标 root 和完整修订摘要|
|其他写入口|禁止|保存、导出、改层、粘贴、脚本、删除、重命名等未迁移|

原生动作重连和 VariantComboBox 覆盖只安装在专用进程。一个进程一次安装，重开另起进程。旧实验、legacy 启动均不依赖该模块。选择器只列符合条件的对象。新建后选择新对象，切换时保留仍合法的选择，Undo 消失后清空，Redo 可重新选择。

## 同步与恢复

[Bridge](../../studio/packages/hitchcock/python/world/command_bridge.py) 在主线程准备候选，核对真实 root、依赖哈希、metadata、current、旧 dirty 状态；切换、刷新控件与导航后再关闭旧 Stage。异常恢复旧缓存和导航或标记失同步。确认结果未知先 inspect，若有外部提交领先则查询历史中的 gesture 并废弃旧导航。Sync 只读当前结果，不能重发 confirm。dirty 需明确处理原意见后再 Sync。匿名预览只写带 token 的临时子层，释放时按 identifier 移除并恢复 Session EditTarget。Session metadata 或另一子层仍存在时拒绝发布。禁止其他插件往预览私有层写入。

旧实现与新测试的差异见[接入指南](../sdk/WORLD_SDK_UI_INTEGRATION_GUIDE_0_6B_1_CLOSEOUT.md)。直接 Python 适配仍需跟随 Qt、OpenDCC 和绑定版本复验。
