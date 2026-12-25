# 0.5 决策记录 · General USD AI-Native DCC 的边界

2026-12-25，研究范围。依据本次 [Phase 0.5 任务](../../prompts/OPENUSD_PHASE_0_5_PROMPT.md) 与工作树新版 ROAD_MAP.md，输入摘要见 [清单](../../reports/phase-0-5/inputs.sha256)。保留 ROADMAP.md 和 ARCHITECTURE.md 中不同时间的约定及未提交编辑。新版路线图保持用户工作树原位，未纳入旧阶段冻结。

## 产品

首个产品是可独立安装、创作、运行和发布的通用 DCC。Standalone USD 后续需支持打开外部 Stage、报告依赖、显式另存派生层。托管 General Project 另有历史、审查和发布指针。打开外部文件不隐式变为项目。Core 可有 timeCode、Camera、动画、事件序列，无需 Film IR、Sequence、Shot、导演、剧本或角色概念。

Film 后置为第一方 Application Extension 或独立产品。0.6 只需明确扩展标识、版本、依赖、能力及注册/注销契约。2.1 起由 Extension Host 负责校验、加载、停用和资源回收，允许注册 Project Type、UI Action/Panel/Workspace 和 Worker。Agent、Skill、Tool 的声明交 Harness 管理，停用时先阻断新任务，再排空或取消存量任务，逆序撤销注册。Beta 限第一方，无第三方市场。Phase 1 的旧沙发纵向基准由 Codex 执行，此前不集成真实 Strands/OpenHands 产品流程。

## 计算和兼容性

- 普通库函数独立可调。OpenExec 仅评估已声明依赖的无副作用查询。author.publish、Undo、模拟步进、渲染各自具有提交、状态或外部资源语义，需走显式任务接口。细节见 [计算决策](../architecture/COMPUTE_ARCHITECTURE.md)。
- v2 保持 Native Build ID 严格相等和 BAD_PROJECT。0.6 分开处理进程 ABI、Project Protocol/Schema Version 和 Compute Backend Identity。即使双 SDK 能读同一标准 Mesh，也不能据此更改旧项目身份。
- 0.6R 用同一只读 Stage 和固定机位隔离比较 OVRTX 与原版 Cycles Hydra，核实许可证、可分发依赖、CUDA/驱动、材质、AOV、确定性、启动、峰值显存、取消与恢复。用户确认单一正式后端，HGR 独立研究。
- 0.9d 前核实 Newton/Warp 版本、许可、CUDA 12.8、GPU 共享预算、固定步长、初态、检查点与重放。基础物理与选定物理渲染均为 Beta P0。Worker 分开管理各自 GPU context，预算不足时排队，禁止把回调重算视作恢复模拟。0.5 未引入上述依赖，未开放注册入口。
