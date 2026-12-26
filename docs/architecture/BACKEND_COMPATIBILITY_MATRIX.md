# 后端实证矩阵 · 2026-12-26

范围为 Ubuntu 22.04 x86-64、Python 3.12.16、RTX 3080 Laptop 16 GiB。证据位于 [报告目录](../../reports/phase-0-6a/) 的 gates、metrics2.log、measure.log、world 和对应日志。PASS 只覆盖本次参数。

| 维度 | Genesis World + Quadrants | Newton + Warp |
|---|---|---|
| 安装 | PASS 1.7.0 + 1.6.0，Torch 2.8.0+cu128，92 包 | PASS 1.9.0 + 1.20.1+cu12，含 newton-usd-schemas 0.9.0 共 5 包 |
| CUDA 约束 | PASS 实际复用本机 12.8.1 的九个库。Torch 仍需其他轮子 | PARTIAL CUDA 实跑通过，Warp 内建 12.9，不能按严格 12.8 交付 |
| P0 CPU / CUDA | PASS Rigid，接触默认 Newton 约束求解，25 次上限 | PASS XPBD 8 次，独立 CollisionPipeline |
| 数值核 | PASS 3 个规模，百万点 CUDA 热中位 103 µs，分配复制读回 19.02 ms | PASS 同输入 97.69 µs，分配复制读回 12.94 ms |
| USD direct | PARTIAL add_stage 读 A/B，Box 的位置、边界和质量一致。B 惯量未按 m² 归一 | PARTIAL add_usd 保留路径和质量。A 转 Z 向上并有 X 轴旋转，B 保留 cm 和 cm² |
| 规范投影与提案 | PASS 合成审批、显式尺寸和密度建模、重建 | PASS 共享投影、锁定质量和惯量 |
| F01–04、06 与 A07 | PASS 受力、接触、滑动、停止与 reset | PASS 同项，含无动作、杀进程和恢复对照 |
| F05 关节 | NOT_RUN | PARTIAL 越限目标直接下发 FAIL，主动限幅和力矩复测 PASS |
| 形变 | NOT_RUN 版本具 PBD/FEM 接口，未做对应材料标定 | CPU PASS 固定与自由布料，软体仅带显式阻尼的较硬参数 PASS，原参数 FAIL |
| 感知 | PASS Rasterizer RGB、z 深度、ID。Nyx、IMU、ray NOT_RUN | 状态与接触 PASS，独立传感器 NOT_RUN |
| Exec | PASS 文件组合到 Quadrants 及 Genesis。原生直调 BLOCKED | NOT_RUN 对称组合。无自动迁移计划 |
| 状态与交接 | PASS 候选 pxr 回读 Newton 快照。Genesis 轨迹独立 bake NOT_RUN | PASS 实际 bake、Storm 回放、live 位置镜像。完整连续同步 NOT_RUN |
| 共存 | PASS Quadrants CPU / GPU 与 GUI，进程级中止 | PASS CPU live，CUDA + GUI 压力 NOT_RUN |
| renderer | Cycles / OV RTX NOT_RUN | Cycles / OV RTX NOT_RUN |
| 其他系统 | Metal、ROCm、Vulkan 为上游编译器声明，均 NOT_RUN | Windows/Linux CPU 和 CUDA、macOS ARM CPU 为上游声明，其他平台 NOT_RUN |
| 升级风险 | 强绑定 Quadrants，Torch、Madrona 和图形栈冲突面较大 | Python 依赖较少，仍需重验 Warp 二进制、单位和约束行为 |

## 导入字段对照

| 组合字段与 oracle | Genesis direct | Newton direct | 显式 adapter |
|---|---|---|---|
| LightBox 路径与 package 标签 | link path 可见，actor 顺序不同 | body_label 保留 | 用稳定 path/id，标签只留投影，不用下标跨模型寻址 |
| 位置与半长 | 两组 x≈−1.7，z≈1.8，AABB 宽 2。非均匀缩放有警告 | B x=−170，z=180，半长 100/50/50 | SI 中心和尺寸，初始无旋转 |
| 质量与 Ixx | 2/6 kg，轻箱 A≈0.3333，B≈3333.33 | 同左，COM 零 | 轻箱 1/3，重箱 1 kg·m²，COM 零，轴对齐 |
| 碰撞和材质 | 静态支撑、两动态体，具体摩擦读回未证 | 视觉 flags 1，proxy 6，proxy μ=.5 | 只用代理，视觉不重复碰撞。Genesis 使用默认接触模型，Newton 显式 restitution=0 |
| 时间、重力、语义 | 未验证 direct 的场景上下文等价 | 同左 | 手动读 Stage，重力、24 fps、单位、初态及运动再验 |
| 关节、复杂缩放、扩展 schema | NOT_RUN | NOT_RUN | 超出 box-v1 |

直接导入的取值不能一概认作后端错误，需先明确求解单位。两者都没有获得任意 USD 无损往返资格。
