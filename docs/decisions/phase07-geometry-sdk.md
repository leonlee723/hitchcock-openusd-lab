# Geometry SDK 0.7 · 首轮设计

在 world.effective 的显式 geometry 视图公开有界普通 CPU 值调用，在 resolve 解析独立 ID。保留原五项 World 合同及 catalog v1，写操作仅允许 managed typed op，经计划、验证、人工审批和 CAS 使用原发布服务。普通值层不导入 USD 或 UI。限定右手 Z-up local SI，Y-up 转换 (x,z,-y)，厘米按 metersPerUnit 缩放。浮点转换只在接口边界进行。

src/hitchcock/geometry 提供有限静态 polygon、曲线、参数形状、字段、属性、空间和代理。历史 portable 以同级项目为独立 oracle；采用独立实现或可溯源的用户代码。运行时不查找旧工程。三角查询视图保留原面与角索引，仅支持经验证的凸面。任意自交不作证明。划分原点序线性 refine 和真实 Far bake，禁止重细分。RTC 按请求重建，单独进程避免混合 ABI。阶段内不启用 GPU 或持久服务。

USD 适配层保持 Visual、Collision 与来源区分。有限圆角 loft 与拓扑不变变形先绑定 source hash，派生阶段复核，持久结果由 WorldProject 发布。Qt 只传参数。独立中型样例不具备发布权限。验证同份标准 USD 的 Storm、HdCycles CPU 研究图和既有物理数据入口，安排与上阶段宿主回归串行。
