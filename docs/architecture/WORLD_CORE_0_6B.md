# World Core · 0.6B

```text
typed client → Gateway.dispatch → worker.sh / boot.py → authoring.execute
                       ↓                         ↓
             World SPECS + legacy           WorldProject(Project)
                                                 ↓
                   ordinary box ← inspect → derived layers + review
                                                 ↓
                         CAS → current.json → read-only OpenDCC / Storm
                                                 ↓
                                 immutable snapshot → evidence consumers
```

原 gateway 和 dcc/authoring 各增加版本分派，v1 和 v2 不扩权。boot、RuntimeManager、协议帧、Project.put/commit、guard、protected、sdk_identity 和协议 artifact 继续共用。0.3 及 0.5 对这些文件的历史输入摘要按其历史提交验证，禁止改写旧清单。没有第二个发布服务。运行时要求 Git 工作树，身份包括最后更改执行源码的提交和文件摘要，另验 launcher、实际解释器、SDK manifest、ABI、注册表与 schema。boot 先验证加载路径、插件、TBB 和构建来源。正式 Host 探测 Exec、ExecUsd、UsdMtlx 均不可加载，开关关闭。源码身份沿用 [统一索引](../../third_party/SOURCE_REGISTRY.json)。

[修订](WORLD_AUTHORING_REVISION_CONTRACT_0_6B.md) · [物理](WORLD_PHYSICAL_EVIDENCE_CONTRACT_0_6B.md) · [运行时](WORLD_RUNTIME_CONTRACT_0_6B.md) · [扩展](WORLD_PROJECT_EXTENSION_CONTRACT_0_6B.md)
