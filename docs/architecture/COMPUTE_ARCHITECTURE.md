# 计算与作者数据 · Phase 0.5 候选决策

沿用 [0.4 计算候选](COMPUTE_CANDIDATE.md) 和 [平台边界](../decisions/phase05-dcc-platform-boundary.md)。[实验代码](../../experiments/compute05/README.md) 与 [测量](../../reports/PHASE_0_5_REPORT.md) 限本机、可信输入、串行编辑的矩形。无新增产品服务或第二套 Registry。

## 三层合同

1. 算法层仅接收值。kernel05 的四个点按 CCW 排列，索引 0..3，XY 面，Y-up，米，矩形中心为原点。宽高 double 限 [0.001,100]，转 float32；变换只许 X 平移 ±100 m 内，Marker 权重有限且绝对值 ≤100。Catmark EDGE_ONLY，level 1..6。s=2^level，点数 (s+1)^2，面数 s²。最大单结果 8+12×4225+16×4096=116244 字节，不含 Far 临时内存。输入预算先于细分。逐项拷贝 Gf 和 OSD 数据，调用异常转换为失败。函数不读取 Stage、GUI、Agent 或全局项目状态。
2. 求值层用普通调用或候选 C++ ExecUsdSystem。一个 owner 串行处理 Stage 编辑、ChangeTime、PrepareRequest 和 Compute。Vdf 允许调度内部并行，计算只读声明的输入，原子计数仅诊断。通知回调持短锁记录索引/时间区间，不重入执行。复制 CacheView 的结果，离开作用域后才编辑或释放请求。结构变化先检查 IsValid，过期则根据新 provider 重建。先销毁 view、request，再释放 system 和 stage。进程退出丢失缓存。普通执行器不做缓存，可用于一次性任务、验证或用户选择的独立路径，禁止静默切换。
3. Runtime、Job、Artifact 与 Authoring 管来源、调度、审批与写入。正式 Worker 在锁内核实 author.history 并退出，实验确认目录锁可获取，保存来源闭包与显式参数快照。候选不打开旧索引。每个任务单写者，按 run_id 独占目录。候选拷贝中间数组，原 SDK 单独写标准 Mesh，再用两种 SDK 重开。所有输出未发布。GUI 只打开验证过的标准文件，不载入候选库。

### 可重放和复用有不同的键

来源含项目、root/prim、Revision、原 layer 闭包路径和 SHA-256、解析上下文、本次会话输入版本、时间、Stage/Worker 及构建算法身份。当前闭包限原 root 与 base，本地绝对目录不进 USD。R0 和 R1 即使局部结果字节相同，世界值和来源也不同。原始 provenance 不可因命中而改写。运行内由 OpenExec 编译依赖、维护结果、处理 value、time 和结构变化，实际边界见 [实验笔记](../learning_notes/phase-0-5-openexec.md)。

若未来加持久缓存，纯值键按规范编码相关有序数组、拓扑、属性、数值类型与精度、单位/坐标空间、算法和 backend 版本、参数与随机种子。有时变依赖才加采样时间，世界结果才加变换。局部细分不因 Marker、无关材质或项目版本号变化而强制失效。涉及 resolver、变体、外部文件等隐式输入时必须补全依赖，无法证明等价则禁用复用。当前未做跨任务缓存。

### 数据及失败边界

- src/hitchcock/protocol.py 的 LIMIT=65536，dcc/authoring.py 的 protected 默认 16384、索引 4194304。实验用 JSON 引用，原协议不变。中间文件为两个 little-endian int32 长度 n、m，接 n×3 float32 点、m 个 int32 索引。仅适用单一全 quad 版本。限定任务内规则文件、单链接、至多 1 MiB、长度/摘要/media_type/schema 相符。写前检查每条边、绕序、解析界限和全部索引。可信本地模型不防同 UID 竞态，进程分离不构成沙箱。
- 任务先准备只读快照，再运行、验证、等待审核。异常、超时、取消、过期均不能晋升到发布。诊断目录可留下不完整文件，缺最终有效 manifest 的结果不可交付。研究 driver 以 SIGTERM/SIGKILL 终止独占子进程，重试用新进程。无回调内抢占保证。长期 worker 应通过有界队列接收有序快照或带基线摘要的更新，不在 GUI 线程同步 Compute。断连丢弃悬空请求，超时优先协作退出，再强制回收并从快照恢复。

## 0.6 待决策

- Native Build ID 决定装载与 ABI。Project Protocol/Schema Version 决定读取、编辑、序列化兼容矩阵。Compute Backend Identity 覆盖插件、算法、编译选项与依赖。保持 v2 严格拒绝外来 ID。迁移需原环境只读校验、独立副本升级、重算闭包、逐项语义差异与双读验收、人工同意后切换，保留旧指针和旧运行时恢复。不能回填旧摘要。
- 通用发布在专用 staging 验证预算、格式、依赖闭包、资产路径、目标权限和 override 来源。拒绝未固定的外部依赖。人审绑定输出摘要、目标与预期版本，短锁下再核当前 revision、目标和闭包。CAS 失败标 stale，显式 rebase/重算后重审。成功时先落不可变层和清单、fsync，再原子切换指针并同步目录。失败恢复前一有效指针，未引用文件仅隔离。回退产生新记录，生成层与用户 override 始终分离。当前仅演示 stale，无通用 CAS。
- 新版上游先核 pin、许可、overlay 冲突、编译器/Python/Qt/TBB/OSD 和单套动态库，再重放真实上游、schema/plugInfo、回调、时间、过期、SceneIndex、双读、旧项目、GUI/GPU 与发行。MaterialX+Exec 必须独立联编，与双 OFF、单 ON 两组逐项比较，不能从两个成功的单变量实验推断组合可用。正式 Registry 只在审核后登记验证过的接口。
