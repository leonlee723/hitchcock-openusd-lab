# ADR · 0.6R.1 · 待审

## 三项决定

1. **源码集成建议 Adopt，限本地研究**。锁定筛选树和外层适配，保持上游原版。批准后方可并入主线。退回路径为独立 worktree 打开已核验的 baseline/pre-0.6R.1，正式运行时无须迁移。许可审核和 ABI 升级单列。
2. **DCC 能力 Limited**。Storm 继续编辑，Cycles 为唯一跟踪候选。静态解析几何允许显式派生网格，严禁非授权改灯。优先 PreviewSurface 与有验证的 UV/bake 子集。独立 MX SDK 解决组合后仍缺材质网络。实例选择、运动模糊和专业色彩管理不承诺。小场景优先按实测 wall time 选择，设备选择写入请求，禁止静默切换。
3. **Physical AI 与 sensor Limited**。Genesis/Quadrants 维持首选，Newton/Warp 为备选。USD bake 和独立 sensor observation 分开，默认深度不可用作精密测量。单卡串行，Genesis 与其内部 Quadrants 合并记账。暂缓跨进程 GPU 共享，等外部缓冲区入口与生命周期协议独立验证。

## 给 0.6B 的移交

| 接口 | 要求 |
| --- | --- |
| RendererProvider / RuntimeIdentity | 使用源码、ABI、设备、内核、host 和实际 maps 多重身份。按能力版本查询，不依赖版本号或插件发现 |
| Capability | 将资产 ID、purpose、平台、端口和 adapter 版本纳入查询。明确拒绝未验证的图、时间或通道 |
| RenderJob / Artifact | 固定 revision、step、camera、米制单位、pass schema、采样、deadline、取消、原始缓冲区与摘要 |
| World / USD Core | 只读权威 Stage，适配为可撤销派生层，几何有稳定 prim map，低频发布 |
| Compute | 记录 typed output 与普通计算路径，独立 Exec 结果 bake，禁止假定 Hydra 直接消费计算图 |
| Device Lease | 按物理 UUID/PCI 分配，单任务上限与桌面余量分开，进程退出后核实回收 |
| Runtime Data Exchange | 仅开放已验证 USD 交接。临时视图按设备、上下文、时序、所有者和租约验证 |
| Simulation / Sensor | 保留原始时钟、校准、可见 ID 映射和阈值。深度准确性另验 |
| Phase 1 | 旧沙发使用多部件 Mesh、基础细分、程序 UV 磨损、独立碰撞代理与刚体烘焙。若要求原生织物图或高质量布料动态，先立专项 |
| 扩展与许可 | UI、Agent 与应用不依赖具体 renderer 或 solver。仅实测本机 Linux，依赖发行和其他平台需另审 |

## 路线图增量

0.6R 渲染评估 → 本期源码、设备和互操作验证 → 审查后 0.6B World SDK Foundation & Generic Authoring → 延续 0.7–0.9f → Phase 1 Old Sofa Revisited → 后续 Agent 产品化与平台应用。保留现有编号与 ROAD_MAP_V0_5 方向。

- 0.6B 前必须解决未通过的 P0，对照 [验收表](../../reports/phase-0-6r-1/gates.json)，并由用户决定源码归并与 renderer 选择。
- Phase 1 前用最小旧化材质样本检验基础 UV、色彩约定和程序 bake；无法表达所需效果时，MaterialX 或可追溯替代路径升级为阻塞项。
- Beta 前明确色彩管理、稳定实例映射、许可与发行包，按产品目标确定运动模糊和平台覆盖。
- 研究队列保留深度校准、复杂织物与曲线、OptiX 高级功能、跨平台、并发调度与可选共享数据 adapter。工程级 sensor 需要独立质量合同。
