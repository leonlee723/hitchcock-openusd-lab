# 快照消费边界

[world_state.py](../../src/hitchcock/world_state.py) 以 legacy 适配冻结索引中的 Genesis 和 Cycles 记录。持久输入是 project、revision、closure、entities。运行中按 solver/build/device/run 隔离 step、seconds、单位、数组格式和 SHA。历史 seed 未知。真实样本取 SOURCE_PRISTINE 的 gs4，481×2×13 小端 float32 的第 80 步。没有把运行状态回写到权威层。bake 只生成待审核数据。

[调用与反例](../../experiments/world06b/test_runtime.py) 的 evidence 先执行 state, job, out = legacy(archive, index)，再调用 state.check(state)、job.check(job, out) 和 job.artifact.validate(out)。CPU 第 8 帧验证颜色文件路径、大小、格式、形状和散列。变更后端、时间、请求身份、状态或任意一个字节均拒绝。索引和原始实验目录必须来自可信基线，无法用外来文件自证。这里只支持锁定的 profile。

Signal 在指定实体、修订、帧、步数和时间窗上约束单位与形状。观察和动作仅验证数据，未驱动执行器。ExecutionReceipt 与协作租约测试覆盖子进程退出、超时和取消，不能证明 GPU 可抢占。GPU 串行，CPU、CUDA、OptiX 逐项显式选择。异常保留证据，不登记为发布。丢失身份、能力不明、设备不符都不能回落。通用渲染服务、动态状态桥和实时控制待 0.9c–e。
