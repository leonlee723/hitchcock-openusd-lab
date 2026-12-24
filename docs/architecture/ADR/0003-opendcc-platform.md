# 0003 · OpenDCC 上游迁移至 opendccplatform/dev

2026-12-24。按用户要求将原有 subtree 切换至 [opendccplatform/OpenDCC](https://github.com/opendccplatform/OpenDCC/tree/dev)。[实测远程引用](../../../reports/opendcc-phase0/platform/source.log)显示 shapefx/main 和 opendccplatform/main 都停在 ce03ebc（2025-12-08）。第二个仓库的默认分支 dev 前进了 43 个提交，当前锁定 [270d2f6](https://github.com/opendccplatform/OpenDCC/commit/270d2f69f8e74541662cb548473f9b0f62d7fdb0)（2026-12-04）。不能从这些信息判断作者身份或旧仓库是否永久停止维护。

旧提交是新提交的祖先。保留原始 squash 和 645167d 合并，在升级工作树执行 git subtree merge --squash，主分支 integration/opendcc-phase0 快进到 7526c92。835 个文件发生变化，当前子树 2,550 个文件。LICENSE.txt 和 NOTICE.txt 未变，THIRD_PARTY_LICENSES.txt 移除 ghc::filesystem，新增 tl::expected 1.3.1 的 CC0 文本。上游测试基准图留在源码树内，未用作创作素材。

[升级工具](../../../scripts/opendcc/upgrade.sh)按[运行说明](../RUNTIME_ARCHITECTURE.md)执行。远程使用单一 dev 跟踪引用，推送地址禁用。每次检查只 fetch 和比较。独立克隆中从 645167d [重放](../../../reports/opendcc-phase0/platform/replay.log)，自动配置远程，确认 43 个待合入提交，合并后比对整树，复查为 0，拒绝回退旧 SHA。以后更新需人工审查再合并，不允许直接覆盖 vendor 文件。

## 兼容性范围

沿用 [Linux 最小宿主](0002-studio-linux.md)的 Qt5、Python 3.10、USD 24.05 和进程隔离。Qt.py 随上游调整为 2.0.5，增加 Jammy 的 PySide2.QtMultimediaWidgets 本地归档。上游新增 DCC_BUILD_CRASH_REPORTER 开关，直接关闭。其余差异见[构建副本补丁](../../../scripts/opendcc/studio.patch)。

- Qt5 多架构目录由 Qt 自带的安装前缀变量定位，修正 lrelease 路径。
- USD 24.05 只有 TfNotice::Revoke。图层和大纲面板的监听器使用此接口撤销通知，不具备 RevokeAndWait 等待在途通知结束的保证。当前验收为单写者、显式重载，未覆盖多线程写入与面板并发销毁。
- Shiboken 2 对视口和大纲完整头文件解析时在 clang_getFileName 崩溃。仅在相关绑定头中对 Clang 忽略弃用警告及 pragma message，保留原始类定义和方法。新增核心验证通过 ViewportMoveManipulator 的 set_locked 和 is_locked 往返读取两种状态。测试不覆盖拖动交互、所有新增面板和多视口布局。
- 图层面板的 mimeData 在 Shiboken 2 生成代码中触发无效的所有权指令。排除派生类的重复 Python 包装，保留 Qt 基类绑定与 C++ 虚函数实现。图层拖放未验收。
- 原包通过 environment.PYTHONPATH 指向 python 目录。在 dev 上模块未找到，依据上游 usd_details_view 的清单改用 python.path，回归测试加入路径声明检查。详见[编译与加载失败摘录](../../../reports/opendcc-phase0/platform/build-excerpts.log)和[最终事件](../../../reports/opendcc-phase0/platform/bridge/events.jsonl)。
