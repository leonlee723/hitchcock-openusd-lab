# Phase 0.7 Closeout · LIMITED 合并树快照

C701–C708 已通过。C709、C710 在本次归档时为 NOT_RUN_PENDING_MAIN_EXIT。正式结论以本机 `.lab/phase07-closeout.MDq3DmXQ/git-exit/main.json` 与 `remote-receipt.json` 的独立校验结果为准。只有确认正式主干、annotated tag 与原子推送三者一致后才可交接。未启动 0.7.1。

## 版本与保护

主线基线 c54efcc，旧候选 f400e65，旧实现 53ec8cb。本轮实测实现 8eed6bb7b5967070c5e8350ddf777e75ccaaa55a，树 bd5658834b05f84c4ea4775e0a06d06fc091edae。后续仅文档提交 85936a71750d027146b11289a717c3a3f85b520e。双亲合并 6044f19ca71f93e605cc14f057a2a181cdc64eab，父提交依次为 c54efcc1996c7472e377f3a5cec883854ed2f944 和 85936a71750d027146b11289a717c3a3f85b520e，树 1c745b152ea9bf9c4c36bdf9a1ef7e5a586d0680。本报告归档提交仅含 docs/reports，正式路径复验应精确采用该提交。没有重写历史分支、旧授权或调整金样本。

原 1,796 个本地工件、67 项跟踪校验、52 个唯一门槛日志、409 个 JUnit 身份已复核。保护检查另覆盖 25,385 个关键文件、329,442 个旧清单条目、0.6B.1 exit 和用户现场。原有 7 份未提交文件保留。旧 Blender Lab 9 项只核验历史源、XML 和 golden.npz，未运行 Blender。

## 可重建的几何任务

旧工作树的临时 ELF 曾限制独立复现。现在从正式注册表定位 geometry-native-cpu，使用 bash scripts/geometry/prepare.sh 和 bash scripts/geometry/probe.sh。在空树编译与旧候选相同的目标，独立输出在每树 .lab/geometry-runtime/v1/geometry07。实测 SHA-256 为 `07fab4b0b907c6a5f0f11309ff6d51b03d2a27bf4ec25b917ad21bd283f28ad7`。hardening、合并树以及隔离 managed 工作树分别编译成功。旧锁内容原样保留。新锁登记来源、许可、头文件树、工具与 SDK。实际 maps、readelf、ldd、worker 及 NumPy 来源见各树 logs/probe 与 logs/worker。

SDK usd-v26.11.1-ec284aa60e6c60ce，ABI cpython-312-x86_64-linux-gnu，SDK CPython 3.12.16、客户端 3.12.12、NumPy 1.26.4、GCC 12.3、Eigen 3.4 与 libigl 2.5 的 MPL2 子集、OpenSubdiv 3.6.1、Embree 3.13.5、TBB 2021.12。两个工作树的 World 与 provider 身份完全一致。授权只对新项目签发。固定的五个 v3 wire 请求、97 个历史 ID 和 61 个缺口保持原意。22 项 derive 均做三次调用，只有限定 profile 的创建和顶环形变是新增受管写入。没有新增算法、通用 UI 或任意 Stage 权限。

## 实测结果

|指标|hardening|merge-review|
|---|---:|---:|
|命令数|64|65|
|唯一测试|425|425|
|失败 / 错误 / 跳过|0 / 0 / 0|0 / 0 / 0|
|实测原始证据字节（阶段子集）|19739446|19771464|
|单任务峰值 RSS KiB|1639124|1645012|
|1k / 10k / 50k 三角形热批 p50 秒|0.073 / 0.339 / 2.364|0.079 / 0.323 / 2.367|
|Y / Z 心跳最大毫秒|811.5 / 723.4|909.1 / 744.1|
|Y / Z 确认 p50 秒|2.019 / 1.908|2.116 / 1.901|
|四个轮廓 IoU|0.9260 / 0.9858 / 0.9790 / 0.9340|0.9260 / 0.9858 / 0.9790 / 0.9340|
|Genesis CPU 秒|123.58|118.0|
|一步竖直速度 m/s|-0.040875003|-0.040875003|

每树回归含 236 个 core、31 个渲染合同、29 个渲染 closeout、22 个 World、15 个运行时、12 个 managed、4 个入口、60 个几何与 16 个新身份测试。重复工作树不增加唯一数。完整节点见 test-plan.json。每个性能批次为三次冷启动和十次热样本，原热批 p50 为 0.086 / 0.355 / 2.647 秒。采样期间最少空闲 71.95 GiB。逐项时间、RSS 和 p95 见阶段记录。

- 主线通过本轮范围。圆角 Loft 160 点、82 面、0.1182428903 m³，软包最大误差 8.33e-17 m。真实 libigl 环与法线、Far 的 8/6、26/24、98/96 和 RTC 命中、漏射及源面映射均验过。原 UV、缝线、代理、控制笼与 bake 合同保持。Y 米 24fps 及 Z 厘米 30fps 各完成八次窗口提交，对照独立 typed Session，重开、取消、撤销重做、切换故障和竞态均检查。旧工具栏到 revision 9，容量项目第 19 次普通写被拒，undo/redo 后到 20。历史宿主只用隔离场景。
- 物理数据交接保留未知值。Genesis 对同源 Support 另设 2 kg、dt 1/240 s，理论速度 −0.040875 m/s。仅验证一步，无新 GPU 或连续仿真结论。
- Cycles 的 HdCyclesPlugin CPU 小帧与 Storm 两个 320×180 视图已对照。轮廓 IoU 大于 0.8，边界差小于 5 像素。原始 AOV 和来源哈希在 assets 目录。低采样噪点可见。默认 sensor depth、MaterialX、sRGB、motion blur 的历史 FAIL 保留，CUDA / OptiX 本轮 NOT_RUN。
- OpenExec 本轮 NOT_RUN。未覆盖正式打包、跨平台、任意项目编辑、复杂绑定和实时大网格。

## 失败、复现与交接

初次清单引用计数、保护外层终止、新探针精确浮点比较和脚本输出重名均保留日志。详见[学习笔记](../docs/learning_notes/phase07-closeout.md)。初次 hard 的部分工作不计入最终验收。hard2 与 merge 各自完成全部项目，未放宽旧断言。受控运行从[正式指南](../docs/sdk/GEOMETRY_SDK_RUNTIME_GUIDE_0_7.md)开始。后续 UI 的类型、单位、分组、选择、preview 与取消约束见[决策](../docs/decisions/phase07-closeout.md)。

[门槛表](phase-0-7-closeout/gates.json)按名称关联[命令和版本](phase-0-7-closeout/git-and-identity.json)。[本地清单](phase-0-7-closeout/local-artifacts-manifest.json)以主工作树为根，记录各文件大小及 SHA-256。[交付清单](phase-0-7-closeout/delivery-manifest.json)覆盖本轮源码与报告，排除自身与外层校验文件。最终提交与远端回执独立存储，避免自引用。
