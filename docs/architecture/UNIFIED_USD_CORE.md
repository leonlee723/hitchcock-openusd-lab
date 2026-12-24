# Phase 0.3 · 单机托管 USD

## 实施前审计与选型

OpenDCC 路径相对 third_party/opendcc/src。0.2 已有实测依据见 [H03–07](../../reports/PHASE_0_2_REPORT.md)。安装状态查 .lab/h/host/packages。源码注册不代表实际调用。

|能力|接口与当前状态|语言、GUI / headless|复用方式、缺口与验证|
|---|---|---|---|
|请求、锁、Artifact|src/hitchcock/gateway.py dispatch/worker、protocol.py、dcc/smoke.py execute，v1 已用|Python 无 UI，slice 通过|直接复用 RPC、目录 flock、整层比较，补 v2 项目 CAS，U32–36|
|几何、跨语言|smoke.fixture(True)、scripts/unified/probe/main.cpp 已用|Python/C++ 无 UI，实测 Z-up|复用 fixture，独立 Y-up，C++ 旧写入器限定 work.usda，U32、41|
|Stage、命令|lib/opendcc/app/core/session.cpp、wrap_session.cpp get_current_stage、wrap_undo.cpp undo/redo、base/commands_api/core/router.cpp 已构建|C++/Python，Application，未测独立调用|Adapter 保留 Move 和命令栈，补目标和版本边界，U38|
|通知|同目录 stage_watcher.cpp ObjectsChanged、usd_edit_undo_watcher.cpp、usd/layer_tree_watcher/layer_tree_watcher.cpp SublayersChangedWatcher|C++ 宿主内，独立 NOT_RUN|直接复用 Session::set_current_stage 相关 watcher 生命周期，跨 PID 需显式通知，U39|
|层命令|packages/opendcc.usd_editor.layer_cmds 已安装，set_edit_target.cpp、add/remove/move_sublayer、mute_layer、apply_layer_text、layer_file_commands.cpp，tests/test_layer_undo.py|C++ 依赖 Session，单项 NOT_RUN|暂缓任意层修改。SaveLayerCommand 有 Export 分支可绕开原位 Save，禁用通用保存，直接 pxr 设目标|
|属性与结构|packages/opendcc.usd_editor.common_cmds 已安装，tests/prim_properties_tests.cpp、rename_prim/remove_prims|C++ 宿主，单项 NOT_RUN|暂缓结构操作，只开放 double3 默认值，U40|
|工作层权限|pxr Sdf.Layer.SetPermissionToEdit/Save、GetPropertyStack 已绑定|Python/C++ 无 UI，[实测](../../reports/phase-0-3/probe.log)|直接复用，仍需文件校验，无最小 Binding 扩展需求|
|面板与刷新|studio/packages/hitchcock/python/hitchcock_panel.py QProcess、stage_utils.open_stage 已用|Python Qt，仅 GUI|Adapter 在 scripts/unified/gui 复用自动化，阻止 dirty reload，U38–39|
|历史与重放|原 gateway 只有单文件摘要|Python 无 UI|新增 dcc/authoring.py 和 tests/test_authoring.py，U35–37|

原路径为 Viewport → Move command → Stage/EditTarget → USD Notice 与 UndoStack → 显式 Layer.Save。脚本直接 Save、Export、文本命令、任意更改目标均可能绕行。另一条为 hitchcock dcc → dispatch → worker.sh → boot.py → smoke.execute → 临时 USDA → 原子替换。保留 v1，新增独立 author 命名空间，复用已有 SDK probe。Capability Registry 和 Tool Contract 仍描述既有工具。

## 运行链与层结构

```text
OpenDCC Session → native Move / UndoStack → H 的 Sdf.Layer（内存）
    │ verified delta + work CAS          ↑ QProcess.finished → session preview / open_stage
    ↓                                    │
Panel.submit 或本地程序 → hitchcock dcc → gateway.dispatch → JSON-RPC 2.0
    → worker.sh author → boot.probe → dcc.authoring.execute → Project.run
    → flock → 校验并组合 → 新 USDA → 验证 → replace(current.json)
```

Application API 是 gateway.dispatch(raw, trusted_root)。每次请求用独立 SDK 进程。GUI 在主线程处理原生对象、选中、相机和帧，文件事务和重验在 Worker。项目 ID 是 workspace，唯一逻辑 Stage 为该项目的 /World。独立目录位于开发树 .lab/dcc 或安装数据目录 dcc 下。只接受既有 identifier。物理层使用随机文件身份且只创建一次。图中从上至下由强到弱。

```text
UsdStage.sessionLayer   仅预览时引用 P 的已校验快照，绝不保存
view-*.usda             声明 defaultPrim、Y、米、24/24 与下列两个相对 sublayer
  work-*.usda           独立 EditTarget 的意见快照
  rev-*.usda            已发布的完整白名单意见
    base.usda           Tile 网格、Marker 立方体、材质、灯、相机
```

几何来自 smoke.fixture(True)，由独立生成步骤设置 Y-up，面保持 XY，摄影机自 +Z 看向原点。无随机几何参数。工作会话记录 actor、session、base、work 序号、快照与变更列表。Hitchcock 会话跨 Worker 持久存在，USD 的匿名 session layer 随 Stage 生存。无新增 C++ ABI。OpenDCC 原生 C++ 通过现成 wrap_session、wrap_undo 和 pxr 执行，独立 C++ 探针仍只用旧 fixture。

## v2 最小合同

```bash
printf '%s' '{"version":"2","workspace":"demo03","request_id":"one","capability_id":"author.create","parameters":{}}' | ./hitchcock dcc
printf '%s' '{"version":"2","workspace":"demo03","request_id":"two","capability_id":"author.begin","parameters":{"session":"H","actor":"human"}}' | ./hitchcock dcc
printf '%s' '{"version":"2","workspace":"demo03","request_id":"three","capability_id":"author.edit","parameters":{"session":"H","actor":"human","work":0,"prim":"/World/Props/Tile","translation":[0.2,0,0]}}' | ./hitchcock dcc
printf '%s' '{"version":"2","workspace":"demo03","request_id":"four","capability_id":"author.publish","parameters":{"session":"H","actor":"human","work":1,"expected":0}}' | ./hitchcock dcc
```

以上例子仅在空项目名执行一次。完整可重复例子见 [驱动器](../../scripts/unified/authoring.py)。开发树 Python 调用示例在仓库根用 .venv/bin/python 运行。

```python
import json
from pathlib import Path
from src.hitchcock.gateway import dispatch
data = dict(version="2", workspace="demo03", request_id="five",
            capability_id="author.read", parameters={})
print(dispatch(json.dumps(data).encode(), Path(".lab/dcc").resolve()))
```

字段精确集合见 [contract.py](../../src/hitchcock/dcc/contract.py)。所有请求名加 author. 前缀。v1 expected_revision 仍为原文件 SHA256。

|操作|parameters|行为|
|---|---|---|
|create、read、list|空|初始 R0、当前、已发布序号|
|history|revision|打开指定版本|
|begin、inspect|actor、session|从 current 建立或检查 open 会话|
|edit|同上加 work、prim、translation|Tile 或 Marker 的 xformOp:translate 默认值，三个有限数，绝对值 ≤10；work 加一|
|preview|actor、session、work、other|同基准、互斥属性的两个快照；只读 other，返回双方身份|
|discard|actor、session、work|关闭并保留审计，名字不复用|
|publish、rebase|actor、session、work、expected|expected 为调用者观察的 current 序号；重基线单独递增 work|
|rollback|actor、revision、expected|仅 director，创建新序号，指向新副本，记录 restore|

返回 request_id、workspace、状态、错误、耗时；成功有 artifacts 和 output（pid、build_id、current、revision、record、session、target、properties、layers 等）。WORK_CONFLICT 需重读工作快照。REVISION_CONFLICT 带 base、current、expected、reason、properties。发布必须同时满足 session.base == current 和 expected == current。显式 rebase 检查中间每次发布触及的属性，拒绝同属性，即使最终值相同。回退视为触及全部属性，阻断 ABA。已发布和丢弃会话拒绝再写。失败或超时后先查 read、history、inspect，request_id 只作审计，无自动幂等重试。取消客户端不保证已启动的 Worker 停止。单会话最多 64 条编辑与重基线记录，项目最多 1024 个发布版本，索引上限 4 MiB，RPC 上限 64 KiB。

## 完整性、生命周期及故障边界

* 仅支持可信本机工作根与遵守协议的调用者。actor 为调用侧提供的身份声明，无跨用户鉴权。拒绝符号链接、硬链接、越界名称、可写/损坏/缺失的输入层。组合前对依赖逐层按模板重建、整文件比较并校验摘要；组合后检查实际层集合、属性值、来源、元数据和非目标。索引记录预期意见供校验和重放，只有与实际 USDA 一致时才接受。禁止任意引用、删除、列表、时间采样、重命名和文本导入。不接受第三方 USD。
* 创建沿用父目录锁及同级临时目录。项目内所有操作对稳定目录 inode 取排他 flock，串行读取、CAS、生成、验证、提交。候选用排他创建的最终随机名，保证验证时相对引用已正确。current.json 的 history 最后一项是唯一权威指针，工作层索引及会话状态同时替换。旧数据保留，未被索引引用的文件和 .pending-* 无发布效力，不自动清理。仅本地 Linux 文件系统的 rename 可见性和进程退出模型，无 fsync 断电保证、远程文件系统承诺或防恶意同 UID 置换能力。
* GUI 使用独立自动化模式 author。禁用已有保存动作及旧面板按钮。guard 锁定基础和版本层，对文件层一律关闭原位 Save。只对 H 工作层开放编辑，整层匹配后经 edit 创建新快照。保存后内存旧层仍可显示 dirty，切换前逐字比对已保存内容。预览只向匿名层叠入 P 的新文件，H 本地意见不重载。发布、回退用新根路径进入 stage_utils.open_stage，重新核验栈和拾取，已发布只读视图选匿名目标。Undo 只在未发布工作内使用，确认快照后切换并清栈。复用应用内通知，未增加长期订阅；单次 Worker 退出释放 registry，测试 Studio 退出释放缓存。未治理脚本编辑器、动态菜单、任意 Export 或用户直接写盘。
* 新 SDK 如需接入应先定义允许的输入、输出属性、依赖闭包和几何验证，再扩展统一合同。升级时重放锁定源探针、层序列化、Qt 动作名、DPI、stage_utils 缓存、Undo 和发行重定位。上游和二进制补丁增量均为空。
