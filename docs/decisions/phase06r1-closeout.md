# ADR 增量 · 0.6R.1 Limited

接受锁定源码用于研究与后续研发。DCC Adopt with Limits，正式编辑继续 Storm，只有显式请求才选 Cycles。Physical AI 和 sensor Limited。Genesis World 与 Quadrants 优先，Newton/Warp 备选。OpenUSD 为唯一持久场景。无 UI、注册表或发布包变更。[限制与证据](../architecture/RENDER_CAPABILITY_ACCEPTANCE_0_6R_1.md)补充[原决策](phase06r1-cycles-source-integration.md)。

0.6B 的 RendererProvider / RuntimeIdentity 需绑定 ABI、设备与已加载二进制。Capability 按特性拒绝未知能力。RenderJob / Artifact 传 revision、时间、来源、通道语义、摘要和发布资格。World / USD Core 保持权威层，派生层可撤。Compute / OpenExec 保留普通计算和标准 bake。GPU Lease 按物理卡串行，Runtime Data Exchange 约束所有者、同步、过期与显式复制。Simulation / Sensor 记录标定、步数和精度，禁止直接认定视觉深度为测量结果。

Phase 1 Old Sofa Revisited 前先用程序化小样验磨损、织物和线性 UV 或可追溯 bake。若不足则原生 MaterialX 或明确等价方案成为阻塞。工程传感器上线前重验误差。Beta 前解决 GUI 延迟与资源治理。运动模糊、完整实例语义、GPU 直连与跨平台另行研究，发行前复审许可。此决策不启动下一阶段。
