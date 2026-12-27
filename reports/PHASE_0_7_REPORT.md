# Hitchcock Phase 0.7 · Geometry SDK 候选审核

**PHASE_0_7_CANDIDATE_PASS · LIMITED**
**READY_FOR_REVIEW=true**

建议进入独立合并审查。当前为本机、单用户、已登记合成场景的候选。没有合并、推送、创建发布标签或启动下一阶段。

## 审核范围

- 正式分支 integration/opendcc-phase0 与 origin 跟踪均为 `c54efcc1996c7472e377f3a5cec883854ed2f944`，树 `d598a5f7c2cfd66c6c8fead22cd214c352f065ff`。phase-0.6B.1 的 annotated tag 对象 `ddb6f47920040908825b89c6355ef892ee843901` 指向该提交。CB108、109 回执通过，1992 个归档文件及 879 个退出证据重算一致。历史差异按当时源码核验。
- 候选 feature/phase-0.7-geometry-sdk，实验根为原仓库 .lab/phase07.eMbC4Rkh，候选在其 worktree。已测提交 `53ec8cb66a7208d021d3a72bec2bc936b210d946`，树 `ec3a87a4016e54180dea725f4e01bb234b36feb4`。预登记 3bca825，值和原生实现 155be90，受管与 UI 7a0edf0，回归及组合实验 53ec8cb。归档只增加证据和文档，最终 HEAD/tree 见实验根 exit.json，避免清单自引用。
- 主线 Geometry SDK 在以下范围通过。Cycles 为 HdCyclesPlugin CPU 小样通过，默认传感器深度、MaterialX、sRGB、运动模糊等历史失败保留。OpenExec 本次 NOT_RUN，保留历史 LIMITED，默认 ordinary.cpu。
- [测试计划](phase-0-7/test-plan.json) · [逐门证据](phase-0-7/gates.json) · [候选源码范围](phase-0-7/source-identity.json) · [保护](phase-0-7/baseline-and-protection.json) · [已知限制](phase-0-7/known-limitations.md)

## 15 道 P0 门

|Gate|结果|本轮可复查的依据|
|---|---|---|
|G701|PASS|正式提交、树、回执、用户 6 个文件、标签和历史保护一致。两组 329442 与 25385 项清单存在重叠，不相加|
|G702|PASS|97 个旧 ID、61 缺口双向关系，10 类 OpenDCC 源码、安装与符号审计。未开启新编辑器|
|G703|PASS|22 个纯值入口分别调用三次，摘要稳定。原 v3 限五个 World ID，权限、形状、资源、过期请求拒绝|
|G704|PASS|1 × 0.6 m、角半径 .1 m、高 .2 m 放样为 160 点 82 面，体积 .1182428903 m³。离散圆柱、圆锥、弯管及两种非沙发软壳|
|G705|PASS|Eigen/libigl 边界与面法向，双边界环和独立分量。凸面投影、逆转置、反向、重复、孤点、非流形和蝴蝶面负测|
|G706|PASS|线性 refine 保点和缝线。Far 立方体 0/1/2 级 V/F 为 8/6、26/24、98/96，单面边界首点 .125/.125/0。半锐和锐边、双重 bake 拒绝|
|G707|PASS|历史 seam 精确，场值误差 ≤2.23e-16。坐垫实际边环细分前后等弧针迹一致，局部掩码外点保持|
|G708|PASS|planar、按 profile 展开及旋转。受管 322 个 st 值、480 个角索引，独立重读，错误索引和零 UV 面积拒绝|
|G709|PASS|Embree 双物体、更新、内部、边缘、miss、有限遮挡，种子 707 的 100 条射线独立线性系统对照。三档性能|
|G710|PASS|box、sphere 包含率 100%，已有 0.6B verify_patch 七项实测，未知值保留，另测 Genesis CPU 一步|
|G711|PASS|两种单位项目各 2 个 profile，分别执行创建、变形、拒绝、撤销和重做。真实 receipt、CAS、复用原层集合、独立 USD 复核|
|G712|PASS|两个 Qt6 真窗口，各 8 次提交，与 direct 项目逐版本一致，独立重开。旧 UI、竞态、故障、满额、legacy 宿主通过|
|G713|PASS|同一只读合成 USD 上的软包和工业件，两条实际渲染路径，另有控制笼与 bake 对照，Support 摘要贯通物理|
|G714|PASS|原 349 项及新增 60 项，独立检查 409 个唯一用例，0 失败、错误、跳过|
|G715|PASS|候选冻结并独立复核，清单和本地退出记录留存，正式合并审核待用户决定|

## 发现与调用

[API 和运行示例](../docs/sdk/GEOMETRY_SDK_API_REFERENCE_0_7.md) · [全量兼容矩阵](../docs/sdk/GEOMETRY_CAPABILITY_MIGRATION_0_7.json) · [架构](../docs/architecture/GEOMETRY_SDK_ARCHITECTURE_0_7.md) · [重放指南](../docs/sdk/GEOMETRY_SDK_TESTING_GUIDE_0_7.md)

所有新增值入口为 ordinary.cpu 0.7.0、derive、tool=false。表内用短名，完整 ID 为 geometry.短名@1。历史 ID 为线索，没有别名重定向。新增独立 Stage 只读入口为 0，读取沿用 world.inspect。另有两项 review+publish 受管操作，未增加任意文件入口。

|类别|运行时短名|关联历史 geo.*|
|---|---|---|
|值及坐标 4|meshdata、curvedata、frame、normal_transform|mesh.create 的值边界，坐标为新合同|
|轮廓与曲面 7|outline、bezier、loft、revolve、padded、frames、sweep|contour.round、curve.cubic、surface.loft/revolve/padded、core.form、curve.transport/sweep|
|拓扑与细分 4|analyze、igl、far、refine|surface.subdiv、mesh.refine、binding.remap 的有限子集|
|字段和属性 5|field、deform、seam、chart、uv_metrics|field.fade/pressure/fold/apply、curve.stitch、seam.bind、uv.metrics|
|空间与代理 2|trace、proxy|新增能力，未将旧 DCC 的 BVH 当作 RTC|
|受管写 2|create_profile_mesh@1、deform_mesh@1|新合成授权限定，原 create_box@1 语义保留|

已锁 SDK usd-v26.11.1-ec284aa60e6c60ce，Python 3.12.16，NumPy 1.26.4。GCC 12.3、Ninja -j2，Eigen 3.4.0 EIGEN_MPL2_ONLY、libigl 2.5.0 MPL2 头文件，OpenSubdiv 3.6.1 CPU Far（修改版 Apache 2.0）、Embree 3.13.5（Apache 2.0）、SDK TBB 2021.12.0。实际 SHA、许可文件、ELF 和构建记录见[依赖](phase-0-7/dependencies.json)。[OpenDCC 矩阵](../docs/sdk/OPENDCC_GEOMETRY_REUSE_MATRIX_0_7.json) 区分了宿主符号和授权。TopologyCache、HalfEdgeCache、MeshBvh、PointCloudBVH 与 CreateMeshCommand 有宿主实现。无直接独立 Python 写授权。Bezier、Sculpt、UV editor、paint primvar、point instancer 工具开关仍关闭。

## 真实小样与消费

旧工程 9 项验证独立于 409 项，黄金数组 SHA-256 为 efeddb2be52cd7f9af1cffbdc68a4a024e08ec6097ca90142dcc2b5e7b98cddd。轮廓、贝塞尔公共区间、四边细分点和面、环与针迹误差为零。0.6 × 0.5 × 0.15 m 软包测试最大坐标差 8.33e-17 m，面序一致。旧配方本身没有移植。历史项目缺少可靠 HEAD，按只读源码摘要核对。

实际坐垫 574.3 × 700.4 × 159 mm，3282 点、3280 四边面，闭壳体积 0.0588285 m³。座冠 .450 m，扶手顶 .650 m，靠垫剪切后倾 10°。2/3/4 座布局宽 1.6167/2.2/2.7833 m，净缝均 9 mm。缝宽与针距分别计算，边环 266 针，实际针距约 9.00635 mm。非沙发件包括独立变形的双立柱、弯管、支撑箱及 13052 三角形的旋转容器。两种单位按 (x,z,-y) 和厘米缩放核对。管件外包盒是壳体体积的 3.827 倍，只适合作粗筛。

|真实 Storm|真实 HdCycles CPU，8 samples|
|---|---|
|![Storm 小样](phase-0-7/images/storm-coupon.png)|![Cycles 小样](phase-0-7/images/cycles-coupon.png)|
|![Storm 控制笼与烘焙](phase-0-7/images/storm-pair.png)|![Cycles 控制笼与烘焙](phase-0-7/images/cycles-pair.png)|

320 × 180，同份派生研究场景，未发布。左侧软包和右侧工业件跨后端轮廓 IoU 分别为 .9790 和 .9340。第二行左为控制笼、右为显式 bake，IoU 分别为 .9260 与 .9858，最大边界差 4 px。控制笼显式选择 Storm 1.2。已查看原图。Cycles 图为原始线性 RGB 的显示预览，原始 color/depth/normal/primId/instanceId 另存，有限性和形状检查不保证物理深度或实例语义。十个 mesh 中 CPU 帧仅出现九个非背景 primId，细小包边可能被遮挡，未做逐针可见性声明。

Support 源摘要 a408f570e643c6d20535d49337e25ede95788994ae09f66e5de891d2f62da2c2。0.5 × 0.25 × 0.125 m 右手 Z-up 箱体，代理相对体积 1。原 verify_patch 检查尺寸、中心、覆盖、代理中心、质心、质量及惯量。独立 box-v1 以同一外形、显式 2 kg 跑 Genesis 1.7.0 CPU 一步，1/240 s 后竖直速度 −0.040875003 m/s，解析 −0.040875。没有给视觉样本猜测密度或施加物理意见。

## 交互与性能

![上排 Y 米，下排 Z 厘米，依次为创建、顶部抬高、移动另一对象](phase-0-7/images/frames.png)

两组窗口均通过确认取消、局部抬高 .20 m、原生 Move、可见性和 Undo/Redo。左侧外包投影最大偏差 4.2784 px。Y/Z 的心跳最大间隔分别 889.85/732.53 ms，确认 p50 分别 2.286/1.932 s，p95 为 2.937/2.559 s。三次切换故障验证旧 Stage 保持及同 PID 只读恢复。旧拖动实验检查匿名层所有权、独立 session 意见、外部提交冲突。18 次写入达到 39 层后拒绝第 19 次写入，恢复仍可用。

1k/10k/50k 三角搭配 100/1000/10000 射线。热批十次，整体 p50 约 .086/.355/2.647 s。最大档原生建树与射线 p50 约 12.72 和 8.68 ms，主要成本在 Python 验证、搬运和进程启动。三次冷批及各档 p95 见[性能](phase-0-7/latency-and-resources.json)。UI 与慢操作样本有限，未达到实时大网格编辑。实验目录约 3.7 GiB，剩余约 78.6 GiB，进程峰值约 1.56 GiB。系统采样未扣除其他用户进程。

[JUnit 分组](phase-0-7/test-results.json) 为 236 + 31 + 29 + 22 + 15 + 12 + 4 + 60。另有真实进程、USD、渲染及模拟实验，未重复计数。[首次失败与修复](../docs/learning_notes/PHASE_0_7_GEOMETRY.md) 包括共线耳、轴向边界、CMake、只读层与启动入口。没有删除原始失败或放宽阈值。

P1 的最近点、附加 UV chart、多类型控制笼、细分 faceVarying 传递、增量缓存和额外代理均 DEFER，CPU 单步 DONE。下一阶段可消费稳定路径、源摘要、显式插值、st 及其索引、法线、crease 与点位置。需要单独解决 UV 重叠策略、颜色空间和传感器深度等限制。未经审核和授权不启动 0.8。
