# 0.7 Closeout 决策

保持同一 geometry07 target、CLI 参数合同、单次进程和原有 C++ 实现。当前机器能跨目录重现 ELF，因此沿用精确 SHA，拒绝未经审查的重锁。选用固定 native_job，无需增加框架或环境管理器。worker 与 client 使用同一份锁，原生调用实际加载目录只含三个授权链接。只由 prepare 写入构建目录，半成品或来源变化时停止。

重用正式缓存，重建每个受测根。历史清单与金样本仅提供对照，不向旧工程写数据。回归驱动按新实验目录重定位，保留原始阈值。故障、race、窗口和对照均调用原正式入口。受管写保留合成项目、权限、签发与可撤回边界。没有新增生产能力或 UI。

下一阶段设计应复用 effective registry 与 typed version、World 审批、receipt、选择和 revision。将输入类型、单位、上下限、分组、控件、选中对象及预览延迟与取消表达为 presentation metadata 和 operation/context 生命周期。分开纯值、受管写、只读与禁用，验证几何代表操作及一个合法的非几何只读能力。Material、Lighting、Camera 的真实能力后移到 0.8。本次未创建后续分支。
