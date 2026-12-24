# Hitchcock OpenUSD 专项 Phase 0.3 验收报告

2026-12-24 · Ubuntu 22.04.5 LTS x86_64 · 本机受控 fixture。**U30–U42 在下述范围 PASS，等待用户验收。** 未冻结 0.3，未进入 0.4。

|方向|状态|范围|
|---|---|---|
|Native Mainline|PASS|原生 ABI、旧 CLI、C++、GUI、发行回归|
|Storm|PASS|RTX 3080 Laptop，OpenGL 4.6 NVIDIA 580.196.07，HdStormRendererPlugin direct=0 terminal=1，legacy delegate 经 Scene Index，未验收原生 Hydra 2|
|Unified USD Core|PASS|本地单机、两个默认变换、独立快照、受控发布及回退|
|OpenExec|NOT_RUN|未启用|
|Cycles|NOT_RUN|未引入|
|真实 Harness|NOT_RUN|只重放既有离线合同测试，托管编辑由确定性程序驱动，无模型推理|
|Phase 1|NOT_RUN|未制作旧沙发|

## 1　基线与工作树

工程根 /home/lile-3080/Project/Hitchcock/hitchcock-openusd-lab。进场分支 integration/opendcc-phase0，HEAD 与 phase-0.1 解引用均为 6ddc3d0f1f83b413f278631f11d4713b21084929，暂存区为空，已有多组修改。核对 [进场状态](phase-0-3/entry)、忽略项、旧报告、原生锁、真实安装与发行。先重放 [U30 命令及退出码](phase-0-3/result)，[150 项通过](phase-0-3/tests.log)，[Python→C++→Python](phase-0-3/slice.log)，[来源检查](phase-0-3/verify.log)。阶段 ELF 图与冻结的 [原图](phase-0-2/elf-edges.json) 逐字一致。

仅选择 [149 个 0.2 文件](phase-0-3/files)，包含原生环境、锁、适配、脚本、测试路径调整、文档及轻量证据，保留既有日志空白。执行 git commit -m 'chore: freeze verified Phase 0.2 Qt6 native runtime baseline' 和 git tag -a phase-0.2。未推送。[实际对象](phase-0-3/refs)按顺序为：

* commit ba12aab127e0aa454b9261a512a934090c2fe985
* tree 78f648ec9867f98cf99f7a4d75c330e14ad54391
* annotated tag 8bd89bb2b575b23c718d4499321612339387af7f
* tag 解引用与 commit 相同。

退出时分支相同、HEAD 仍为该提交、index 为空。[结束清单](phase-0-3/exit)和[本次文件清单](phase-0-3/delivery)。未提交用户原有 .vscode、Agent/Harness、通信、集成、desk、prompts 或 v0.3 附加笔记和报告。仅在已有编辑的 ARCHITECTURE、ROADMAP 标题下新增专项说明，保留原文。忽略的配置、缓存、环境和二进制未入库。

OpenUSD v26.11.1 96c1989167d2aaab5bd34627f32a321a6b79866b，OpenDCC dev 270d2f69f8e74541662cb548473f9b0f62d7fdb0，subtree tree 0c5685fd6dfaa937084b4925a460016e5919d0f1。SDK usd-v26.11.1-ec284aa60e6c60ce，.lab/h/sdk，原生 Python 3.12.16，Qt、PySide、Shiboken 6.8.3，oneTBB 2021.12.0，Embree 3.13.5，OpenSubdiv 3.6.1，Clang 14 C++17 Release ABI 1。保留 Sdf identity 修补、-fno-strict-aliasing 和 Studio overlay。[SDK、旧包与锁摘要](phase-0-3/hashes)和[结束复核](phase-0-3/recheck-hashes.log)。回退可在独立目录检出 phase-0.2，按[构建说明](../docs/architecture/BUILD_AND_DISTRIBUTION.md)复建，或独立解包 .lab/h/release.2EvId81w/packages，设置全新 HOME、HITCHCOCK_DATA 运行随包 slice。已重跑[旧 stage headless](phase-0-3/old-package.log)，未覆盖旧安装。

## 2　复用、维护与重放

[审计矩阵、调用图、版本合同、权限和升级边界](../docs/architecture/UNIFIED_USD_CORE.md)及[锁定 API 实验](../docs/learning_notes/phase-0-3-authoring.md)是本报告的设计附件。核对了 Session、Stage watcher、层树通知、Undo、commands_api、layer_cmds 和 common_cmds 的源码、安装及相关测试。具体实测与未测范围如下。

|能力|实现及复用结论|本次证据|
|---|---|---|
|Stage 和属性栈|pxr Usd.Stage、Sdf.Layer 直接复用；Project.inspect 核验强弱、非目标和相对依赖|[权限探针](phase-0-3/probe.log)、[独立重开](phase-0-3/history.jsonl)|
|进程与编辑|gateway.dispatch、boot.py、dcc/contract.py 分发 author.* v2，dcc/authoring.py 的 Project 管理 CAS；v1 smoke 保留|[跨进程请求响应](phase-0-3/headless.jsonl)|
|原生适配|studio.sh → gui/dcc_user_setup.py Slice → gui/managed.py Managed → Panel.submit → QProcess；原生 Move、UndoStack、Stage 重开和拾取|[宿主](phase-0-3/studio.log)、[事件](phase-0-3/events.jsonl)|
|通知和保存|复用 Session 内通知，不做跨进程监听。原生 Save/As 动作禁用，整层匹配后调用 edit 另存快照。任意层命令、通用文本、脚本或动态 Export 暂缓|disabled、undo-redo、saved、verified 事件；独立调用 OpenDCC UI 命令 NOT_RUN|
|打包|package/assemble.py 追加两个驱动文件，已有目录收集新模块，CMakeLists 标识 0.3.0，audit.py 区分新旧包|[装配](phase-0-3/package.log)、[文件及加载审计](phase-0-3/audit.log)|

新增 C++ 扩展、上游改动、overlay、原生依赖和版本锁改动均为零。未来升级须核对绑定、序列化顺序、缓存、Qt 动作与宿主通知；ABI 组变化再全量重编。源码校验见 [SHA256](phase-0-3/source.sha256)。从 0.2 基线应用本次工作树文件，保留既有 .lab/h 开发安装或按同锁重建。在仓库根执行：

```bash
bash scripts/unified/authoring-slice.sh headless
bash scripts/unified/authoring-slice.sh gui
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
bash scripts/unified/slice.sh headless
bash scripts/unified/slice.sh
bash scripts/unified/package.sh
# R 取本次 Output 的独立目录
bash scripts/unified/relocate.sh "$R"
.venv/bin/python scripts/unified/audit.py "$R"
```

GUI 需要当前 X11/GLX NVIDIA 会话。作者模式仅作隔离自动化测试，始终走 slice 生成新项目。程序没有外部艺术资产、随机几何或模型配置。UUID、时间、PID、窗口大小和拖动幅度可变。开发任务为 .lab/author.mCXq2COE、.lab/author.2okgbZBY，数据在 .lab/dcc 下同名目录，Studio 为 .lab/studio.BuNGXt01。其他原始日志位于 .lab/u30.MuCsTWC1 和本次 release 目录。已验证[命令示例](phase-0-3/example.jsonl)，用唯一项目名替换 demo03。

## 3　原生现场与版本证据

GUI PID 2229780 从 R0 打开。H、P 建立会话的 Worker PID 2230285、2230444。P 写入 PID 2230994，H 保存 PID 2231124，返回同一 SDK。DPR 1.25，2458×1159，真实上下文。拾取 Marker、Tile 后拖动 X，栈大小 1，Undo 与 Redo 逐字比较 H 层。错误 owner 请求收到 NOT_OWNER；未保存时实际尝试切换被 can_switch 拒绝。P 已写入后 H 中 Marker 仍在原位，H 文本未变。H 保存到新快照后，显式预览将 P 的不可变层加入匿名会话。发布 H 后 P 过期，面板显示冲突，仍能拾取并继续。重新基线 P 后发布，打开 R2，回退打开 R3，清理选择并校验合法目标。各次请求间有 21–25 个 50 ms 定时器 tick，表明事件循环仍在运行，未测最大延迟。

|阶段|Tile A|Marker B|默认值来源，强到弱|
|---|---|---|---|
|R0|(0,0,0)|(1.5,0,0)|均 base|
|H 对 R0|(0.19014465112752438,0,0)|(1.5,0,0)|H → base，base|
|P 对 R0|(0,0,0)|(1.5,0.65,0)|base，P → base|
|预览|(0.19014465112752438,0,0)|(1.5,0.65,0)|H → base，P → base|
|R1|(0.19014465112752438,0,0)|(1.5,0,0)|R1 → base，base|
|R2|(0.19014465112752438,0,0)|(1.5,0.65,0)|均 R2 → base|
|R3 恢复 R1|(0.19014465112752438,0,0)|(1.5,0,0)|R3 → base，base|

[真实项目与会话记录](phase-0-3/author.2okgbZBY/current.json)和[全部层 SHA256](phase-0-3/layers.sha256)。基础 b154a3e0，R0 a298a168，H 1e9d0016，P 14e184cd，R1 fb673675，R2 fda55b32，R3 fb673675。R3 和 R1 内容一致，文件身份与序号不同。各次读取检查 weight=.25、size=.45、完整基底和白名单层、Prim 和属性栈。四个独立进程 2245008、2245093、2245145、2245191 分别重开历史。[最终新进程](phase-0-3/final.json)读回 R3。

已查看 [初始帧](phase-0-3/before.png)、[拾取与手柄](phase-0-3/selected.png)、[预览](phase-0-3/preview.png)、[冲突面板](phase-0-3/conflict.png)、[R2](phase-0-3/published.png)、[R3](phase-0-3/rollback.png)。蓝色矩形向右移动，橙色立方体在预览和 R2 上移，R3 仅立方体回到初始位置。还查看了原 slice、Gateway 回放和三份安装 smoke 的前后帧。

## 4　逐项验收

[工程命令与退出码](phase-0-3/gates)和[基线命令](phase-0-3/result)均按名称、退出码、命令排列。负例的单次 CLI 退出 1 由驱动器校验，正常 CLI 退出 0。测试中断子进程期望 93。H、P 首先分别写 A、B，独立 headless 取 A.x=-0.5。无静默层强度合并。

|Gate|状态|检查与结果|
|---|---|---|
|U30|PASS|第 1 节，git rev-parse、verify、edges、slice、tests 均 0，冻结前未改源码|
|U31|PASS|第 2 节矩阵，源码和绑定、最小探针退出 0，区分宿主依赖|
|U32|PASS|headless、recheck 0，真实 Y-up 项目和既有 Z-up smoke 并存|
|U33|PASS|gui、headless 0，独立 PID、共同 R0、Build ID 和 workspace|
|U34|PASS|两份独立工作层，预览前后 hash 与非目标检查通过，第 3 节|
|U35|PASS|headless 0，同 work 竞争仅一次成功、错误 owner、OVERLAP、同属性发布及 rebase 拒绝，非相交重放通过|
|U36|PASS|headless、negatives 0，竞争发布仅一次成功，真实候选生成后退出 93，重启 list 只有 R0，原文件未变，重试通过|
|U37|PASS|list、history、rollback、过期拒绝通过，四个 usdchecker 均 0，恢复后 Studio 和独立进程一致|
|U38|PASS|gui 0，真实拾取、移动、Undo/Redo、保存、预览、发布、回退与再拾取|
|U39|PASS|gui 0，dirty 拦截、Worker 拒绝、过期冲突后可继续交互，H 文本不丢失|
|U40|PASS|[负例](phase-0-3/negatives.log)与原有路径测试，类型、越界、未知属性、依赖缺失、符号链接、篡改、违规回退、保护层拒写|
|U41|PASS|[164 passed](phase-0-3/pytest.log)，89.15 秒。[旧 GUI](phase-0-3/original.log)、[Gateway](phase-0-3/replay.log)、[重定位](phase-0-3/relocate.log)均 0|
|U42|PASS|本报告、架构、学习笔记、重放入口、工程清单与证据，止于 0.3|

[压力结果](phase-0-3/headless.log)为五轮实际编辑、竞争或单独发布、新进程读回，25.125 秒，最大子进程 RSS 162544 KiB。第一轮两个进程共同 expected=0，只有一个生效。含启动、身份检查和同期系统负载，不能外推。首次失败与修复见[学习笔记](../docs/learning_notes/phase-0-3-authoring.md)，GUI 外层退出 2 未作为通过证据，最终 [gui 重跑](phase-0-3/gui.log)退出 0。

H01、H03–H07、H10、H11 相关检查重放，包括[优化标志](phase-0-3/native.log)、旧 GUI、SDK、ELF 和包加载图。H02 短压力由 pytest 及解包各自运行。本次没有改变原生组件，H02 的 1,200 秒长测、H08 性能对照、H09 独立环境全面核验沿用 [0.2 结果](PHASE_0_2_REPORT.md)，本轮完整专项 NOT_RUN。新包 .lab/h/release.T2sEL9k6，[文件摘要](phase-0-3/packages.sha256)。stage、TGZ、DEB 各 5,283 文件含 manifest，608,985,797 字节，运行前后验证。另独立解包至全新 HOME 和任务目录，以 env -i 传入 PATH、LANG、HOME、HITCHCOCK_DATA、DISPLAY、XAUTHORITY，执行包内 authoring-slice.sh。[TGZ GUI](phase-0-3/tgz.jsonl)及[发布画面](phase-0-3/tgz-published.png)、[DEB headless](phase-0-3/deb.log)通过。首次空配置和 PulseAudio 警告保留。未验收系统安装、干净机、商业许可、其他平台或长期稳定性。

## 5　边界与衔接

仅信任受管根和配合协议的本机进程，actor 是声明式归属，无身份认证或恶意进程沙箱。只处理 Tile、Marker 默认 double3 平移，拒绝未知组成、删除、改名、列表、采样及文本编辑。项目目录锁和同目录原子替换覆盖协作进程退出，不保证掉电持久性或网络文件系统一致性。未引用候选保留待审。GUI 为自动化适配入口，未治理所有动态菜单、控制台及第三方 Save As；本地 Undo 与已发布回退独立。

0.4 以用户确认本阶段及保留回退基线为前提。后续仅建议审计 OpenDCC 的 Mesh 数据访问、拓扑命令、法线和材质绑定接口，评估 libigl、OpenSubdiv、MaterialX 的 ABI、许可与最小探针。Geometry、Material 所需输入应来自指定 revision 的只读 Stage，新写入应先定义属性权限、依赖闭包与专用校验，再复用工作层及发布合同。本轮未开展这些工作。
