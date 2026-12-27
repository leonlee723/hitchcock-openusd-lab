# 视觉研究能力 · Closeout

[固定档案](../../reports/phase-0-6r-1-closeout/capability-profile.json)仅识别五个已审回执。按[历史证据](../../reports/phase-0-6r-1/analysis.json)限定每个输入的语义。完整五通道是读取条件。EXACT_NATIVE 仅指指定特性。EXPLICIT_ADAPTER 要求原始层、派生网格、映射和像素证据。物理多文件输入以已烘焙 USD 为起点，不据层数判定适配。DIAGNOSTIC_ONLY 只保留观察。UNSUPPORTED 和 UNVERIFIED 均拒绝，始终禁止 publish。守卫假设可信本地调用方，不接收外部路径和任意场景。

| 能力 | 可用边界 | 不开放及原始证据 |
|---|---|---|
| 几何与灯光 | 标准 Mesh，显式选择 GeomUtil 和灯层，无隐式增亮 | Sphere、原型有缺失，部分 Cube 可见。仅测基本实例与 refine，crease 和毛发未认证。[量化](../../reports/phase-0-6r-1/controls.json) |
| PreviewSurface | 红蓝对照，粗糙度金属度与线性 UV 仅限已测子集 | sRGB 标签失败。显式 bake 需源摘要、逆传递参数、色彩语义、精度和结果摘要，8 位不代表专业管理。[结果](../../reports/phase-0-6r-1/color-bake.json) |
| MaterialX | 独立 SDK 组合及 Storm 对照 | 正式 discovery 受限。material.cpp:291 无网络，红蓝灰片相同，禁止替代。[原始对照](../../reports/phase-0-6r-1/mx.json) |
| AOV 与动画 | beauty、轴向米制 Z、世界法线、primId、离散时刻 | instanceId 不可靠，Albedo、运动向量、Cryptomatte 不开放。运动模糊 FAIL |
| Sensor | Visual 与 Metric 分离，不改默认值 | 默认超差 16441/58740，单采样同掩码 0 仅为诊断。[掩码](../../reports/phase-0-6r-1/sensor-pair.json) |
| GPU | Linux sm86 CPU/CUDA/OptiX，本机串行；Quadrants 经 USD | DLPack 仅到 PyTorch，直接消费、CUDA IPC 和重载并发未测。GUI p95 1775/1310 ms，无流畅保证。[记录](../../reports/phase-0-6r-1/gpu-data-interop.json) |
