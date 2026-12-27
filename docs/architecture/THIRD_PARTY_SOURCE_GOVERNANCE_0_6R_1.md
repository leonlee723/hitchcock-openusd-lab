# 0.6R.1 源码治理

[统一索引](../../third_party/SOURCE_REGISTRY.json)给出七个目录与锁的关系。用受管 Python 执行索引中的 verify 命令取得 URL、上游提交、实际安装树与声明位置。核对本阶段锁的候选快照，未来变更应新增版本，不覆盖旧清单。再运行 scripts/subtrees.py verify 和 experiments/physical06a1/verify_source.py . custom，仅离线读取本机已有对象。

OpenDCC 按 upstream.lock.yaml 及其 build_adr 审查，保留独立 overlay。Agent 包按 scripts/subtrees.py 的 pin、sync、verify 更新，OpenHands 两包同版。物理组件按 [源码集成](PHYSICAL_AI_SOURCE_INTEGRATION.md) 单独导入、重放定制。Cycles 按[更新步骤](CYCLES_SOURCE_INTEGRATION.md)固定新 SHA、复核双源、重新筛选和比对逐文件模式、许可证，单独分支执行 subtree merge --squash，冲突先停，再复测构建与图像。当前上游树无补丁。已有邻版模拟与回退证据，真实未来更新 NOT_RUN。

保留 Cycles AUTHORS、Apache 2.0、cuew/hipew 修改版条款及逐文件声明。详见[清单](../../reports/phase-0-6r-1/dependency-license-inventory.json)。归档限本项目已审源码。OptiX 9.0 头文件仅获本机使用许可，驱动、CUDA、预编译库和内核不入库。发行与平台许可未完成审查。回退先从 baseline/pre-0.6R.1 开独立 worktree，已共享历史须另审 merge 第一父节点及后续依赖的 revert，禁止改写标签。
