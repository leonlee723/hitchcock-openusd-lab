# Phase 0.4 · 专业计算能力审计与验证

2026-12-24，Ubuntu 22.04 x86_64，本机研究验收，等待用户确认。阶段结论见下表。**建议把批量数值计算留在独立 CPU 进程，USD Core 管输入版本和标准结果，工作台负责交互与预览。** 小样本已证明这条路径能从权威版本读网格、执行专业算法并在 Workbench 验证结果。它不具备通用资产发布权限。

[完整重放步骤](../experiments/compute04/README.md) · [命令与退出码](phase-0-4/gates) · [失败摘录](phase-0-4/failures.log) · [能力地图](../docs/sdk/CAPABILITY_MAP.md) · [候选合同](../docs/architecture/COMPUTE_CANDIDATE.md) · [学习记录](../docs/learning_notes/phase-0-4-compute.md)

## 逐项验收

下列运行名称对应 gates 第一列，除明确列出的负例、首轮失败外，通过项均为退出 0。结果仅覆盖列明的本机实验。

|Gate|状态|证据与边界|
|---|---|---|
|C40|PASS|hashes、verify、identity、old、regression、base、basegui、freeze、hashes2、layers。0.3 已冻结，旧安装读历史 R2，发布和回退实测|
|C41|PASS|catalog、blender、index2、checkAudit。97 ID、61 Gap、58 份文件摘要。历史等价验证均未冒充通过|
|C42|PASS|build4、viewport3、pilot3。[源码、包与选择](../docs/sdk/COMPUTE_DECISIONS.md)，C++ 拓扑和 BVH，GUI 命令、绑定和撤销重做，pxr 读写|
|C43|PASS|verify、build4、prepare、preNative。[实际编译、依赖和许可证摘要](phase-0-4/native.json)，未更改产品 ABI|
|C44|PASS|build4、times、repeat。边界、解析法线、退化及越界拒绝。仅规则样本|
|C45|PASS|build4、pilot3、viewport3。Catmark 开面、闭合、折痕与六级 bake，实际视口|
|C46|PASS|[stress](phase-0-4/stress.log)、[times](phase-0-4/times.log)。原生射线与 OpenDCC 正反例，未测一般最近距离|
|C47|PASS|[mx2](phase-0-4/mx2.log)，三组文档重开、类型和连接、失效连接负测|
|C48a|PASS|[preview2](phase-0-4/preview2.log)，原 SDK UsdShade 和 Storm 红蓝对照|
|C48b|PASS（候选）|resume、featureID、render、featureMaps。Sdf 打开 .mtlx，Sdr 发现三个节点，实际相对引用、连接和绑定。原构建未启用|
|C48c|PASS（候选）|红、蓝、零幅度实拍与数值对照，图中无通用 fallback 连接。未将候选接入原 Workbench|
|C49|PASS|[pilot3](phase-0-4/pilot3.log)、[viewport3](phase-0-4/viewport.json)。新进程、双 usdchecker、Workbench 截图、原项目哈希|
|C50|PASS|[negative](phase-0-4/negative.log)、tests04b、repeat。大文件只传引用，错误未发布，外来身份拒绝|
|C51|PASS|[普通计算合同和 0.5 输入](../docs/architecture/COMPUTE_CANDIDATE.md)，未启用 OpenExec|
|C52|PASS（复测）|full、replay、smoke、smokeGUI、author、authorGUI2、stress、native、release、featureMaps、compat2。并行编译时一次 GUI 超时，单独运行通过|
|C53|PASS|[交付清单](phase-0-4/delivery)、[源码与证据摘要](phase-0-4/checksums.sha256)、[后端和沙发 backlog](../docs/sdk/COMPUTE_DECISIONS.md)。无正式注册或产品切换|

## 冻结与回退

进场分支 integration/opendcc-phase0，HEAD 为 phase-0.2 的 `ba12aab127e0aa454b9261a512a934090c2fe985`。索引为空，工作树含 0.3 交付与无关编辑。先复核 19 条源摘要、历史证据、旧层、发行件和原生锁，20 项定向测试通过，headless 5 轮和实际 GPU 基线通过。按 0.3 delivery 限定路径，仅选择 ARCHITECTURE.md 和 ROADMAP.md 的专项段落，[选取差异](phase-0-4/docs.diff)保留。Git 提交 `fe905c865604aa75e00caf66b7fc770806de498e`，tree `dfcbf8beaa85d2902b9d934313e08106170953a2`，本地 annotated tag phase-0.3 对象 `70d9b78834f468cb5f396653e1819af63f6f8c4c`。未推送。

[冻结核验](phase-0-4/freeze.json)逐一记录标签中的 88 个文件。历史 source.sha256 对两份混合文档记录的是本机完整内容，仍按原工作树核对成功，标签只含专项段落，所以这两份文件的标签摘要与工作树不同，其余 17 份一致。未修改任何冻结清单。[进场](phase-0-4/entry)与[结束](phase-0-4/exit)保留原有配置、文档、prompt、desk、agents 和 v0.3 历史工作。[原生锁和 overlay](phase-0-4/native.sha256)与[复查](phase-0-4/hashes2.log)一致。0.4 没有提交、打标签或暂存。

- OpenDCC dev `270d2f69f8e74541662cb548473f9b0f62d7fdb0`，subtree tree `0c5685fd6dfaa937084b4925a460016e5919d0f1`。OpenUSD v26.11.1 `96c1989167d2aaab5bd34627f32a321a6b79866b`，原 SDK `usd-v26.11.1-ec284aa60e6c60ce`，.lab/h/sdk。Clang 14，C++17，Release，-O2 -fno-strict-aliasing -DNDEBUG，libstdc++ ABI=1，Python 3.12.16，SOABI cpython-312-x86_64-linux-gnu，Qt/PySide/Shiboken 6.8.3。[worker 身份](phase-0-4/identity.log)。
- [发行审计](phase-0-4/release.log)重算 .lab/h/release.T2sEL9k6 的 0.3.0 stage、TGZ 和 DEB 原解包副本，每份 5,283 文件、608,985,797 bytes，核对 108 处重定位记录、144 份许可文件和旧 smoke 日志。manifest SHA-256 `51674cd96a4b27750393342b385db4e07599c7be545a0a4160311efaadca55b4`。包摘要见[原清单](phase-0-3/packages.sha256)。产品路径和包内容未改变，未重打包、重新安装或冒充新发行。
- 回退可直接选用固定 stage/hitchcock 和原数据路径，命令见重放步骤。实际 [history](phase-0-4/old.json) 从 current=3 读 revision=2，[原层摘要](phase-0-4/layers.log)不变。源码回看可用 git show phase-0.3:路径，恢复开发时另建干净工作树并按原锁重建，避免覆盖当前编辑。历史重定位临时目录若失效须重放独立解包验收。

## 来源审计和优先级

[catalog](phase-0-4/catalog.log)重放没有发现增删、重复 ID、单向 Gap 或生成物漂移。Blender Lab 的 master 无可验证 HEAD，项目元数据 0.1.0、dcc.VERSION 0.4.0 与逐行接口版本分别保留。源码和测试定义逐一核验位置，研究或缺口项没有可调用入口。39 portable、28 Blender、9 blender-recipe、2 recipe、12 research、7 gap。历史建议为 39 复用、21 USD 适配、6 OpenDCC 候选、5 独立计算、26 延后。[追加证据](../docs/sdk/COMPUTE_EVIDENCE.json)按 ID 关联原表，未重写历史迁移建议。原 Python 3.13.13 环境 [9 项数值测试](phase-0-4/blender.log)覆盖 14 个 ID 的测试引用，未运行 Blender 或复制 bpy 实现。

|来源|选型与代价|
|---|---|
|旧数值代码|P0 保留轮廓、放样、回转、软包、针脚、局部场和织物参数的定义。需转换 Z-up、纹理旋向和索引。bpy 只留需求|
|OpenDCC|P0 工作台保留选取、拓扑、MeshBvh、Undo。common_cmds 22、common_tools 17 个编译单元。Sculpt、Bezier、UV、Paint、Instancer、Material Editor 各 0，不能直接复用。P1 取数值内核或独立实现|
|OpenUSD|P0 用于组合、来源、类型、变换、标准着色网络和 Artifact 回读。版本管理沿用现有受限接口。schema 不提供完整制作算法|
|专业库|P0 优先 libigl+Eigen 边界法线、OpenSubdiv 离线细分、Embree 射线、MaterialX 文档。P1 UV、修复、曲率、雕刻和重采样另验。动画、骨骼、模拟、HydraOps 和复杂节点编辑 P2|

0.5 先核普通函数与依赖失效。0.6 分离 SDK 构建、项目兼容和计算身份。0.7 先验座数、截面、拓扑、局部变形、可控折痕和缝线路径。0.8 对照织线毫米周期、木纹、反射、磨损与污渍。0.9 核部件、override、依赖、重建和回读。Phase 1 再对三座 2.2 × 0.9 × 0.85 m、9 mm 缝、14 个独立网格的历史案例做近景对比。每组对应 API、替代方案和缺口在[决策表](../docs/sdk/COMPUTE_DECISIONS.md)。

## 计算、依赖和可测成本

|组件|真实使用与验证|
|---|---|
|libigl 2.5.0、Eigen 3.4.0|头文件来自 .lab/studio-deps/src/igl 和 root/usr/include/eigen3，EIGEN_MPL2_ONLY。Ninja 依赖及头文件摘要已查，未引入 wheel。三角拆分 012/023，开环 4、闭合无边界、法向 +Z，单位误差 <1e−7，拒绝非有限、重复、退化和索引越界|
|OpenSubdiv 3.6.1|原 libosdCPU.so，Far + PrimvarRefiner。一级 quad 9 点 4 面，角点 (−0.75,−0.375,0)，cube 26 点 24 面，底角 Z −0.555556，四边 crease 10 后 −1，容差 1e−6。无 Qt、pxr、TBB、Python 或第二份 OSD|
|OpenDCC 和 Embree 3.13.5|TopologyCache 四边、逆向查边和缓存命中。MeshBvh 100 组 hit/miss，平面 Z 误差 1.1921e−7。RTC 原 stress 240 × 48 条射线，距离 2、误差 <1e−6，oneTBB 2021.12.0 接口 12120，4 线程，2.42 s。是两种样例，未做速度排名|
|MaterialX 1.39.5|[PyPI 两份锁](../experiments/compute04/materialx.lock)。文档使用独立 cp312 wheel，编译集成使用 sdist。Core、Format、GenShader、GenHw、GenGlsl、Render、RenderGlsl 共享构建，关闭额外语言生成器、编辑器、Python 重编和资源安装。Xt 只在实验目录解包，未修改系统|

[三次测量](phase-0-4/times.log)在并行编译负载下采集。geometry 的动态加载器启动 53.4–57.2 万时钟周期，首组 6.77–13.10 ms，后 100 组共 0.681–0.993 s，进程 0.69–1.01 s、峰值 4,608 KiB。host-query 启动约 5,801–6,163 万周期，100 对射线 78.8–220.1 μs，进程 0.39–0.42 s、峰值 129,920–130,176 KiB。MX 三份文档含加载和重复验证 0.160 s，进程 0.31 s、33,088 KiB。启动周期是动态加载器统计，不含所有初始化。不同负载和任务不能直接外推。另按 [IGL 线程设置](phase-0-4/repeat.log)重复同一 bake 九次，输出字节一致，进程 0.102–0.173 s，请求 1、4 和默认时各组采样最大线程数 1、5、15。

原生组件的实际路径、ELF Build ID、NEEDED、编译链接、归档与许可哈希见 native.json。MPL 头文件、Eigen 各子目录条款、OSD Modified Apache 与 NOTICE、Embree Apache 和第三方清单、MaterialX Apache 与 wheel 和第三方材料按[学习笔记](../docs/learning_notes/phase-0-4-compute.md)区分。仅支持当前开发机，未作商业再分发结论。无新增自制 Python/C++ binding。使用现有 pxr、cmds、独立 wheel 和两个独立 C++ 可执行文件，避免把宿主 ABI 带入 Worker。

## MaterialX 的三个层次

1. 独立进程从 56 份标准库文件读入 807 个定义。文档版本 1.39，无自定义命名空间。Grain noise3d(float) 的 pivot=0.5、amplitude=0.7，驱动 Tint mix(color3) 的系数，传入 standard_surface.base_color，粗糙度 0.65，连接 Cloth。每份保存重读验证 10 次，断开连接的负例均返回 false。[红](phase-0-4/red.mtlx) · [蓝](phase-0-4/blue.mtlx) · [红色零幅度](phase-0-4/flat.mtlx)。
2. 原 SDK 对 .mtlx 的[负对照](phase-0-4/discovery.log)退出 2，Sdf 和 Sdr 返回 None。标准 UsdPreviewSurface 实测固定绿色 displayColor，绑定 /World/Looks/Surface，840×480，HdStormRendererPlugin，内部 260 点的红蓝平均 RGB 为 [250.63,78.52,70.83] 和 [70.83,93.49,250.63]。两张图已查看。
3. 独立候选 [research-v26.11.1-ea7dd9cb753878bc](phase-0-4/candidate.json) 安装在 .lab/compute04/feature/sdk，3,324 条文件记录，约 263 MiB。原 pin 不变，唯一额外开启的 USD 功能为 ENABLE_MATERIALX_SUPPORT，BUILD_EXEC 保持 OFF。逐一核验两个 VFS 修复和编译参数，TBB、OSD 与基线相同摘要。候选进程未加载原 SDK 或 OpenDCC，依赖解析见 [native.json](phase-0-4/native.json)。候选用相同 Python ABI 和 Qt GL 上下文，独立 pxr、usdMtlx、hdMtlx、MaterialXGenGlsl、hdStorm。未把候选库放进旧宿主。

[实际渲染记录](phase-0-4/render.log)中三个 Sdr 定义来自候选 libraries。Sdr 未给出有效节点版本，库版本按锁、ELF 和源码确认。[引用层](phase-0-4/candidate-red.usda)通过相对路径引用 /MaterialX/Materials/Cloth。检查 outputs:mtlx:surface 到 ND_standard_surface_surfaceshader、ND_mix_color3 和 ND_noise3d_float，无通用输出连接。RTX 3080 Laptop，OpenGL 4.6 NVIDIA 580.196.07。已查看红蓝画面，明暗分布位置一致，换色后平均 RGB 从 [183.54,78.77,75.41] 变为 [75.41,85.99,183.54]。红色只关噪声后变平，主色标准差 18.79 → 0.61，逐点平均绝对差 15.67。既能响应参数，也能响应上游程序节点。仅本图和该设备通过，未验证完整编织、复杂位移、其他委托或原安装支持。

|候选红色噪声|候选蓝色噪声|候选红色零幅度|
|---|---|---|
|![红噪声](phase-0-4/candidate-red.png)|![蓝噪声](phase-0-4/candidate-blue.png)|![零幅度](phase-0-4/candidate-flat.png)|

|原 SDK 红|原 SDK 蓝|
|---|---|
|![红色基准](phase-0-4/preview-red.png)|![蓝色基准](phase-0-4/preview-blue.png)|

## 纵向验证

[实际事件](phase-0-4/events.jsonl)展示新建项目 job.snZrT0B7，先用原 v2 将 Tile 的 X 平移至 0.25 并发布 R1。history 返回后不再持有项目锁。R1 根摘要 `ce60e9a6122c4de5c51a1931bf9a5f43c25321425c846b1f853ea45bea98d89a`，base `b154a3e0f94dabc56ea9bdf716fc99e1849066f15ec912d1ab69cd5d5b8fddcb`。读只读层，校验四点一面、无显式法线、weight=0.25 constant、Y-up 米制、extent 与变换。独立进程消费[小输入](phase-0-4/quad.txt)。计算身份 `5683162a0ee30af68cf04ddac18205eacdb0aac1edb029589bdb7bd2677af9e8`，组件与参数见[清单](phase-0-4/manifest.json)。

输出 `.lab/compute04/job.snZrT0B7/baked.usdc` 为 163,167 字节，SHA-256 `8c2bdbabc986da0a140bc6c3b01ac400b7fb430dad84a8d6bc70399209a8751d`，中间 mesh.txt 为 264,036 字节。另一次 job.LxxOjJxQ 两文件均同摘要。USDC 仅在本机实验目录。标准 /World/Props/Patch 为 4,225 点、4,096 四边面、边界 256、统一每面法线、vertex st、subdivisionScheme=none。新进程重开与原始数组相等，首点误差 0，面积 1.3556911945 m²，单层无额外依赖。无大型 RPC，未扩展 64 KiB 消息、16 KiB 模板、4 MiB 索引或会话数量。未发布实验产物。

|Workbench 控制面|Workbench 六级结果|
|---|---|
|![控制](phase-0-4/control.usda.png)|![细分](phase-0-4/baked.usdc.png)|

原发行 Workbench，RTX 3080 Laptop，960×540，相同机位。已查看直角收成圆角，蓝色采样从 17,577 到 11,916，比值约 0.678，与面积比吻合。另开匿名 Stage，cmds 创建 3×2 网格 12 点 6 面，材质路径 /World/Test，Undo 清除绑定、Redo 恢复。受控项目 8 个文件摘要保持一致。负例包括非法路径和链接、错误摘要、NaN、错误类型、尾随数据、越界、重复索引、零面积、/dev/full 和等待输入时 SIGTERM。仅为本地受信任务，无对抗恶意进程或执行中细粒度取消保证。

## 兼容与回归

[双进程试读与重导出](phase-0-4/compat2.log)只使用 R1、base 和 USDC 的只读副本，不含索引。两套 SDK 的变换、点数、范围、拓扑和导出摘要一致，三个层重开后 ExportToString 与原层相同。两份 USDA 重导出字节不变。USDC 在两个 SDK 下重导出的 SHA-256 均为 `3dc216b2453557e60e8e9004d72db5d4a44563940d6e77a84f14e57307b79b06`，与原 crate 摘要不同。因此完整性校验按原字节，迁移时另核语义，不允许用重导出结果替换历史摘要。

[合成项目负测](../tests/test_compute04.py)在新目录首次创建只读异构身份索引，旧 Gateway 拒绝 BAD_PROJECT，对照项目正常，原索引未改。0.6 建议分开管理运行库身份、项目协议和计算后端身份。显式迁移前应核完整依赖、模板、写入、冲突、回退和 GUI，不能从三份样本推断一般兼容。

[全量](phase-0-4/full.log)167 项通过，包含原 164 项和新增 3 项。v1 replay、headless 和实际 GPU smoke 均通过，已查看选择、移动、显示色和面板。v2 headless 5 轮 69.77 s。[首次 GUI](phase-0-4/timeout.jsonl)在重编与测试并行期间出现 author.publish 超时，退出 1。保留原时限，编译结束后独立[重跑](phase-0-4/authorGUI2.log)正常，[事件](phase-0-4/gui.jsonl)记录选取、预览、发布、过期冲突与回退，最终 [current=3](phase-0-4/gui-final.json)。已查看[发布](phase-0-4/published.png)、[冲突](phase-0-4/conflict.png)与[回退](phase-0-4/rollback.png)。无法仅凭复测认定超时根因或保证高负载稳定性。

## 保留的失败与修复

- E02 误向 ComputeExtent 传 TimeCode，按绑定改传点数组。E05 初次按原宽度验六级范围失败，改用边中点级数。E03 初次比较 schema 包装对象失败，改验绑定路径与 Undo/Redo。
- E12 来源检查误猜 Gap 所在目录，按 catalog.py 改至 benchmarks/aged-sofa/reports。首次合成异构索引保留了写权限，先被 BAD_PATH 拒绝，改按原合同创建只读副本。原生检查曾将 OpenDCC 自有 libusd_ipc_serialization、libusd_live_share 和 libusd_fallback_proxy 当作第二套 USD，核对构建后只按三个准确路径识别。
- E09 原 SDK 未启用 MaterialX。E02 候选首次缺 X11 Xt 开发文件，锁定 Ubuntu 包本地提取后解决。E12 第二次编译被中断退出 143，保留现场后按同配置[继续](phase-0-4/resume.sh)。GUI 超时列为 E12，禁止用延长时限掩盖。

## 交付和停止点

只在 experiments/compute04、tests/test_compute04.py、docs/sdk、docs/architecture、docs/learning_notes 和本阶段报告增加实现或证据。新增锁仅用于实验，原 runtime、补丁、上游、发行和 Gateway 均无 0.4 修改。原始日志在 .lab/c40.oiBmiFLD，构建与大产物在 .lab/compute04。[本机证据索引](phase-0-4/local-files.json)记录路径、长度和摘要，命令见实验目录。工作树状态记录在生成最终摘要时取样。

|方向|当前结论|
|---|---|
|Native Mainline|PASS，锁、映射、原发行副本、原 ABI 在本机范围通过|
|Unified USD Core|PASS，原 v1/v2 合同和不可变输入，通用发布 NOT_RUN|
|Storm|PASS，原 Workbench 几何和基线着色，独立候选材质。原生 Hydra 2 NOT_RUN|
|libigl / Eigen|PASS，头文件和解析样本|
|OpenSubdiv|PASS，CPU 离线细分|
|Embree|PASS，真实射线与原工作台库对照|
|MaterialX standalone|PASS，文档与负例|
|MaterialX → USD|候选 PASS，原 SDK 不支持|
|MaterialX → Storm|候选 PASS，旧宿主集成 NOT_RUN|
|OpenExec|NOT_RUN，构建开关 OFF|
|Cycles|NOT_RUN|
|真实 Harness|NOT_RUN|
|Phase 1 旧沙发|NOT_RUN，只有需求与源算法重放|

下一阶段建议只验证宽高 → 控制点 → 局部范围，平移 → 世界范围，独立 Marker 和颜色作无关输入，核增量失效、重复求值、缓存、失败恢复与 bake 边界。尚未启动。待用户确认本次验收与是否继续，正式采用新 SDK、迁移旧项目或分发第三方组件另行决定。
