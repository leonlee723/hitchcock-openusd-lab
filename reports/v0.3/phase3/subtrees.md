# P3-07 · Git Subtree 迁移与更新验证

2026-12-20 · **PASS**。主线 Phase 3 完成。旧 Phase 00 维持 PARTIAL，Cycles、OpenExec 本次 NOT_RUN。未执行 Phase 4 或真实模型推理。环境为 Linux x86_64、Git 2.34.1、受管 CPython 3.12.12。

## 导入结果

起始提交 42acb2b。先在独立工作树提交[脚本](../../../scripts/subtrees.py)与[版本锁](../../../third_party/upstreams.json)，再对三个派生提交执行 git subtree add --squash。核验后本地 master 快进至 c6b805f。未向上游推送，也未给主仓库新增远端。

| 目录 | 上游标签 | 文件 | 派生提交 | 主项目合并提交 |
|---|---|---:|---|---|
| third_party/strands-agents | python/v1.70.0 | 408 | 129e3e8 | befea0d |
| third_party/openhands-sdk | v1.73.1 | 348 | 9007c13 | 228c085 |
| third_party/openhands-tools | v1.73.1 | 126 | 655b158 | c6b805f |

三个目录与迁移前 882 个发布源码文件逐字节一致。未导入缓存或 egg-info。迁移前目录备份在本机 .lab/p307/original/。上游原提交、筛选目录、Git tree 和派生提交的完整 ID 见版本锁。三个子树都采用普通跟踪文件，无 gitlink。日常定制在主项目提交。

## 验证

- 在只获取主分支历史的新仓库中，确认没有派生提交引用，禁用外部网络协议后执行 verify 和 sync。能重建基线，重复同步未产生新提交。随后重新从真实 GitHub 标签取回选定内容，重建两组版本锁，git diff 为空。
- [本地 Git 集成测试](../../../tests/test_subtrees.py)使用模拟上游，验证错误 SHA 拒绝、脏工作区保护、两包更新、本地定制保留、冲突中止、人工处理后继续合并、回退及幂等性。未在主仓库升级到其他发布版本。
- [复核摘要](subtrees.log)含标签核验结果、合并提交、构建和回归证据。修复构建副本权限差异后，重建 851 个 Python 文件，四个 wheel 的 SHA-256 与 P3-05 相同。独立安装和可编辑安装的离线测试通过，全部 80 项 pytest、T01 两份冻结清单及 git fsck 通过。
- 操作指南见[更新、冲突与回退](../../../third_party/README.md)，原理与失败原因见[学习笔记](../../../docs/learning_notes/v03-phase3-subtrees.md)。真实版本升级时需复核依赖与 API。每个目录独立提交，OpenHands 两个目录应在更新分支完成同步并测试后一起合入。
