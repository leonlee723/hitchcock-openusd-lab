# Phase 0.6B Closeout · 合并树复验

BC01–04 已通过。测试对象为双亲合并 6fe5c21095173b40ca4733307bff8dbe5732fa0b，第一父 3ce67d89f779451f36b98fc31f176fe3b46c4ddb，第二父 696f0f24bc94a748cec0269dd4f0310b70ddc518，结果树与审核候选相同。未改业务代码、上游或依赖。仅附加本报告与同名阶段目录。[身份](phase-0-6b-closeout/git-and-identity.json) · [保护](phase-0-6b-closeout/protection.json)

原 44 个文件、697 个本机条目、42 个验收记录摘要与退出回执一致。旧六阶段清单、0.6R.1 收尾及 0.6B 共八阶段复核。保留原工作区四个现场文件。审核前对照原库存核验内容，落地前复核元数据及交付文件。

[五套测试](phase-0-6b-closeout/test-results.json) 的最终项次分别为 236、31、29、22、15，合计 333，无失败或跳过。[重放](phase-0-6b-closeout/cases-and-evidence.json) 按 1 和 0.85 各执行 Rack 与 Container 的初版、改宽和回退。12 个真实 OpenDCC/Storm 进程，4 对回退图摘要相同。独立 USD 重读与既有物理来源、未知质量、时间样本和解析尺寸一致。合并位置的身份由实际执行文件与 Git 计算。

主线使用 ordinary.cpu。隔离 OpenExec 比较 18 份输出。Cycles 只重放既有 CPU/CUDA/OptiX 与 Genesis 快照 CPU 四个任务，不发布。sidecar 启动脚本仅重新定位合并源码和本轮专用输出，沿用原 smoke.render 和 oracle。[限制](phase-0-6b-closeout/known-limitations.md) · [复验指南](../docs/sdk/WORLD_SDK_TESTING_GUIDE_0_6B.md)

本机证据根为 `.lab/phase06b-closeout.y77yvJag`。以 suite 脚本和 test-results 的命令、cwd、JUnit 为准，重放必须分配新路径。[文件索引](phase-0-6b-closeout/local-artifacts-manifest.json) 不含缓存与运行环境。[关卡](phase-0-6b-closeout/gates.json) 冻结后 BC05 在正式根复测五套和一轮双场景，BC06 以 git-exit/remote-receipt.json 中实际远端对象为准，本报告不预判结果。
