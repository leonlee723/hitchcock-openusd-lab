# DC-00 T01 · v1 评测侧说明

仅管理环境使用。从仓库根目录核对哈希清单和本机二进制。运行清单禁止发送给生成会话。只有 input.bundle 中三个公开文件是生成输入。

```bash
sha256sum -c benchmarks/domain_coding/T01/freeze/manifest.sha256
sha256sum -c benchmarks/domain_coding/T01/freeze/runtime.sha256
git bundle verify benchmarks/domain_coding/T01/freeze/input.bundle
```

独立输入提交在项目外层 Git 历史之外，三个干净副本位于 .lab/t01-run1 至 .lab/t01-run3。恢复时以 git clone 复制 bundle 到新目录。管理端核实客户端不会注入主仓库内容。任何未隔离上下文均须记录并从严格样本剔除。启动前另存实际模型、推理档位、客户端、不可禁用工具、允许动作、预算与开始时间，缺失项记 null。外层会话设置未确认前不可宣称正式采样已冻结。

每次执行前归档该轮脚本、参数与哈希，使用空输出位置，运行后保存命令、返回值、耗时、原始日志和所有产物。生成器通过 bash /绝对路径/environments/dc00-python.sh 在本轮目录执行。此启动器仅隔离生成进程，无法限制外层编辑工具。禁止在当前管理会话直接作答。三次封存前不进行评测反馈。保留所有失败和超时，按 EXPERIMENTS.md 第 6、8 节补全每次记录。

对已审查的独立本地脚本快照，以下命令在新的输出目录中做离线重建、结构测试和出图，首次与最终分别执行。先核验原始文件与默认重建语义，再按报告人工复核错误分类和非目标变化。不得直接执行未经审查的脚本。

```bash
bash environments/core.sh python -m benchmarks.domain_coding.T01.evaluation.validate SNAPSHOT/generator.py NEW_OUTPUT
```

六种输入见 validate.py。自动检查覆盖轴向桌面、闭合实体、世界尺寸、普通 normals、接触和矩形分离轴。复杂重合面、任意自交、索引化法线、恶意脚本和所有层元数据等价性不在自动证明范围内。存在歧义时保留原结果、同标准复核各组，不针对单次样本改分。控制器预检使用无关立体正反例，未使用书桌解答做端到端测试。最终报告按用户盲评记录人工结论，不把出图当作视觉通过。
