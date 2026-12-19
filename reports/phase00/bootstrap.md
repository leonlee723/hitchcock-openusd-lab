# Phase 00 · 本机实施记录

2026-12-17，v0.2，上海时间。**阶段 PARTIAL**。用户确认四项方案并指定项目只用 CUDA 12.8。系统 CUDA 13、驱动、全局 Python 和系统库未更改。未调用外部模型或上传本地文件。外部请求限构建资料与代码依赖。源码包仅作本地构建与官方测试，未选用第三方美术资产。主仓库尚无提交，本次独立快照仅含 DC-00 公开输入。

| 范围 | 状态 | 本机证据 |
|---|---|---|
| 00.1 解释器及工具 | PASS | [uv 安装](uv.log)、[隔离测试](tools.log)，外层故意设置 CUDA 13 时项目仍选中 12.8 |
| CUDA 12.8 设备执行 | PASS | [GPU 核函数](cuda.log) 编译器 12.8.93，头文件与运行时 12080，RTX 3080 Laptop 结果 49 |
| 00.2 源码安装 | PASS | [源码和哈希](sources.log)、[oneTBB](tbb.log)、[OpenSubdiv](osd.log)、[OpenUSD 完整日志 gzip](usd.log.gz)、[缓存](build/usd.txt) |
| 绑定、结构与工具 | PASS | [项目 pytest 26/26](pytest-final.log)、[上游 CTest 选测 5/5](ctest.log)，全量上游套件 NOT_RUN |
| Storm 校准 | PASS | [日志](storm.log)，usdview 启动后退出，usdcat、usdchecker、usdrecord 实测，加载 NVIDIA OpenGL 与 hdStorm。仅验收校准物 |
| 00.3 基线 | PARTIAL | [独立输入提交](input.log)、[验证记录](verify.log)。输入、预算、评分代码、相机、环境已封存。[独立采样 3/3](t01/README.md)，18 次回归通过，用户盲评 NOT_RUN |
| 00.4–00.5 主线 | NOT_RUN | USDCraft、Skills、知识包、types-usd、资产闭环、完整场景、RTX、Warp 和 NIM 调研及调用均未执行 |
| R-CYC | NOT_RUN | 仅前期版本调查。未构建独立 delegate，无 CPU/GPU 成图 |
| R-EXEC | NOT_RUN | 本次 PXR_BUILD_EXEC=OFF。独立前缀和计算对照未运行 |

## 视觉证据

[正面](storm/front.png) · [侧面](storm/side.png) · [透视](storm/perspective.png)。三张均为实际查看过的 640×480 图。原立方体正侧面哈希相同，改用不等比缩放校准体后可区分。正面宽于侧面，透视可见顶面和两侧，均完整入画，无明显缺面。使用默认相机灯，不代表独立材质灯光、人物或用户盲评已通过。

![Storm 透视校准图](storm/perspective.png)

## 复现及限制

见[学习笔记及命令](../../docs/learning_notes/phase00-build.md)。主构建改用 10 个任务后增量安装耗时 38 分 08.59 秒，GNU time 记录最大 RSS 3,160,492 KiB，不能当作全部并发进程的峰值总和。保留[首次中断日志](usd-initial.log)和[相机 E03](storm-e03.log)。usdview 存在可选 NumPy handler 和透明度 UI 警告；未测交互编辑。缺少 idiff，未计上游自动图片比对。CUDA 12.8 探针结论限此次构建，其他后端随包库和兼容性待逐项核对。

[基线操作说明](../../benchmarks/domain_coding/T01/freeze/README.md)。已验证独立 Git bundle、三个干净工作副本、生成进程隔离和无关几何正反例。未用 T01 正确答案预跑。编辑器与模型会话的历史和工具无法由 bwrap 隔离。当前对话读过评测器，不能计作样本。已按用户授权依次完成 3 次空白会话，见[匿名盲评页](t01/review.html)。模型配置不可测，结论限描述性观察。Phase 01 未启动。

2026-12-17 · Phase 00.4 增量见 [提示词离线实验](prompts/README.md)。NVIDIA Content Agents 局部源码已测试，整套工作流仍为 NOT_RUN。
