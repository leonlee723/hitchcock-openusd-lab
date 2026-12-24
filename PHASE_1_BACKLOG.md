# Phase 1 · Old Sofa SDK Foundation 待办

**未启动**。G2、G4、G5 已通过，G0 资料待补。本轮授权止于 Phase 0。沿用 [迁移矩阵](docs/sdk/OPENUSD_MIGRATION_MATRIX.md)，所有候选仍需真实接口和测试。

|顺序|工作|验收|
|---|---|---|
|P0-1|锁定获批 C1v2 图、参数、镜头、光照、颜色管理、源版本和可复现数据。核对 75 项归档与现有工作副本差异|签字或评审记录对应哈希。Gold Standard 只读，缺批准则不替换|
|P0-2|对 geo.contour.round、geo.curve.cubic、geo.surface.loft、geo.surface.padded、geo.field.pressure 和 qa.data.compare 做依赖及授权检查，按原接口移植纯计算|同一输入/seed 对照轮廓、点序、索引、压力和弧长。先锁误差预算和失败样例，测试不导入 bpy|
|P0-3|实现 io.usd.mesh、io.usd.primvars、io.usd.shade 最小适配，程序生成单垫局部测试件|Z-up 局部到 Y-up 引用根、米制包围盒、normal、none 细分、vertex 和 faceVarying st、绑定、相对引用及独立重开通过|
|P1-1|案例层组合轮廓、接缝、老化，保留原 recipe ID 和种子，分离 looks、geo、override|同机位白模、侧光、微距与获批程序化基准对照，记录像素差异和人工意见。出现回归可回退生成器及层版本|
|P1-2|比较 OpenDCC 的 UV、UsdShade、软选择命令和 SDK 接口|分别记录交互、落盘、无头可用性，先验证再开放工具。每项有契约、失败测试、示例和审批|
|P2|评估外部求解、HGR 通道和 Agent 调度|另列预算、许可和模型授权。独立验证后才能承诺后端或大规模制作|

不自动重建整沙发、导入扫描资产、调用模型或修改 Blender 基线。
