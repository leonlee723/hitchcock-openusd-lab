# ADR 0.6A · 待用户决定

2026-12-26，研究建议 Limited。依据见[对照矩阵](../architecture/BACKEND_COMPATIBILITY_MATRIX.md)和[分项结果](../../reports/PHASE_0_6A_REPORT.md)。

1. 仿真优先 Genesis World 1.7.0 + Quadrants 1.6.0。显式投影在 CPU 和本机 CUDA 12.8 都通过，两条几何输入能重建模型，另有实际摄像机结果。范围限于已测试的均质刚体。不要直接信任厘米场景惯量。依赖体积、冷启动和接触穿透仍需治理。Newton 1.9.0 + Warp 是备选，布料、关节和快照链证据更充分，环境更小。其官方兼容轮子报告 12.9，在严格 12.8 前提下 Defer。若能以 12.8 构建并通过同套回归，或 Genesis 不能满足接触精度、许可和资源预算，再比较。不得自动切换或长期并行维护两套产品后端。
2. 普通 C++、NumPy 与已有专业库继续处理小任务。Quadrants Limited，仅在独立计算或求解进程中复用大批量数据。Warp 先随备选。OpenExec Limited 仅编排可重算的纯值，保留显式普通路径。原生直连缺少已验证稳定接口。若 JIT 或复制成本抵消收益，回到普通计算。不可复用不兼容的动态状态。
3. 等待批准后才进入 0.6R。首选独立 Cycles Hydra，按 handoff 的相机、材质、首帧和接触帧对照。分别渲染 Quadrants Mesh、既有 Exec bake、刚体与形变。另测 Genesis 摄像机同姿态深度与分割语义、GPU 并发和回收。若 ABI 或许可不符则暂停该候选，OVRTX 需独立审批和验证。再由用户选择一个正式 solver 和一个 DCC renderer，之后才评估 0.6B 的 Provider、身份与最小合同。现有 Storm 仍是验证路径。

退出条件包括单位或字段丢失无法隔离、版本/许可不可维护、无受控回放、GUI 超时或源受污染。任何一项发生均不得将实验提升到项目默认配置。
