# Phase 0.6A · 物理创作与仿真后端评估

2026-12-26 · 实验结论 **Limited，待评审**。建议先选 Genesis World + Quadrants，限定在显式 SI 投影、受控刚体和独立进程。Newton + Warp 是备选。主线实测通过，进阶分项仍有失败和未测项。未切换正式后端，未启动 0.6R。

- **本机 CUDA 可以复用。** Ubuntu 22.04，i7-11800H，RTX 3080 Laptop 16 GiB，sm86，驱动 580.196.07。nvcc 12.8.93 编译，运行时 12080，31²=961。子进程按 /usr/local/cuda-12.8 的 version.json 锁 12.8.1，先加载匹配的动态库，再导入 Torch。矩阵乘、卷积及两次真实 Genesis GPU 仿真通过。见 [GPU](phase-0-6a/gpu.log)、[Torch](phase-0-6a/cuda_check.log)、[两次进程映射核对](phase-0-6a/audit2.log)。
- Toolkit 覆盖 cudart、nvJitLink、nvrtc、cuBLAS/Lt、cuFFT、cuRAND、cuSPARSE、cuSOLVER 九项。libcuda 由驱动提供。Torch 2.8.0+cu128、cuDNN、NCCL、cuSPARSELt 等仍需 Python 环境依赖。16 个轮子来自本机 uv 缓存，重封装前核验 RECORD。安装仍保留包元数据和库副本。初装曾自动下载两个 12.9.86 依赖共约 123 MiB，已换回 12.8.93。没有重装系统 Toolkit。Warp +cu12 自报 12.9，**不认定为严格 12.8**。实验根约 20 GiB，含缓存和中间环境。
- **OpenExec Limited**，实际数据组合通过，直接调用 Quadrants 被版本接口限制。**Cycles 和 OVRTX NOT_RUN**，仅交接，Storm 不能代替 Cycles。未使用外部模型、AI 服务或真实 Agent。

## 索引与分母

[复现顺序](../experiments/physical06a/README.md) · [架构](../docs/architecture/PHYSICAL_AI_ARCHITECTURE.md) · [对照矩阵](../docs/architecture/BACKEND_COMPATIBILITY_MATRIX.md) · [Adapter](../docs/architecture/SIMULATION_ADAPTER_CONTRACT.md) · [物理提案](../docs/architecture/PHYSICAL_AUTHORING_CONTRACT.md) · [ADR](../docs/decisions/phase06a-physical-backend-assessment.md) · [学习笔记与上游链接](../docs/learning_notes/phase-0-6a-physical-ai.md)

覆盖 13 个研究 Gate，按下表 10 PASS、3 PARTIAL。研究 PASS 仅表示对应限定目标有可复核结果。能力状态另列。表中命令名在 [gates](phase-0-6a/gates) 第一列，第二列为实际退出码，余下为完整命令。除标注外均为 0。证据相对 phase-0-6a/，同名 .log 和 .time 记录输出和资源，world/ 为精选产物。本机原始根 .lab/physical06a/world.BTGVLpa2。另见 [本地索引](phase-0-6a/local-files.json)、[交付白名单](phase-0-6a/delivery)及 [摘要](phase-0-6a/checksums.sha256)。

| Gate | 研究 | 实测、能力与限制 |
|---|---|---|
| A01 | PASS | entryhash、entrylocal、worker、release，进场检查及授权冻结见 entry、refs、dirty、freeze、after。仅 0.5 清单 |
| A02 | PASS | pxr、nvcc、gpu、repack、cuda_check、warp12、audit2。gen-packages.json 92 包与 nw-packages.json 5 包匹配锁。源码 sources 与 platform。其他平台 NOT_RUN |
| A03 | PASS | cpp、measure，world/measured/raw.json。6 路 FP32，18 个新进程，全部满足 oracle。FP64 仅参考计算 |
| A04 | PASS | make、project 1 → project2、importgenA/B、importnwA/B、audit2。world/A.review.json 等。direct PARTIAL，显式 PASS，真实项目签批 NOT_RUN |
| A05 | PASS | nt1–5、gs1–5 及对应 v 校验。两引擎两设备均通过 F01–04、06，F05 初试 hinge 1，bounded 0，限定 PASS |
| A06 | PARTIAL | deform 1、deform2 1、drag 1、stiff 0。Newton CPU 布料通过，软体参数敏感。Genesis PBD/FEM 与 GPU 形变 NOT_RUN |
| A07 | PASS | ctrl、coast、replay、camera、unit。真实推力及停推反馈、无动作对照、单帧 RGB/depth/ID 通过。PID、IMU、ray、Nyx NOT_RUN |
| A08 | PASS | execinput、qcpuwarm/cold、qcudawarm/cold、bake2、label。world/exec.json 和 bridge-*.json。Route A PASS，Route B BLOCKED |
| A09 | PASS | ga0、ge0、ge2、ge3、veg0、veg2、audit2。普通/Exec 真实建模，尺寸失效后显式重建。未跨 revision 复用旧状态，直接链接 NOT_RUN |
| A10 | PASS | pack、bake、formal 1、debug 1 → bake2、formal2、checks2、nwread、genread、viewport、liveview、afterlive、portable、checkfinal。离线回放和有界位置镜像 PASS，完整同步 NOT_RUN |
| A11 | PARTIAL | idle1–3、loadcpu、loadgpu、cancel 124、lost、metrics 1 → metrics2。5 轮真实 GUI，通过进程回收与异常退出；GUI 先断开的租约接管、完整并发压力 NOT_RUN |
| A12 | PARTIAL | unit、audit2、badinput/stale/nodevice/missing 各 1 为预期拒绝，recover、cleanretry、finalcheck、endhash、endlocal 通过。regression 143 → resume 0。完整旧回归结果已补齐。未实现通用恶意响应隔离和完整关节负测 |
| A13 | PASS | 由 metrics2、audit2、分项记录和源码审计形成矩阵、ADR 和合同。产品路线待确认 |

## 关键数据

### 数值核及求解

固定 seed 6081。小核将点绕 Z 转 90°，平移 (0.25,−0.125,0.5) m 并返回原始半径。手算三点与独立 double 矩阵/范数对照。每路 100、1 万、100 万点分别测 3 进程，每次 12 轮去掉前 2 轮，共 30 个热样本。进程冷启动保留磁盘缓存，首调用含编译可能性，显存为全卡采样。百万点最大绝对误差 <2.81e−7。详见 [measure.log](phase-0-6a/measure.log)。

| 百万点 | 热调用及同步 p50 / p95 µs | 分配、复制、读回中位 ms |
|---|---:|---:|
| C++ CPU | 3027 / 4202 | 5.70 |
| NumPy CPU | 37116 / 43974 | 2.71 |
| Quadrants CPU | 1329 / 1985 | 25.17 |
| Warp CPU | 3781 / 4450 | 6.64 |
| Quadrants CUDA | 103 / 347 | 19.02 |
| Warp CUDA | 98 / 130 | 12.94 |

小任务优先普通路径。CPU 并行度和实现不同，热调用不含往返。只有批量复用设备数据才值得进一步评估 GPU。CPU/GPU 仿真启动和步进见 [metrics2.log](phase-0-6a/metrics2.log)，首次 Newton CUDA 的 111.52 s 步进含 JIT，后续 B 为 1.76 s；Genesis 对应 2.18、1.91 s，但首次构建约 84 s。采样窗口内总显存峰 Newton 748、Genesis 758 MiB。各自一次，不能作稳定排名。

[预设阈值](../experiments/physical06a/limits.json) 在建模前记录。两个相同外观箱体从 1.8 m 静止释放，地面 μ=0.5，前 0.1 s 同受 12 N。无力时水平速度为零，有力时 2 kg、6 kg 对应 0.6、0.2 m/s。滑动后静止。240 Hz GPU 的 A/B 位置最大差均为 0，前 0.375 s 下落最大误差 7.66 mm。Newton 首次接触计数在 0.479 s、最大穿透 4.79 mm，Genesis 为 0.521 s 和 19.92 mm。计数含接触裕量，穿透用中心高度估计。480 Hz CPU 穿透分别 2.03 和 13.57 mm。详见 vnt4、vgs5、vnt3、vgs3。门槛用于小场景研究，不表示工程精度。

### 组合、进阶和视口

- Exec 继承 phase-0.5 独立插件，S0 激活前九项，重复请求为零，宽度从 2 到 3 触发 0–3，移动变换只触发 2，独立 Marker 权重只触发 8，unused 无触发。另编译只改变调用方的 label.sh，SetDisplayName 后计数向量不变。时间采样宽 2.5，新进程重开恢复宽 2。两设备、六版本、普通与 Exec 两路共 24 次 Quadrants 输出经独立解包比对。每次仍调度，不宣称作业缓存或零拷贝。ge3 对应独立 Marker 改动，显示名另测。显式重建后质量不变，AABB 和惯量随宽度变化。
- 关节直给 0.7 rad 超出 ±0.4，实际停在 0。改为上限内 0.39 并在后半段施加 1 N·m，达到 0.400005 rad。布料 35 点，弹簧刚度 2000、阻尼 1、每点 0.02 kg、半径 1 cm。固定边保留 0.4 m，另端落到约 0.01 m，取消固定则整体落地。软体 27 点、0.08 m 单元、密度 1000 kg/m³，固定左面，右面各点 −1 N 持续 0.1 s。μ 与 λ 从 10 kPa 改到 100 kPa 并保留额外阻尼后，右面平均 x 从 0.160 到 0.15561，卸载后 1 s 时为 0.15827 m。仅验证恢复趋势。
- [Genesis 静态标靶](phase-0-6a/world/sensor.png) 是独立 160×90 Rasterizer，t0，相机 (0,−3,0) 朝原点，Z 向上，FOV 40°。中央及偏轴深度均 2.5000024 m，ID 1，背景 0。原数组 sensor.npz 在本机。此镜头未与 Cycles 对齐。
- [交接](phase-0-6a/world/handoff.json) 对应 Newton CUDA nt4，/World/Cameras/Front，960×540，镜头 45，孔径 27×15.1875。标准 motion.usda、cloth.usda、softstiffdrag.usda、quadrants.usda。旧 Exec 的 .lab/compute05/run.vhcwc2lu/S0.usdc、S2.usdc 通过原清单核验。正式 SDK 与两候选均重开，检查姿态、尺寸、速度、材质、点和索引。关掉 solver 后 Storm 的[初始](phase-0-6a/world/view.Vjcp8Y63/f0.png)、[运动](phase-0-6a/world/view.Vjcp8Y63/f8.png)、[接触后](phase-0-6a/world/view.Vjcp8Y63/f24.png)、[末帧](phase-0-6a/world/view.Vjcp8Y63/f48.png)已实际检查，两箱落上支撑，蓝色采样中心 y 约 188、263、367、367 px。
- [在线](phase-0-6a/world/view.xEVU2nm0/viewport.json) 由另一 CPU 仿真每十步原子替换位置，在上述 stage 的 session layer 写入并匹配显示时间。22/48 帧展示，26 帧被较新状态替代，480 步完整。接收值逐一与最终数组比对，写出到截帧中位 454 ms，范围 327–679 ms，含人为节流和截图。姿态其余部分沿用烘焙。不能由此认定全状态实时交互。
- GUI 共存原脚本计时含启动。空闲三次 31.06、33.08、34.04 s，单 CPU 负载 41.72 s，单 GPU 负载 35.64 s。每轮 12 个回复均有事件脉冲，包含 NOT_OWNER 和 REVISION_CONFLICT。GPU 并行轮进程组负载收到 SIGTERM，全卡峰 1062 MiB，回复所报耗时中位 667 ms。原超时未放宽。旧 C52 根因仍未知。没有测试 Cycles 共存或单 kernel 抢占。

### 失败、回归与边界

E01 首次单位检查 API 不存在。E05 两个 direct importer 的单位差异。E07 float 小转角回读失败，替换为新的 double op 后保留原判据。E11 初次布料不稳、软体过冲和越限目标见失败日志。E12 首次资源汇总未处理退出中的进程缺 VmHWM，改为仅汇总有效读数。预期负例包含数组非连续、NaN、单位、质量、惯量、审批冲突、错版本、丢失依赖、不可用设备、无效 dt 和不完整输出。超时 124，强杀仅作用于专属 worker，退出 −9 后无 session，重跑位置差 0。未测恶意并发替换与安全沙箱。

[完整 pytest](phase-0-6a/regression/full.log) 202 passed，含 24 条新增，0 失败、跳过或 xfail。首次 recheck 在随后 replay 期间被终止，记录 143。用原脚本仅去除已过的 full 行，新目录执行[余下 19 项](phase-0-6a/resume/commands)，均符合预期。MaterialX discovery 的 2 是正式环境预期限制，候选和可视对照另过。历史层、IPC、Build ID 拒绝、geometry、原生及发行、摘要复查见 resume.log。受控历史文件复核 0.4 为 111 项交付、105 个本地对象，0.5 为 110 项交付、595 个本地对象。独立研究探针不计入 pytest 数。

进场 HEAD 6eb427b2fbcf0ccdcffcd41194fea6b8be64419f，空暂存。经授权仅提交 reports/phase-0-5/delivery 的 110 项，commit 1e58d86e5f50cec210f833bd7e25ade30bac49e6，annotated tag phase-0.5 对象 3197fa0aa5bde6c1f76d24de61d55eb6bfd192d1。保留冻结日志原有尾空白和用户工作。未推送、未提交 0.6A。建议审核刚体范围、接触误差与单 GPU 顺序策略，再决定是否批准 Genesis 为首选并在下一阶段验证 Cycles。
