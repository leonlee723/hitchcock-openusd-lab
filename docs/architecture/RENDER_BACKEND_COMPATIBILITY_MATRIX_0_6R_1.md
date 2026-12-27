# Cycles 兼容性矩阵 · 0.6R → 0.6R.1

按实际消费能力分类。[数据索引](../../reports/phase-0-6r-1/trace.json) 中的 DIAGNOSTIC_ONLY 不可直接用于发布。

| 能力 | 0.6R | 本期实测及边界 |
| --- | --- | --- |
| Sphere、Cube | 原生缺失 | 原生 FAIL。GeomUtil 派生层在相同路径恢复，球轮廓框吻合，7 像素掩码差，中心误差 0.483 mm。带父级、旋转和非均匀缩放的 Cube 可见 |
| 基础 Mesh | 可见 | 两个平面深度 10、14 m 内部误差 0，倾斜法线最大 L2 误差 2.17e-5。三角地面、四边形、vertex 和 faceVarying 已试。反绕序仍可见，不承诺背面剔除 |
| PointInstancer | Mesh 可见，ID 不稳定 | Cube 原型经显式 Mesh 适配后两个边界框中心均在预期 1 px 内。实例级合同拒绝，instanceId 含 -1 |
| Catmull-Clark | 需 refine | cage 对 rounded 有 2672 个 ID 差异像素，最大深度差约 0.739 m。仅验证显式 complexity 1.3 的样例。单独 crease、完整曲线和毛发未通过 |
| 灯 | direct 近黑 | normalize 关/开 ROI 比值 6.72037e-5。强度加倍、曝光加一、球灯强度加倍均为 2 倍，关灯为 0。lit 为显式选择 |
| PreviewSurface | 有限 | 红蓝、金属、粗糙度、未绑定、UV 和翻转实测。32/32 格位置正确。raw 与 sRGB 同图，颜色标签未生效。只允许明确的线性数据或受控预转换 |
| MaterialX | 组合阻塞 | 正式 SDK 仍拒绝。独立 SDK 可组合，Storm 有颜色。真实 HdCycles 对三图返回相同灰片，材质网络不可得，原生 FAIL |
| 相机与 AOV | 局部通过 | 近焦、远焦及关闭焦深对照成立。color、camera-z、世界 normal、primId 有限。实例分割拒绝，Albedo、Motion Vector、Cryptomatte 未验证 |
| 时间 | 运动模糊失败 | 平移和顶点动画发生变化，运动模糊对照与 base 完全相同，FAIL |
| 设备 | CPU、CUDA | CPU、CUDA、OptiX 各 4 组 × 4 次，独立宿主。小图 CPU wall time 最低。仅一张 RTX 3080 Laptop GPU |
| 物理与求值 | 已验证标准 bake | 两种刚体来源四帧，定制版第 8 帧，软体及布料三帧近景。S0/S2 和四份真实 typed CUDA 重写的 USD 均实测 |
| sensor | 默认深度超差 | 默认仍 FAIL。相同轨迹单采样诊断通过同一阈值。未认证完整工程精度 |
| GPU 交接 | 串行 | 协作锁排队与拒绝实测，DLPack 仅到 PyTorch。无 Cycles 零拷贝或并行重负载结论 |

[几何与灯光](../../reports/phase-0-6r-1/controls.json) · [材质](../../reports/phase-0-6r-1/uv.json) · [运动](../../reports/phase-0-6r-1/analysis.json) · [原始传感器阈值](../../reports/phase-0-6r-1/sensor-pair.json)
