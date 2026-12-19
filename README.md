# Hitchcock

> AI-native 影视制作 DCC · 产品架构评审稿 · 2026-12-19

本仓库是 Hitchcock 主项目，沿用目录名 `hitchcock-openusd-lab`。这里同时维护桌面产品、影视制作能力、实验和交付样片。创作者在 Qt Studio 中与副导演交流，通过三维视口查看、比较和修改作品。OpenUSD 描述场景，Python 程序和参数保留可编辑的资产来源。

## 第一项交付

创作者提出“为书房做一把适合近景的胡桃木椅子”。副导演委派道具师，道具师调用 OpenHands 编写生成程序。首轮同步验证 [NVIDIA USD Content Agents 材质工作流](EXPERIMENTS.md)，检查木框与皮革坐垫的选材、绑定和视觉返工。系统检查几何并渲染，两个专业审核环节可以退回候选稿。创作者看到通过内部审核的版本后，可以继续说“椅背降低 5 厘米，坐垫换成暗绿色，其他地方不动”。

验收时还要关闭并重新打开项目，检查已确认的决定、局部修改、版本比较与恢复。交付物包括可编辑项目、资产程序、USD 和实际渲染。椅子通过验收后再展开演员能力，长期用 [The Study](ROADMAP.md) 验证完整镜头。

## 当前进度

| 工作线 | 已有证据和缺口 |
|---|---|
| 产品主线 | M0、M1 均为 NOT_RUN。本文描述目标，当前没有可启动的 Hitchcock Studio |
| 原 Phase 00 | PARTIAL。[OpenUSD 构建和 Storm 校准](reports/phase00/bootstrap.md)通过。[书桌基线](reports/phase00/t01/README.md)已采样 3/3，用户盲评 NOT_RUN |
| NVIDIA 工作流 | [局部提示模块](reports/phase00/prompts/README.md)离线验证通过，完整集成 NOT_RUN |
| RTX、R-CYC、R-EXEC | RTX 成图、Cycles Hydra 独立渲染、OpenExec 独立计算均为 NOT_RUN |

## 文档导航

| 审核问题 | 入口 |
|---|---|
| 这次方向变化如何影响研发规则？ | [AGENTS.md](AGENTS.md) |
| 先交付什么，如何验收？ | [产品路线图](ROADMAP.md) · [资产制作标准](ASSET_AUTHORING.md) |
| Qt、Agent 与 OpenUSD 如何协作？ | [总体架构](ARCHITECTURE.md) · [Harness 与审核流程](HARNESS.md) |
| 用户如何离线保存、搜索、恢复和协作？ | [数据与版本管理](DATA_AND_VERSIONING.md) |
| 如何复用上游源码、核对环境？ | [第三方登记](THIRD_PARTY.md) · [版本台账](VERSIONS.md) |
| 如何评估新功能、复现实验？ | [产品实验与基准](EXPERIMENTS.md) · [领域编程对照](CODING_LAB.md) · [学习与研究专题](CURRICULUM.md) |

## 迁移说明

本稿将 v0.2 的实验室范围扩展到正式产品。保留[单项目评审](docs/decisions/single-project-review.md)中共享实现、独立评测的原则。[早期 Agent 提案](docs/decisions/phase00-agent-options.md)提出的单一控制权由 Hitchcock 统一管理，OpenHands 可以在委派范围内运行编码循环。历史报告描述当时环境和限制，原实验结果、冻结输入及旧编号保持不变。评审稿不代表已批准依赖安装、外部调用、发布或部署。
