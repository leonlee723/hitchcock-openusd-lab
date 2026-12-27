# 物理及语义证据

Visual 生成同色网格，单独的不可见 proxy Cube 使用 CollisionAPI。标签用 UsdSemantics.LabelsAPI 多实例，保留 legacy。MassAPI 只读已有质量，未知时不使用 schema fallback。测试的合成输入属于 AUTHORED，绝非 MEASURED，UNKNOWN 为空，DERIVED 惯量绑定输入、公式和假设。ESTIMATED 不进入本实现。证据的 REVIEW_REQUIRED 表示计划时状态，提交由独立票据和 revision receipt 证明。solverInput 仍为 false。既有质量不随外观改变。

令 u 为米每场景单位，k 为千克每场景质量单位。SI 长度、线速度和加速度分别除以 u，质量除以 k，惯量除以 k·u²，角速度从弧度每秒转度每秒，秒乘 timeCodesPerSecond。局部均质实心箱体质心在原点，主轴对齐，Ixx=m(y²+z²)/12。Z-up 箱体交换 Y、Z 方向的边长与惯量。拒绝复杂父变换、非静态和未知假设。V0/V1 验实际网格 extent、覆盖、质心、质量、标签和惯量。相对容差 2e-6，惯量绝对容差 1e-10，其余 1e-6。V2/V3 未执行，不能据静态检查宣称真实动力学正确。
