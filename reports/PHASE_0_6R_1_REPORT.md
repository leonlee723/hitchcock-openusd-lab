# Phase 0.6R.1 · Cycles 源码集成评估

2026-12-27 · 本地候选，待审查。建议采纳锁定源码供本机研究。DCC 渲染与 Physical AI 均为 Limited。Storm 继续编辑，Cycles 仅在显式选择并通过预检的场景中使用。

**主线**的正式编辑与发布回归保持通过，本期未开发 Agent 产品功能。**Cycles** 三设备渲染与第二前缀重建成立。**OpenExec** 独立计算及 USD bake 通过，未证明 Hydra 直接求值。

研究状态表示是否取得可判定证据。能力仅在表列范围内验收。原生 MaterialX、默认深度精度和运动模糊失败，不能用于依赖这些能力的制作。见[分项记录](phase-0-6r-1/gates.json)。

| Gate | 优先级 | 研究 | 能力 | 路径 | 验收范围 | 限制 |
|---|---|---|---|---|---|---|
| C01 | P0 | PASS | PASS | Git | 前置同步和保护 | 无 |
| C02 | P0 | PASS | PASS | Subtree | 锁定筛选树与模拟更新 | 未验证未来真实版本 |
| C03 | P0 | PASS | PASS | native | 独立前缀重建与 12 组复测 | 仅 Linux 本机 |
| C04 | P0 | PASS | PASS | adapter | 显式 Mesh 与基础灯光 | 原生 Sphere 缺失 |
| C05 | P0 | PASS | PASS | adapter | PreviewSurface 线性纹理与基础 AOV | sRGB 标签无效，实例 ID 不可用 |
| C05-MX-Native | P1 | PASS | FAIL | native | MaterialX 红蓝对照 | 网络不可得 |
| C06 | P0 | PASS | PASS | native | 三设备 48 次渲染 | 仅小图和 sm86 |
| C07 | P0 | PASS | PASS | adapter | 物理轨迹和计算输出经 USD 成像 | 需 CPU bake |
| C07-GPU-Interop | P0 | PASS | PASS | adapter | 同进程别名探针和标准交接 | 别名仅到 PyTorch |
| C07-GPU-Consumer | P1 | NOT_RUN | NOT_RUN | native | 直接消费外部显存 | 未找到安全导入入口 |
| C08-Contract | P0 | PASS | PASS | adapter | 帧时间与深度 ID 对照 | 限定相机与掩码 |
| C08-Accuracy | P1 | PASS | FAIL | native | 默认动态深度 | 默认超 2 cm |
| C09 | P0 | PASS | PASS | adapter | 本地受信任 Worker 和 GUI 共存 | 无流畅度保证 |
| C09-GPU | P0 | PASS | PASS | adapter | 单卡串行租约 | 协作式预算 |
| C09-GPU-Concurrency | P1 | NOT_RUN | NOT_RUN | native | 重负载并行 | 未授权 |
| C10 | P0 | PASS | PASS | adapter | 代表回归与第二前缀关键重放 | 未一次性全量重放 |
| C11 | P0 | PASS | PASS | ADR | 三项建议与移交 | 等待用户审查 |

## 前置归档与隔离

用户原有提交 2114438 已推送，包含 0.6R 的 226 项交付。按授权另将工作区设置及任务附件提交到 8d1b780。两次 push 返回 0。origin 独立查询结果如下，完整 ref、时间、命令、回退入口见 [checkpoint](phase-0-6r-1/pre-phase-git-checkpoint.json)。

| 远端 ref | 注释标签对象 | 指向提交 |
| --- | --- | --- |
| integration/opendcc-phase0 | 分支 | 8d1b7807c11354b1bf7fb878795b89337ece777c |
| phase-0.6R | 168ce86a9a1a36250f3021e5b6c4d88d3e83e2c4 | 2114438f9d06069de64c6f98533c7127fa0f79a8 |
| baseline/pre-0.6R.1 | a2a4fe89433f847729374ba979a045343028bf63 | 8d1b7807c11354b1bf7fb878795b89337ece777c |

候选分支 `integration/phase-0.6r.1-cycles-source` 位于原仓库下 `.lab/phase06r1.shVCGEgq/candidate`。只提交本地授权范围，不合并、不推送、不创建 phase-0.6R.1 验收标签。用户重启后原工作树新增 .vscode/settings.json 的扩展进程配置，保持未提交。恢复基线可运行 `git worktree add --detach ../baseline-review baseline/pre-0.6R.1`。不移动原分支。0.6R 的 R10 保持 PARTIAL。

## C02–C03 来源、构建和中断

[来源](phase-0-6r-1/source-lock.json)为锁定 7c48cb71，原 tree 48714ef3。1,010 个 blob 共 9,738,219 字节，过滤树 a49d75fa，筛选提交 f0c7505，squash 导入 0b7cc9c。重复筛选一致。独立演练采用模拟邻版，实际执行无冲突合并、冲突拒绝、revert 和补丁重放，[日志](phase-0-6r-1/update-rollback/drill.log)及[树比较](phase-0-6r-1/update-rollback/check.log)可查。未定制上游代码。独立适配、控制实验和日志都不属于第三方前缀。

[运行身份](phase-0-6r-1/build-identity.json)和[许可](phase-0-6r-1/dependency-license-inventory.json)分别登记。正式 OpenUSD 26.11.1、Python 3.12.16、GCC 12.3 与 Clang 14，主机 C++17、Cycles C++20，使用本机 CUDA 12.8。用户审阅并同意本地使用 OptiX 9.0 头文件，锁 fff65c2，源码最低要求 8.0。驱动 580.196.07，RTX 3080 Laptop，sm86。编译使用最多四路，运行重负载串行。未改系统或分发 SDK、驱动、内核及预编译库。

- first 为新 CPU/CUDA 对照，second 为三设备候选，repeat 为第二套三设备空前缀。构建均从候选 third_party/cycles 编译，分别有 CMakeCache、compile_commands、Ninja 记录、host、安装目录和进程 maps。second 的 hdCycles.so SHA256 为 5df8d054e0b66c1aed4a13b43fd7a9e08d43620773b64f0c54fdd4f656d828ab，Build ID 4214ec24ce09c9f56c2380aa27728ba83b9c757a。
- 多次会话中断。first 在 171/198 处续编，second 与 repeat 各自从本次新目录的 Ninja 记录恢复。缺失调度回执的内核重新编译。开启多设备编译依赖并行，保留并发上限。没有复用旧插件、旧内核或另一前缀的目标文件。原日志见 first/build.log 和 resume.log、second/build.log 和 resume.log、repeat/build.log 和 recover.log。恢复前单个 cubin 字节与旧锁相同，不能单凭 SHA 证明构建来源。
- dynamic1 缺 dynamic.py，dynamic2 缺调度退出记录，保留目录，dynamic3 完整复跑。SOURCE_PRISTINE48 与 gpuFailwrong 的中断目录单独保留并从头重试。缺失回执不计成功。没有完整单次无人干预重放的证据。
- 构建失败 E02。MX 候选先补已有 Xt 路径，再仅在 Linux MX 链接阶段排除未使用的 Metal 目标。预检拒绝和能力失败分开记录。细节见[学习笔记](../docs/learning_notes/phase-0-6r-1-rendering.md)。

## C04–C06 成像结论

[三模式原始统计](phase-0-6r-1/device-comparison.json)和[同色彩转换对照](phase-0-6r-1/renders/comparison.png)覆盖 320×180、8 samples、seed 0、自适应与去噪关闭、max bounce 7。每场景每设备 1 次首请求加 3 次暖缓存的新进程，48/48 获得合格缓冲区。下表给出暖态端到端中位数，单位秒。CUDA 与 OptiX 使用同一物理卡。wall 包括进程启动、同步和监测，不含排队。编译与设备准备另列。只有每设备首组是空应用缓存，后续组首请求可能复用设备缓存，不能解释为系统全冷或常驻 worker 性能。测试期间有受控 CPU 编译负载。

| 场景 | CPU | CUDA | OptiX | CPU/CUDA | CPU/OptiX | CUDA/OptiX |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 原生诊断 base | 0.453 | 0.858 | 1.084 | 0.528 | 0.418 | 0.792 |
| 显式几何适配 | 0.503 | 0.840 | 1.239 | 0.599 | 0.406 | 0.678 |
| 细分、实例、纹理、面积光 | 0.654 | 0.906 | 1.373 | 0.722 | 0.476 | 0.659 |
| Genesis 第 8 帧 | 0.453 | 0.954 | 1.222 | 0.475 | 0.371 | 0.780 |

首个 base 请求分别约 0.453、0.860、4.219 秒。OptiX 模块创建约 2.893 秒。实际 device=OPTIX、PTX 模块、BVH 日志与 libnvoptix 映射同时出现。首请求两两对照最大线性 RGB MAE 约 4.4e-6，内部 ID 不同数 0，最大深度差约 5.73e-6 m。均满足原 1e-4 阈值。小图短作业优先 CPU，不能外推生产分辨率或更高采样。

[几何与照明](phase-0-6r-1/renders/controls.png)表明三设备都可忠实再现同一原生缺陷。base 里的 Sphere 缺失，不能凭跨设备一致判定正确。独立 GeomUtil 层恢复球与两个实例，解析球框精确匹配，中心深度误差 0.483 mm。父级变换的普通 Cube 可见 1,199 像素。direct 最大线性 RGB 6.522e-5，旧输入未改。光强翻倍、曝光加一和球灯强度翻倍均得到 2 倍 ROI，关闭灯为 0。normalize 关闭与打开之比和 π sin²(0.53°/2) 一致。见[测量](phase-0-6r-1/controls.json)。

[材质色格](phase-0-6r-1/renders/uv.png)验证两个平面的 32/32 个取样点及翻转。E08/E09，PNG 的 raw 与 sRGB 完全相同。用常量 shader 校准，红蓝原值 MAE 约 0.00005/0.00029，线性化参考约 0.129/0.150。受控 sRGB 逆传递后写独立 8 位线性纹理，MAE 降至 0.00117。只建议已知来源和经校准的显式 bake，详见[校准](phase-0-6r-1/color-calibration.json)和[派生结果](phase-0-6r-1/color-bake.json)。专业色彩管理未通过。

MaterialX 分层结果为正式 discovery 预期 rc 2、三组组合失败 rc 3，独立 SDK 1.39.5 组合和 Storm 控制通过。新 MX 版插件实际运行 10 次，亮场红、蓝、flat 三个缓冲区 SHA 相同，中心 ROI 均约 (0.592,0.592,0.592)。material.cpp:291 报取不到材质网络。相同条件 PreviewSurface 红蓝控制成立。[MX 数据](phase-0-6r-1/mx.json)。着色网络失败独立于组合。原生支持不验收。

## C07–C09 物理、传感器及资源

[四帧图](phase-0-6r-1/renders/motion.png)包括 Newton 和 Genesis SOURCE_PRISTINE 在 0、8、24、48 的真实轨迹、编辑视口和相机 sensor。另测 SOURCE_CUSTOM 第 8 帧。刚体边界最大误差 0.464 px。18 个 Exec 输出和两轮 10 个 Quadrants 输出各与基线相同。四份 CUDA 结果重新导出 USDA 的字节完全匹配。S0/S2 宽度 122/184 px，q-exec0/2 高度 93/139 px。布和软体各三帧[近景](phase-0-6r-1/renders/deformation.png)有效，拓扑稳定，软体形变小，不能据此保证最终艺术质量。

传感器默认静态 mask 差异 147，关闭 MSAA 为 0。动态同一轨迹、相同 58,740 内部样本（不删地面），ID 差异都是 0。默认超出 0.02 m 的 16,441 个样本中有 16,284 个来自地面，最大差约 0.10126 m。诊断单采样为 0 个，最大差 0.000461 m。独立解析射线掩码有 58,739 个样本，和原固定掩码分开统计。默认深度仍 FAIL。见[同掩码比较](phase-0-6r-1/sensor-pair.json)、[解析对照](phase-0-6r-1/sensor-default.json)和[单采样](phase-0-6r-1/sensor-single.json)。

Genesis 及其内部 Quadrants 合并记账，dynamic3 峰值采样 519 MiB，独立 Quadrants 250 MiB。CUDA 和 OptiX 暖态采样约 1.1 GiB。协作锁拒绝超预算、重复占用超时、排队取消、并发提交串行执行、崩溃、超时、隐藏设备、实际请求设备不符和恢复均留记录。未测重负载并行。DLPack 49,152 字节在同 GPU 和同当前上下文验证别名和独立 clone。Hydra 路径实际从 VtVec3fArray 复制，不能声明跨进程零拷贝。详见[资源](phase-0-6r-1/gpu-resource-metrics.json)、[租约](phase-0-6r-1/gpu-lease-trace.json)及[互操作](phase-0-6r-1/gpu-data-interop.json)。

正式 GUI 与独立 CPU render 同时工作，时间线四帧成功。Newton/Genesis 心跳 p50 约 50/50 ms，p95 约 1775/1310 ms，最大约 2000/2000 ms。只证明响应恢复和结果正确，不能承诺连续流畅。正式 slice、authoring-slice 均通过。141 个完整缓冲区记录中包含诊断与暗场，12 个未完成产物为负测或正式 MX 拒绝。另保留中断目录。详见[分析](phase-0-6r-1/analysis.json)和[逐任务状态](phase-0-6r-1/trace.json)。

## C10 回归与复现

- [原 236 项](phase-0-6r-1/regression/pytest.log)和[新增 31 项](phase-0-6r-1/regression/readback-test.log)均通过，rc 0。新增测试包括先前的 27 项，另以真实输出副本注入缺通道、截断、翻转一字节，并检查三组组合错误被拒绝。未改原始数据。[完整回读](phase-0-6r-1/regression/readback.log)覆盖 first 9、second 141、repeat 12 份回执，每份 5 个通道。检查长度、请求与摘要，内容能力另判。
- [关键回归](phase-0-6r-1/regression/old.log)覆盖 native geometry、层保存回退和材料，对照[求值结果](phase-0-6r-1/regression/exec.log)及[正式 GUI](phase-0-6r-1/regression/second-gui.log)。正常用例 rc 0，拒绝项按预期非零。没有运行完整物理解算器套件、跨平台、其他 GPU 架构、重负载 GPU 并发、CUDA IPC 或 Cycles 外部 GPU buffer 消费。未改正式注册表。
- [关键重建](phase-0-6r-1/rebuild-check.json)比对独立安装路径、请求与来源、五通道原始值。CPU、CUDA、OptiX 各四组，12/12 满足颜色 MAE、深度最大误差各不超过 1e-4 且 primId 完全相同。通过不代表两套二进制逐字节一致。分步执行与恢复过程约占用 20 GiB 磁盘，复核时剩余 104 GiB。未在当前剩余空间再次启动要求 120 GiB 的完整流程。
- [历史清单](phase-0-6r-1/protection/history-after)覆盖 0.4、0.5、0.6A、0.6A.1 和 14 项交接。[0.6R](phase-0-6r-1/protection/render-after)复核 226 项交付和 1,623 项本地工件。保护范围包括旧物理目录、旧渲染目录、正式 SDK、release 和解释器。[退出复核](phase-0-6r-1/protection/exit.log)核对元数据及 25,385 个关键文件。另按旧合同复核 329,442 条 SHA256 和对应目录元数据。历史清单不作修改。
- [交付清单](phase-0-6r-1/delivery)覆盖相对前置标签的候选变更。[摘要](phase-0-6r-1/checksums.sha256)不自含，[本机索引](phase-0-6r-1/local-files.json)保存原始数据、锁、日志和二进制位置。离线复核与空目录重建见[实验入口](../experiments/render06r1/README.md)。本机绝对路径仅作现场证据，跨机需重建环境。Git 空白检查的 26 处上游原始提示保留，避免改变筛选树。

## C11 审核与下一阶段

[能力矩阵](../docs/architecture/RENDER_BACKEND_COMPATIBILITY_MATRIX_0_6R_1.md)与[决策记录](../docs/decisions/phase06r1-cycles-source-integration.md)分开描述源码、DCC 和物理。Phase 1 若要求原生 MaterialX 或实例级分割，当前路径无法满足。建议优先审查 PreviewSurface、显式线性纹理和静态派生网格范围。运动模糊开关与基准结果相同，记 FAIL。精密深度和原生色彩转换也不在可用范围。

建议 0.6B 保持权威 USD 只读，传递带 revision 的 RenderJob 和可核验 Artifact，调度按物理卡串行。保留与正式 GUI 隔离的 Worker，显式拒绝未覆盖的材质、时间和通道。详见[构建身份](../docs/architecture/RENDERER_BUILD_AND_RUNTIME_IDENTITY.md)、[作业合同](../docs/architecture/RENDER_JOB_AND_ARTIFACT_CONTRACT_0_6R_1.md)和[互操作](../docs/architecture/RENDER_SIMULATION_INTEROP_0_6R_1.md)。待用户分别决定是否接纳本地研究源码、是否接受上述能力限制、是否允许合并及打标、是否启动 0.6B。
