# 构建与运行时身份

本次实验分开管理四个值。

| 值 | 依据 | 不保证的内容 |
|---|---|---|
| 上游身份 | URL、tag 对应 SHA、原始 tree、筛选规则和选中 tree | 本地补丁、最终二进制 |
| build_id | 对 inputs 做排序、紧凑 JSON 和 SHA-256。含两组件来源、目标平台与 ABI、锁、工具哈希、构建配方和 Git 补丁。原版与定制版各有独立导出仓库 commit。 | 同一配方逐字节重建、源码审计正确性 |
| artifact sha256 | 对最终 wheel 的全部字节计算，另存 METADATA、RECORD、WHEEL、文件清单。参考环境按冻结的 PyPI 记录、gen.lock、实装 RECORD 识别。 | 真实 dlopen 来源、运行设备 |
| 运行凭证 | 固定清单摘要、启动前解释器与锁、任务后模块和 maps、设备、探针行为以及退出码 | 进程隔离不等于恶意代码沙箱；凭证不是远程认证 |

清单 pin 由构建侧生成，使用独占写入。重建必须在新的实验目录和独立分支审核新的 pin，禁止按正在运行的包自动改写期望。版本相同不足以选择产物。uv 的 direct_url 可能只有 URL 和空 archive_info，因此另校验 wheel SHA、实装 RECORD 的路径与文件级摘要。编译日志属于证据，与输出摘要分离。Python wheel 可带 zip 时间，CMake 可能包含导出根信息，未承诺位级复现。更新演练的增量链接单独标明。

launcher 传入受控环境和 -IB。每次工作进程入口核对 soabi、解释器、模块位置、90 个依赖的版本和位置、核心包 metadata/RECORD 及关键源码、.bc、shader、.so。启动快照在导入计算库前写入。原生库实际路径需在映射中，核心 commit 和诊断行为须匹配。结束时检查已导入模块、加载库、指定 CUDA 12.8.1 库与设备。CPU 作业也预加载同一组 Toolkit，设备以实际 arch、Genesis backend 和 tensor 复核。Windows/Mac、其他驱动与多 GPU 未纳入。

结果消费者要求 result.rc=0、verified 对应锁定 manifest 和任务，并验证输出文件及原始 revision。失败日志、残缺数组或 worker 被停掉均不能当作完成。启动核验成本记录在 startup.check_s，编译与模拟不逐步重算所有哈希。无意依赖漂移、错路径与残缺产物是威胁模型；不检测所有动态加载、瞬时替换、恶意修改的 launcher 或全部间接依赖篡改。后续 Provider 应把只读信任根和任务发布事务交由独立进程持有。

错误码覆盖 WRONG_SOURCE、WRONG_BUILD、ABI_MISMATCH、DEPENDENCY_MISMATCH、UNAVAILABLE_DEVICE、INVALID_ARTIFACT。操作系统锁竞争返回 BlockingIOError，协调侧拒绝未验证结果。底层库自身的错误保留原异常和非零退出码。
