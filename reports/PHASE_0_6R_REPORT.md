# Phase 0.6R · 渲染与仿真互操作评估

2026-12-26 · 本机 Linux x86_64 · **Limited，停在 0.6R**

**主线** 已验证本地原版 Genesis CUDA 真实轨迹经标准 USD 进入独立 Cycles Hydra 和正式 OpenDCC/Storm。Newton 有独立对照。推荐保留现有物理首选和 Storm 预览，不启动下一阶段。**Cycles** 的 CPU 与预编译 sm86 CUDA 有效，默认灯光、首次 GPU JIT 和若干原生能力仍有限。**OpenExec** 的重新求值和标准 bake 成像通过，直接 Hydra 计算仍 BLOCKED。暂不冻结正式 renderer、solver 或发行配置。

[运动对照](phase-0-6r/renders/motion.png) 的列为 0、8、24、48 帧。前两行是 Newton 的 Cycles 和 Storm，中两行是本地原版 Genesis 的 Cycles 和 Storm，末两行是 320×180 Cycles 与新传感器采样。[几何、材质及计算](phase-0-6r/renders/features.png) 包含明显过暗的 direct 对照。[补测](phase-0-6r/renders/extra.png) 包含 CUDA 和对焦对照。[Storm](phase-0-6r/renders/storm.png) 左侧依次为 base、dim、instances、subdiv，右侧为 MX 候选红蓝材质。均已实际查看。8 samples 的阴影有噪声，软体在原相机中很小，不作成片验收。

## 进场与保护

用户要求先保存工作。分支 integration/opendcc-phase0，原始 [91 项](phase-0-6r/entry) 由 f031dfb 和 85525d8 分批提交，后者为本地 annotated tag baseline/pre-0.6R 的目标。交付前文件 SHA 与提交后逐项相同，Gitleaks 未发现泄漏，Git 连通性正常，提交后工作区干净。按追加授权在 5d6b516 建立 phase-0.6A.1，注明 Limited 和六项旧缓存例外。30663d4 合并树等于 b9c0fbd 树。未改旧标签、未推送，本期产物未提交，新增路径见 [退出状态](phase-0-6r/git-exit)。

用户接受历史 4 个 .nbc 新增、2 个 .nbi 替换，无可信原件，不声称复原。进场、相机与 CUDA smoke 后、物理任务结束后各盘点 455268 条路径的类型、大小、mtime 和链接目标，另核对 329442 个选定文件 SHA，连同 236 项测试后复查，四次[结果](phase-0-6r/protection/inventory.sha256)一致。SDK、原六路径、旧工作区和历史输入未新增偏差。四期 [进场](phase-0-6r/regression/history.entry) 与 [退出](phase-0-6r/regression/history.exit) 各为 111/110/402/177 份交付、110/109/401/176 个摘要、105/595/784/1676 项本地证据。0.6A.1 inputs 的 third_party/README.md 已由合并后文档提交更新，按 phase-0.6A 对应 blob 验得 56bc4505…，旧清单未改。

授权范围为独立源码及代码依赖、隔离物理复测、最多 4 路构建、GPU 串行。初始磁盘可用约 140 GiB，本次目录约 18 GiB，剩余约 123 GiB。RAM 约 62 GiB，RTX 3080 Laptop 16 GiB。未改系统 CUDA/驱动、未安装素材、未代签协议。网络传输总量和整机并发 RAM 峰值没有完整计量。release 审计读取历史校验及发行包，未重建 release。

新 venv 用 offline、no-index、no-deps、require-hashes 和 copy，90 项依赖加两枚本地 wheel，uv check 92。解释器指向独立 managed 3.12.16，未引用旧物理 venv 的链接或 shebang。核验 Git 上游、筛选树、补丁、manifest、RECORD、源码与 native 摘要、真实 CUDA 库及 maps。原版 build 5e45ce7c…、native a4cf4858…，定制版 16776615…、官方版 99cae47e…；后两者本轮读取已核验交接。独立 HOME、TMP、XDG、CUDA、NUMBA、UserProvidedCacheLocator，每任务独立，camera1 生成 13 个 jit_render 缓存。隔离来自完整独立安装，未声称只读挂载或安全沙箱。

## Gate 分项

下表的命令为 [重放入口](../experiments/render06r/replay.sh) 中的任务名。常规执行 rc=0，例外单列。逐请求的实际 argv、退出、时长、原始数据和 stderr 见 [trace](phase-0-6r/trace.json) 关联的 runs/任务名/process.json 与 [本地文件索引](phase-0-6r/local-files.json)。一次运行结束与能力通过分别计数。

|Gate|研究 / 能力|实测、失败与下一步|
|---|---|---|
|R01|PASS / PASS|history、regress、imports、camera1、q1。三旧 SDK Subtree 与两物理树通过。Newton 14、Genesis 3×10 分别验证。保持隔离恢复|
|R02|PASS / PARTIAL|source、deps；官方与镜像 HEAD 同为 7c48cb71，树 48714ef3。lib-linux_x64 bd0e2baa，13 个 LFS 工件实核。分发待审|
|R03|PASS / PARTIAL|Route A，config0/1/2 各 1，config3 为 0，host0 为 1 后修复。真实 CPU、CUDA 成像，OptiX 严格配置 1、运行 7。无需 Route B|
|R04|PASS / PARTIAL|fixtures、extra、storm。原生球和 Cube 原型缺失，细分要显式 refine，Mesh 实例可见，曲线仅部分。后续增加能力预检|
|R05|PASS / PARTIAL|old 和 mx；正式 discovery 为预期 2，候选 Storm 为 0。Cycles 的 3 个 MX stage 在组合阶段各 3，未进入节点转译，BLOCKED|
|R06|PASS / PARTIAL|planes、tilt、near、far 等 0。Beauty、深度、世界法线、primId 有实证。稳定实例 ID、运动模糊 FAIL，色彩管理待审|
|R07|PASS / PASS 限定|validate、matrix、gui。Newton 与原版各 4 帧，定制版帧 8。原始光照过暗，须显式归一化层。变形可消费，近景质量待测|
|R08|PASS / PASS 限定|exec、q1、S0/S2、q-exec/ordinary 0/2。18 个 Exec 二进制、10 个新 CUDA 输出逐字节相等。首次 fixtures0 的宽度假设错误 rc=1，按原公式修复|
|R09|PASS / PARTIAL|dynamic1、noMSAA、metrics。默认静态严格 FAIL，动态内部 ID PASS、深度 FAIL，需单独校准光栅采样|
|R10|PARTIAL / PARTIAL|独立 Worker、正式 GUI 心跳和顺序 GPU 通过。双 GPU 工作负载并行按串行授权 NOT_RUN，未在 Studio 内嵌 Cycles 或结果面板|
|R11|PASS / PARTIAL|negative、trace、原 pytest 222、新增 14、合并 236 passed。发布包、IPC、几何、MX、Exec、物理关键路径核对。未全量重跑旧 solver、上游测试及跨平台矩阵|
|R12|PASS / Limited|[决策](../docs/decisions/phase06r-renderer-assessment.md)、[能力表](../docs/architecture/RENDER_BACKEND_COMPATIBILITY_MATRIX.md)、[作业合同](../docs/architecture/RENDER_JOB_AND_ARTIFACT_CONTRACT.md)、[交接合同](../docs/architecture/RENDER_SIMULATION_INTEROP.md)。正式选择待用户确认|

## 定量结果和限制

- [构建锁](../experiments/render06r/locks/build.json)。锁定原版源码，无上游修改。Ninja 路径、OIIO 缺失和 GCC 12 在 C++20 下拒绝 USD bool 特化构造函数分别保留 config0–2。仅 Hydra 两目标改用 Clang 14，增量完成。首次编译 284.25 s，续建 89.31 s。完整 ELF 标识、readelf、ldd、maps 和日志在 build/。仅见同套 USD、TBB、libstdc++、OIIO。终端是 HdCyclesPlugin，未用 CLI 替代。
- 队列 **65 次**，54 次真实缓冲通过亮度及完整性，3 次 DARK（direct、preview-red、preview-blue），8 次无成品（4 项故障注入、3 个 MX、1 个 GPU 超时）。另有 test1 原始暗图和 OptiX 探针，分母不含 Studio、独立 Storm 和 Genesis。灯光层 lit.usda 在原 motion 上设置 Key.normalize，不修改旧几何、姿态、相机或光强。direct 最大 RGB 0.0000652。警告 Contact 无材质网络，碰撞 guide 没有出现在解码的可见路径中。未验证任意用户材质。
- 320×180 CPU 独立进程两次 0.352/0.352 s 左右，均为新进程，具体以 [analysis](phase-0-6r/analysis.json) 为准。CUDA 冷编译 180.05 s 达原截止，进程组终止 rc=-9。相同 sm86 核离线编译 403.13 s，独立缓存副本后两次 1.026/0.708 s。960×540 原版第 8 帧 CPU 2.263 s、CUDA 0.925 s，采样峰值 1132 MiB。真实库、设备、occupancy、8 samples、PID 采样均记录，退出后无残留计算进程。CPU/GPU 该帧 ID 差 0，RGB MAE 1.26e-7。无常驻热进程排名，未分离 GPU 上传与回读的精确时间。
- 双后端 49×2 组姿态、速度、单位与四元数分别核对。18 个可见箱体投影框最大边界误差 0.464 px，定制与原版第 8 帧差 0。24 和 48 帧已稳定，初始、运动与接触后画面有区别。cloth 35 点、softstiffdrag 27 点，均为 48 三角，25 组样本通过。历史求解精度结论不变。
- S0/S2 屏幕宽 122/184 px，解析值 122.23/183.35 px。q-exec0/2 纵向 93/139 px，解析值 92.75/139.13 px，ordinary 对应一致。四点初次分配与复制 220.35 ms，调用 164.96 ms、同步 0.047 ms、读回 88.10 ms、打包 0.007 ms，后九次总耗时各约 0.95–1.97 ms。首轮包含冷初始化，无法完全分离 JIT。详见 [bridge](phase-0-6r/comparison/bridge-cuda-warm.json)。
- dynamic1 新任务 165.37 s，build 144.61 s，首相机 17.23 s，后续约 11–16 ms。新 481×2×13 状态与 gs4 同 SHA 380e56dd…，独立 bake 同 SHA 19c0233b…，验证内容等价后与对应 Cycles 图比较。[分析](phase-0-6r/analysis.json) 中默认静态各 147/14400，全部在边缘，显式测试禁用多采样后为 0。动态 4 帧三对象内部 58740 像素，ID 误差 0，深度超 0.02 m 共 16441，最大 0.1013 m。地面斜面与部分重箱不满足门槛，不用于精密测距。
- GUI 两次各抓四帧并执行独立 CPU 渲染。50 ms 心跳的 Newton/Genesis p95 为 91/64 ms，最大 311/368 ms。能继续响应但存在卡顿。正式发行版 slice 和 authoring-slice headless 通过；保留原 IPC 超时。无双 GPU 并行结论。
- 失败归类按 CODING_LAB。E02/E11 为工具链依赖、链接与 JIT 超时，E04 为首次忽略细分收缩，E08 为远光和 MX，E07/E09 为运动模糊、原生图元、设备和传感输出，E10 为低样本噪声和过小的软体。缺插件 rc=5，取消、截止和 worker lost 为 -9，未产生完成标记，相同源重试通过。未测 Nyx、机器人、OVRTX、完整调度和商业交付。

[重放与检查](../experiments/render06r/README.md) · [学习记录](../docs/learning_notes/phase-0-6r-rendering.md) · [交付白名单](phase-0-6r/delivery)。本轮全套重放脚本由实测分步命令整理，未在第二套目录完整再建。
