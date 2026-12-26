# Physical Authoring · 小型箱体研究

## 源与授权

纯视觉 Mesh 可用，无需强制附带物理。AVisual / BVisual 为几何、UsdPreviewSurface、相机、灯光和语义。Partial 子层引用视觉源并写入 LightBox 的 2 kg。Patch 叠加候选物理字段。只有合成审批与闭包匹配后才生成 A / B 根层。回退可重新打开 Partial，原始字节在写入后再次验证。这不是用户项目发布授权。

review.json 的 inspection 记录组合值、局部 extent、是否已有碰撞和质量的最强来源。fields 每行含 prim、revision、field、unit、value、method、current、origin、proof、synthetic、measured 和 test-only approval。V1 检查结构、有限值、重心、解析惯量、绑定、碰撞覆盖及初始支撑。V2 由真实运动检查。approval 绑定 scope、source、patch 和接受位，拒绝缺审批、旧源、变动的补丁和未知质量。

| 字段 | 来源与转换 | 处理 |
|---|---|---|
| 两个同外观箱体 | 局部 2×1×1 m，中心在几何原点，Z 向上 SI | 视觉标签 package 不足以推断质量 |
| 质量 | LightBox 的 2 kg 来自 Partial。HeavyBox 的 6 kg 来自合成测试标签 | 真实未知仍为 REVIEW_REQUIRED。假设密度 3 kg/m³ 偶然也得 6 kg，禁止自动采用 |
| COM、主轴及惯量 | 均质实心盒假设，COM 为零，主轴同局部轴，Ixx=m(y²+z²)/12 | 长度按单位一次转换，惯量二次，质量单位 1 kg。尺寸编辑显式重算惯量，保留已知质量 |
| 碰撞 | guide Cube 与视觉范围一致，静态地面上表面为零 | 半尺寸提案由 coverage 拒绝，仅允许修复 HeavyBox.proxy。repair 数值沿用本地 stage 单位 |
| 材料 | 测试假设静动摩擦 0.5，恢复系数 0，按 physics purpose 绑定 | 摩擦组合和接触容差由 solver 决定，未作实物标定 |
| 世界 | A 的 Y-up m 到 Z-up SI 用 (x,-z,y)，B 的 Z-up cm 长度乘 0.01 | 速度同向量，角速度 USD 度/秒转 rad/s。重力均为 −9.81 m/s²，24 fps |

本轮限制为无旋转初态、单位父变换、居中的轴对齐盒。非均匀缩放嵌套、复杂惯量、关节导入、未知来源或冲突均需审查。推导字段不得覆盖 authored/measured。将来提案还需字段级证据 URI、误差范围、责任人、版本、冲突差异和真实签批；没有实现自动资产辨识、AI 修复或 SimReady 认证。
