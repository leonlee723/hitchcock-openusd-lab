# 运行时和重放

[运行清单](../../runtimes/runtime_manifest.yaml)描述独立原生宿主和实验进程，原有 [Runtime Registry](../../configs/runtimes.toml)仍管理 Python 环境。清单由 Runtime Manager 和 Gateway 读取，Studio 通过独立启动器运行，未接入 Python 服务注册表。完整环境证据见 [ABI](../../reports/opendcc-phase0/abi.log)。

|角色|所有权和启动|
|---|---|
|Studio|独占 GUI 线程、Qt5、嵌入解释器、PySide2、当前 Stage 和选择。由 scripts/opendcc/studio.sh 启动安装的 dcc_base.bin，使用独立 HOME|
|dcc-worker|每次新进程，由 scripts/unified/worker.sh 选择受控 Python 3.10.12 和统一 SDK。复用 protocol.encode、Failure、artifact，单请求 stdio JSON-RPC 2.0 invoke，进程退出即关闭 Stage。无 Qt 导入|
|Harness|./hitchcock runtime list、runtime doctor core、runtime doctor openhands。Strands 与副导演同进程，OpenHands 单独环境和 Worker。环境及锁沿用 integrations，不在 Studio 安装 SDK|
|渲染、模拟|未来独立 Job。渲染见 ADR，模拟传输入层哈希、帧区间、步长、约束、seed、预算，返缓存引用、采样元数据、日志与失败状态|

## 编译、升级、现场复验

在 integration/opendcc-phase0 的 third_party/opendcc 查看源码。按[统一 SDK](UNIFIED_OPENUSD_SDK.md) 和[发行构建](BUILD_AND_DISTRIBUTION.md)操作。原 Phase 0 的 24.05 路径及 captures 仅供历史对照。上游升级沿用 [ADR 0003](ADR/0003-opendcc-platform.md)。

交互复验时按 [CLI 示例](../sdk/API_REFERENCE.md)创建新任务 demo，先执行到 q5。运行 `bash scripts/opendcc/studio.sh demo`，用 Panels 中的 Hitchcock 测试 Ping、Inspect 和 Open / Reload。保持 GUI 没有未保存编辑，从另一终端执行带旧 revision 的平移，显式 Reload 后核查 /World/Props/Tile 的 X 为 0.55 m。原始 fixture.usda 不变。gui-test.sh 每次另起任务，使用上游 dcc_user_setup 钩子在 UI 线程执行验收，不在交互会话中加载。运行目录、日志和 PNG 保留在 .lab，便于追查。

## 跟踪与升级

当前跟踪 [opendccplatform/OpenDCC 的 dev](https://github.com/opendccplatform/OpenDCC/tree/dev)。[锁文件](../../upstream.lock.yaml)记录 SHA、树哈希及本地合并提交。Git 远程 opendcc-upstream 仅拉取 dev，推送 URL 为 disabled://readonly。首次检查会在新克隆中创建这个远程。普通 fetch 只更新跟踪引用，构建始终使用审核后的子树。

```bash
bash scripts/opendcc/upgrade.sh --check
pin=$(awk '/^sha:/{print $2}' upstream.lock.yaml)
git log --oneline "$pin..opendcc-upstream/dev"
git diff "$pin" opendcc-upstream/dev -- LICENSE.txt NOTICE.txt THIRD_PARTY_LICENSES.txt requirements.txt cmake
```

pending 为 0 时无需合并。出现新版时先检查源码、许可、测试资源、依赖与构建补丁。以下命令在项目根执行，参数使用已审查的完整提交号。若跟踪分支前进，重新审查后再更新。工作树应包含已提交的集成文件，尚在开发中的脚本也可从主目录调用。

```bash
script="$PWD/scripts/opendcc/upgrade.sh"
git worktree add -b upgrade/opendcc-YYYYMMDD .lab/opendcc-YYYYMMDD HEAD
(cd .lab/opendcc-YYYYMMDD && bash "$script" "${REVIEWED_SHA:?请设置已审查的完整提交号}")
```

实际调用时替换日期和 SHA 占位符。脚本拒绝上游历史分叉、偏离锁的子树、未审核的新头、非升级分支和脏升级工作树。以 subtree merge --squash 合入并比对树，更新锁及已有运行清单。检查安装路径、兼容补丁和测试记录，重新构建和运行 GUI，复核截图再提交配套文件，普通合并保留 squash 历史。保持本地更改在子树之外。没有后台定时合并或向上游推送。
