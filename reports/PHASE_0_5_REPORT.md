# Phase 0.5 · OpenExec 可行性与计算架构

2026-12-25，Ubuntu 22.04.5 x86_64，i7-11800H 8C/16T，62 GiB 可见内存，RTX 3080 Laptop 16 GiB，驱动 580.196.07。[机器记录](phase-0-5/platform)。

**决策为 Limited，保留独立候选。** 长生命周期内可以按参数依赖复用真实 Far 计算。对冷启动、频繁改宽的一次性任务，普通调用成本更低。优先输出标准 USD。自定义 Mesh 的直接消费缺少适配器，Clang 14 需要两处候选兼容修复。未批准更换正式 SDK。

## 进入与冻结

[进入](phase-0-5/entry) 时分支 integration/opendcc-phase0，HEAD 为 phase-0.3 的 fe905c865604aa75e00caf66b7fc770806de498e，暂存区空。0.3 的 ARCHITECTURE.md、ROADMAP.md 按既有工作树证据核对，不能把混合文件整份提交。核对 [输入](phase-0-5/inputs.sha256)、[原摘要](phase-0-5/prior.log)、[105 份本地文件](phase-0-5/priorlocal.log)、[原发行](phase-0-5/release.log) 后仅按 0.4 delivery 选择 [111 个路径](phase-0-5/staged)，包含 CAPABILITY_MAP.md 的 0.4 增量。保留冻结 USDA 与 diff 日志原空白，未为 whitespace 检查改字节。

[冻结复核](phase-0-5/freeze.json) 逐字节核提交与交付。commit 6eb427b2fbcf0ccdcffcd41194fea6b8be64419f，tree b5aced86a14bca7dd7b75f00fe621299dd6521f0，annotated tag phase-0.4 对象 1b570ce76694506a9c7f7cbbe5527eef7b424ece。参见 [冻结后](phase-0-5/after) 和 [退出](phase-0-5/exit)。保留原有配置、文档、ROAD_MAP.md、prompts、v0.3 等无关变更。没有提交、标记 0.5 或推送。主线未改代码、上游、锁、包或历史项目。

## 构建和运行证据

- [源码](phase-0-5/source.log) 锁定 OpenUSD v26.11.1，96c1989167d2aaab5bd34627f32a321a6b79866b，归档核验 13038 文件。[OpenDCC](phase-0-5/verify.log) dev pin 270d2f69f8e74541662cb548473f9b0f62d7fdb0，tree 0c5685fd6dfaa937084b4925a460016e5919d0f1。未拉取或合并新版本。
- 正式 [usd-v26.11.1-ec284aa60e6c60ce](phase-0-5/identity.log) 为 EXEC/MX 双 OFF。原 0.4 MX 为 OFF/ON。新 [research-exec-v26.11.1-9923c78fa0f0d7af](phase-0-5/id3.log) 为 ON/OFF，安装 2777 文件。运行身份按配置散列，backend 另含插件、算法源码、二进制和编译清单。编译环境沿用 clang-14、C++17、libstdc++ ABI=1、-O2 -fno-strict-aliasing -DNDEBUG、CPython 3.12.16、TBB 2021.12.0、OpenSubdiv 3.6.1。候选 .lab/compute05/{build,sdk,lab,install}，14 个 SDK 编译 job，6 个探针 job。真实 [动态映射](phase-0-5/maps.json)、[ELF](phase-0-5/elf.json)、[ldd -r](phase-0-5/link.log)。普通 C++ 未载入 Exec，成像探针载入 execGeom、usdExecImaging，原 SDK 进程未载候选。
- 新增 ef、esf、esfUsd、exec、execGeom、execIr、execUsd、usdExecImaging、usdIrImaging、vdf。仅发现相关 Python ExecIr，没有 Python ExecUsd 请求路径。[源码与 API 矩阵](../docs/learning_notes/phase-0-5-openexec.md) 覆盖 execUsd、注册、Vdf、成像和绑定。CMake 构建仍关闭上游全套 tests。外部 CTest 直接编译 7 个锁定版 testenv 源文件，7 通过，0 跳过，0 失败，另有 24 个标准化 DOT 与 baseline 一致。[逐项结果](phase-0-5/probes3.log)。Recompilation、RequestExpiration 合计有 10 条 Applying predicate to invalid prim 诊断，返回码及图比较符合所测上游要求，诊断原因未归零。
- [失败记录](phase-0-5/failures.log) 保留 E02 VtArray 结果类型不受支持、E01 GfVec3f 迭代接口误用、E02 Clang 默认构造被删除、E02 模板符号未导出、E03 别名与注册时序冲突。首轮 SDK 在 1462.87 秒后失败，显式初始化两个 span 后增量构建 486.87 秒。探针链接再失败，两个 Vdf 实例化单元调整 visibility，重建 19.09 秒。无替换编译器或忽略未解析符号。[候选 overlay](../experiments/compute05/cache-view.cmake) 与 [差异](phase-0-5/cache-view.diff)。首轮 run.1j8ggxk9 虽退出 0，因 Tf 诊断作废。类型名与别名分开并显式先加载，脚本增加 stderr 拒绝规则。正式验收只取 run.vhcwc2lu。失败原因与修复边界见笔记。

## 同一请求的依赖实测

只读 job.snZrT0B7，原 SDK author.history 取得 /World/Props/Tile 的 R0 和 R1 并释放项目目录锁。独立 [R1 参数层](phase-0-5/r1.usda) 只有四角输入参数和固定拓扑，没有 authored points。A 为 2×1 m、tx=.25、level 6，B 为 1×.5、tx=0、level 1，Marker 权重 .25。Y-up，24 fps，默认时间。图为 width/height → P 四角 → L 局部框 → W 平移框，P 与拓扑、level → F 细分，weight → M 两倍值。B 同样请求 P/L/W/F。没有跨任务缓存。

[逐步原始计数与 oracle](phase-0-5/checked.jsonl) 及 [对照 trace](phase-0-5/trace.log)。同一进程 3359254、同一 Stage/System/request 1，A 先 P/L/W/F 后 B 同序，最后 M。表中列出的节点各增加 1，省略者增加 0。S0 之前计数全零，注册槽在 S0 结束为 1/1，之后未增加。S0 明确 Prepare 一次。编译/调度来自另一个开启 Trace 的相同步骤序列，逐步核实数值与计数相同。通知索引 0..3 为 A，4..7 为 B，8 为 M。初次值未订阅不产生失效通知。

|动作|A 局部 X / Y 半长|世界 X 区间|M|实际计算增量|失效索引|编译/调度|
|---|---|---|---|---|---|---|
|S0 初始|1 / .5|[-.75,1.25]|.5|全部九个|无|1/1|
|S1 不改|1 / .5|[-.75,1.25]|.5|无|无|0/0|
|S2 宽 3|1.5 / .5|[-1.25,1.75]|.5|A PLWF|0–3|1/1|
|S3 tx .75|1.5 / .5|[-.75,2.25]|.5|A W|2|1/1|
|S4 weight .75|1.5 / .5|[-.75,2.25]|1.5|M|8|1/1|
|S5 已有 unused 10→42|1.5 / .5|[-.75,2.25]|1.5|无|无|0/0|
|S6 高 2|1.5 / 1|[-.75,2.25]|1.5|A PLWF|0–3|1/1|
|S7 恢复四项|1 / .5|[-.75,1.25]|.5|A PLWF、M|0–3、8|0/0|
|S8 再读五次|1 / .5|[-.75,1.25]|.5|无|无|0/0|
|S9 重开|1 / .5|[-.75,1.25]|.5|全部九个|无|未追踪|
|S10 非法|无有效输出|无|无|见负测|独立进程|未追踪|

首次在空 session 层覆盖依赖项时，观察到 S2/S3/S4/S6 重新编译和调度。控制组先写同值 session 意见，再执行完全相同编辑，只在 S0 编译和调度。两组各 13 次 Compute，回调增量完全相同。结果证明本图局部复用，不能推导所有值变动都免编译。S7 有重新计算，未观察到历史值自动去重。实际通知区间含 default 和全时间。见 [网络](phase-0-5/network.dot)。

独立时变实验 Default、t1、t2、t2 对应宽 2、2.5、3.5、3.5。两次换时通知均为 0–3，仅 A PLWF 重算，重复 t2 无通知或新增求值。[结构实验](phase-0-5/structure.jsonl) 停用 B 使请求过期，通知 4–7，恢复后 request 2 仅 B 四节点再算。S9 新 PID 3359270，冷 Compute 1329.828 µs，初始 A 文件与 S0 字节相同。

[普通 C++](phase-0-5/plain.jsonl) 与插件共用 kernel05，CMake 从冻结 0.4 geometry.cpp 按 SHA 校验提取 Far Catmark CPU 函数。Python 独立解析四角及框。9 步 × 两 Prim 数组与索引逐字节比对，检查有限性、全索引、边界、面积、绕序与法线。A 4225 点/4096 面，边界 256，S0 面积 1.355691 m²，S2 为 2.033537 m²。B 9 点/4 面。四角数值精确，单精度细分极值容差 1e-6 m。只验证平移、单 quad、EDGE_ONLY。没有把框的控制点范围当成细分后 extent。

## 输出与成像

候选按小端写出 116244 字节的局部几何。原 SDK writer 用实际拷贝结果写 /World/Props/Patch，四边形、uniform +Z normals、vertex st、显式 subdivisionScheme=none、extent、蓝色 UsdPreviewSurface 与不同的绿色 displayColor，单独加一次 translate。默认时间、无外部依赖。S0、S2、S3 每个 163445 字节。S2/S3 的局部数组相同，S4 的 Marker 改动也不改变数组。原 SDK 和候选分别在新进程逐元素、类型、变换、绑定和闭包核验，[6 次 usdchecker](phase-0-5/checker.json) 均 Success，无校验 warning。两端独立重导的文本语义均同原件，互相重导的字节相同，但每份重导与其输入的字节摘要不同。保留 [原件清单](phase-0-5/manifest.json)、[原 SDK](phase-0-5/base.out)、[候选](phase-0-5/candidate.out) 各自摘要，不重写历史。

|路径|状态|证据与边界|
|---|---|---|
|A request|PASS|真实计算值可提取，原始 points 无 authored opinion 且 Get 无值|
|B direct_builtin|PASS|[官方工厂实测](phase-0-5/direct.log) 直接读 xform 和 reset，平移 .25 → .25 → .75，无 GL 渲染主张|
|C direct_custom_mesh|BLOCKED|本版本默认适配器 UNSUPPORTED。S0/S2/S3 只有 xform，computedPoints=0。需自定义 primvars、拓扑、extent、失效映射及成像验证|
|D product_host_direct|BLOCKED|正式锁 EXEC OFF，没有该插件链。未替换产品测试|
|standard_usd_bake_viewport|PASS|原发行 OpenDCC，HdStorm，NVIDIA 实际帧。重开标准文件，未验证实时自动刷新|

固定 /World/Cameras/Top，位置 (.25,0,12)，960×540。已查看 [S0](phase-0-5/S0.png)、[加宽](phase-0-5/S2.png)、[平移](phase-0-5/S3.png)、[返回](phase-0-5/return.png)。蓝色平滑片变宽、右移、恢复。每 4 px 采样，蓝比红高 40 的样本为 2979/4468/4471/2979，跨度 340/512/512/340 px，质心 X 479.60/479.78/573.48/479.60 px。局部 X 极值 ±.916748 → ±1.375122，Y ±.458374。每次重开核对文件、4225 点、绑定、extent、xform 与 root 未脏。[读回数据](phase-0-5/viewport.json)。

## 来源与失败

[旧 R0](phase-0-5/result-r0.json) 与 [当前 R1](phase-0-5/result-r1.json) 分开求值。两者局部相同，世界 X 分别 [-1,1]、[-.75,1.25]。与真实 author.read 的 current=1、闭包和旧 Build ID 比较，R0 标 STALE。8 个原项目文件摘要相同，未调用正式发布。旧 Gateway 对临时合成异构索引返回 BAD_PROJECT，原索引与测试副本均未变。RPC 64 KiB、旧层 16 KiB、索引 4 MiB 保持原限制，按任务传文件引用。无通用 CAS、跨进程缓存或安全沙箱保证。

[负测](phase-0-5/negative.json) 有十类非法 fixture，各退出 2。运行中负宽触发四个 A 节点错误槽，整帧拒绝。另测 [普通核六个拒绝](phase-0-5/invalid.log)、绝对/穿越/软硬链接、目标变动、摘要/大小/schema 错误、空或截断、超预算、重复任务、来源和身份不符。负测按 E03/E04/E11/E12 区分类型、拓扑、数值预算与上下文。实际 load 超过 100 次 Far 后发 SIGTERM，另一次等待 50 ms 超时后 SIGKILL，退出 -15/-9，约 .144/.195 s，均无有效输出，新任务与 S9 字节一致。测的是进程级取消，无单次内核抢占保证。

## 性能与共存

同一 R1，逐进程冷启动，预算 1/4/不设，每种执行器每档独立三轮，轮换顺序。每轮 cold 1 和四种热操作各 30，27 个进程共 3267 行。先核数值和实际节点集合，再汇总。不启用详细 Trace，保留原子计数、通知、结果提取。计时含编辑与内存转换，不含逐行 JSON、散列和磁盘输出。Python 普通计算含解析、同核 ctypes 及输出复制，独立 oracle 的期望不依赖 ctypes。表为 wall µs，每格 90 样本最近秩 p50/p95，RSS 为三进程峰值最大 KiB。完整 [统计与进程 CPU](phase-0-5/bench.json) 和 [原始计时](phase-0-5/timing.csv)。

|预算/实测峰线程|路径|不变|宽|平移|Marker|RSS|
|---|---|---|---|---|---|---|
|1/1|Python|754/810|755/876|780/1004|778/905|116632|
|1/1|普通 C++|551/706|579/778|579/695|595/681|37972|
|1/1|Exec|4.7/5.7|660/775|21/42|20/37|43872|
|4/5|Python|829/919|874/976|890/994|846/924|117560|
|4/5|普通 C++|722/772|742/899|746/824|747/793|39144|
|4/5|Exec|9.9/20|817/942|31/57|32/52|45836|
|默认/17|Python|785/854|807/897|839/891|820/883|121248|
|默认/17|普通 C++|676/719|688/745|687/717|687/753|42628|
|默认/17|Exec|12/24|919/1441|41/77|38/63|59524|

预算 4 冷启动仅 3 例，不算分位数。Exec setup 24.55–26.19 ms，含插件发现与加载 14.06–14.83 ms；构建请求 35–46 µs、Prepare 1.32–1.52 ms、首次 Compute 1.39–1.53 ms。普通 C++ 首次工作 1.06–1.20 ms。预算 4 不变时 Python 读值、解析、Far 桥调用、复制中位数分别 43.52/21.90/746.36/12.27 µs。普通 C++ 读值 10.15 µs，Exec Compute 5.65 µs、取出 3.62 µs。S0 单次写 A+B 文件约 507 µs。进程壁钟包含装载、输出和退出，线程按 2 ms 抽样。简单任务增加线程并不保证加速。专业核必须重算时图开销可见，复用才有明显收益。

### C52 控制变量复测

保留 [0.4 原失败](phase-0-4/timeout.jsonl)，当时面板在 author.publish 超时。此次所有编译结束后，每轮独立新项目，Gateway 15 s、面板 17 s、应用 60 s 不变。每轮 12 个 reply，含预期 NOT_OWNER 和 REVISION_CONFLICT，rebase 后发布和 rollback，最终 current=3。后台各独立进程，预算 4、观察到 5 线程，持续交替宽度。每 100 ms 观察 GUI/负载进程，GPU 每秒全设备采样。下表为 Gateway metrics.elapsed_ms，心跳为各请求期间 50 ms pulse 计数之和，非完整 UI 端到端耗时。[实测事件与资源](phase-0-5/gui.json)。

|后台数|两次成功发布 ms|冲突 ms|回退 ms|心跳|GUI CPU s / 峰 KiB|设备 GPU 峰 % / MiB|
|---|---|---|---|---|---|---|
|0|527.67 / 562.17|511.19|540.44|164|6.61 / 586088|45 / 705|
|0|497.82 / 532.76|548.80|522.45|178|6.64 / 585248|10 / 558|
|0|434.59 / 545.94|507.18|509.37|164|6.63 / 595952|11 / 558|
|1|645.11 / 663.03|648.43|670.42|220|8.05 / 607152|27 / 558|
|2|702.75 / 715.65|710.27|726.96|237|8.83 / 591244|19 / 558|

单 worker 已记录 37900 次循环，双 worker 分别 35200、35300 次。双 worker CPU 63.03/63.44 s，峰值 52980/52368 KiB。每项负载验证进度后由 driver 终止。已查看基线和双负载时的选中、预览、发布、冲突与回退截图。五轮无非预期错误或超时。与空闲相比受压时延迟增加。未同时复现 0.4 编译负载，无法把原因归给编译、IPC、锁或线程池。不能据此宣布修复，0.6 应保留交互预算、限制后台并发并记录排队与各段耗时。

## 回归与验收

[完整回归命令](phase-0-5/regression/commands) 共 20 项，均符合预期。第一轮外层进程收到 SIGTERM、状态 143，只有九个进度标记，原因未确认，作废。独立新目录全量重跑 [178 passed](phase-0-5/regression/full.log)，原 167 加 [新 11 项](../tests/test_compute05.py)，0 fail、0 skip，68.48 s。真实 C++、上游、GUI 为另外的实验。v1 replay、headless、真实 Studio 选中和编辑画面、v2 headless 五轮、独立项目 GUI 冲突和回退、历史 R2 和 layers 摘要、native-stress 0 均通过。stress 0 不计长时间压力覆盖。

[旧几何](phase-0-5/regression/geometry.log) 实跑成功。[原 SDK 的 MaterialX discovery](phase-0-5/regression/discovery.log) 按预期退出 2，普通 Preview 可见红蓝色块。[独立 MX 候选](phase-0-5/regression/candidate.log) 成功，已看红蓝纹理及平色对照，振幅对照平均绝对差 15.669。未联编。旧 OpenDCC、Qt/PySide6/Shiboken 6.8.3 及 native 锁复核，无候选注入。[原发行](phase-0-5/regression/release.log) 0.3.0 stage、TGZ、DEB 各 5283 文件/608985797 字节，均在 smoke 后复核，未重新打包。0.4 交付 110 项摘要、native/source 及 105 项本地证据仍匹配。

**阶段研究 Gate 16/16 PASS。** E60 评价调查是否完成，直接支持范围按上表分列。研究完成不构成上线批准。

|Gate|判定|本次验收依据|
|---|---|---|
|E50|PASS|111 路径选择性冻结、tag、原资产及用户编辑保护|
|E51|PASS|官方版本矩阵、[ADR](../docs/decisions/phase05-dcc-platform-boundary.md) 与 [架构](../docs/architecture/COMPUTE_ARCHITECTURE.md)|
|E52|PASS|候选配置、双修复、实际 ELF/映射、7 个对象 ldd -r|
|E53|PASS|上游 7/7、24 份图，保留 invalid prim 诊断|
|E54|PASS|独立 codeless schema、动态插件、Python 与 C++ 核对|
|E55|PASS|同一请求 S0–S8，失效通知、计数及两组追踪|
|E56|PASS|时间、停用、恢复、请求过期、新进程 S9|
|E57|PASS|真实 Far 调用、A/B、全数组与几何约束、非法输入|
|E58|PASS|原 SDK 写、双端读、6 次校验，原件未变|
|E59|PASS|四次 Workbench 实际帧与数字测量，未发布|
|E60|PASS|直接调查 A/B 成功，C/D 有明确阻塞|
|E61|PASS|路径、完整性、身份拒绝、R0 stale、R1 current|
|E62|PASS|三档、三轮、同核、进程级取消/超时/恢复|
|E63|PASS|三轮空闲、单和双后台各一轮，无超时，仅限本次负载|
|E64|PASS|全量回归、实际旧渲染、发行、历史输入和上游复核|
|E65|PASS|锁、重放、证据清单、采用范围、未验证项与停止点|

## 采用矩阵与后续边界

|场景|建议 / 负责人角色|依据与缺口|
|---|---|---|
|简单参数几何、局部/世界框和分析|普通函数为基线，交互重复查询有限试用 Exec / Geometry|冷成本和宽度编辑高于直接调用；重复、平移和独立分支有复用收益。只测小图|
|OSD / libigl / Embree|仅 OSD 有限试用，后二者保持 0.4 普通路径 / Native Compute|已桥接 Far。未在 Exec 中测 libigl、Embree 的所有权和线程调度|
|Hydra、交付|采用标准 bake，直接 Mesh 后置 / Imaging|双读和重开可见，需补 adapter、dirty 与实帧才考虑直接路径|
|MaterialX|独立候选 / Shading|材质有自身图语义，除非几何真依赖材质驱动量，否则不得使局部细分失效。联编、发现顺序、ABI 和发行待测|
|动画|限时变纯值试用 / Animation|ChangeTime 有证据；复杂插值、蒙皮和多帧成本仍未知|
|Newton / Warp|0.9d 专项 / Simulation|时步、初态、约束、检查点、失效重放、GPU 和取消独立管理|
|OVRTX / Cycles|0.6R 专项 / Render|同一 Stage 做隔离 A/B，审核许可、驱动、显存、AOV 和恢复，用户选一个|
|运行、发布与维护|0.6 设计输入 / Runtime 与 Authoring|系统丢失即冷启动。按 owner 序列化，CPU/GPU 限额，快照恢复，预期 revision 短锁与显式迁移。需持续重放上游和两个编译修复|

Adopt 需多图规模、联编、旧项目显式迁移、插件时序和发行回归都可维护。当前选 Limited，仅保留隔离的纯几何实验与显式 bake。若升级后正确性、注册或维护成本失控则 Defer，暂停该方向并请用户确认普通执行器方案。无论哪条路线，都要保留原项目、用户 override 和回退能力。0.6 应先确定协议、构建、算法三种身份及审批/CAS 契约，细节见架构文档。Extension Host 与 Harness 职责、GPU 资源和许可证入口见 ADR。

|方向|状态|
|---|---|
|Native Mainline / Unified USD Core|PASS / PASS，原构建与协议|
|Storm / 普通计算|PASS / PASS，限本次覆盖|
|OpenExec candidate|PASS，隔离有限试用|
|OpenExec custom Mesh direct / 原产品 direct host|BLOCKED / BLOCKED|
|MaterialX candidate|PASS，原独立候选；与 Exec 联编 NOT_RUN|
|OVRTX / Cycles|NOT_RUN / NOT_RUN，本阶段未进入 0.6R|
|Newton / Warp|NOT_RUN / NOT_RUN|
|正式 Harness / Phase 1|NOT_RUN / NOT_RUN。旧回归不构成新产品集成|
|0.6 正式发布与迁移 / Film|NOT_RUN / NOT_RUN，Film 后置|

## 重放与停止点

[重放脚本和前置条件](../experiments/compute05/README.md) · [本次命令与退出码](phase-0-5/gates) · [耗时](phase-0-5/times) · [进程信息](phase-0-5/processes.json) · [全部新增路径](phase-0-5/delivery) · [轻量摘要](phase-0-5/checksums.sha256) · [本机大文件定位](phase-0-5/local-files.json)。在仓库根执行 `sha256sum -c reports/phase-0-5/checksums.sha256`。清单列出自身和摘要文件，摘要不自哈希。大文件包含原始 trace、性能、maps、构建日志、编译和链接命令、截图及失败证据。只在原机复核其字节，独立重跑用新任务目录。

至此停止。请审核 0.5 及 Limited 选择，是否允许后续启动 0.6 由用户决定。未开始该阶段，未建立新产品注册、正式发布或渲染/物理运行时。
