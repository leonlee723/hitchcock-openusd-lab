# 主仓库基线核验 · 2026-12-20

原 master 没有提交。改动文档前检查未跟踪清单、大小、忽略规则和常见密钥模式，将原有 356 个文件保存为本地首提交，含源码、环境脚本、测试、依赖锁、实验输入和报告。未纳入 .lab、.venv、缓存及构建目录。未向远端发布。常见模式检查不能代替公开发布前的日志与隐私审查。

| 对象 | 核验结果 |
|---|---|
| 主仓库 | 本地注释标签 `baseline/pre-v0.3`，提交 `72676c620c98741d5a789c64ace4a1b4a36b22d6` |
| T01 独立输入 | bundle 验证通过，保留独立提交 `a6dd6c0666be8d275a9c4e73e81841c2a6722bcb` |
| 版本化输入 | 从标签归档读取全部 356 个文件并逐项计算 SHA-256，原清单 21/21 一致，含 pyproject.toml、uv.lock |
| 本机运行时 | runtime.sha256 记录的 12/12 项一致。依赖本机 .lab 等目录，不随 Git 标签分发 |
| 既有回归 | 本机旧环境 pytest 30/30 通过。未重跑渲染或演练全新机器安装 |
| 仓库检查 | git fsck --full 成功，提示 8 个悬空 tree，未清理或重写这些对象 |

## 复核方式

在本机主仓库根目录执行。元数据与二进制校验分别运行。未来主线升级依赖后，第一份清单应在独立基线工作树中检查，避免更改新工作树或重算历史哈希。

```bash
git rev-parse 'baseline/pre-v0.3^{commit}'
git bundle verify benchmarks/domain_coding/T01/freeze/input.bundle
sha256sum -c benchmarks/domain_coding/T01/freeze/manifest.sha256
sha256sum -c benchmarks/domain_coding/T01/freeze/runtime.sha256
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
```

需要独立查看旧文件时，选择未占用目录执行以下命令。新工作树只恢复 Git 内容。重跑本机探针需按[历史构建说明](../phase00/bootstrap.md)单独准备对应环境。

```bash
git worktree add --detach ../hitchcock-pre-v0.3 baseline/pre-v0.3
(cd ../hitchcock-pre-v0.3 && sha256sum -c benchmarks/domain_coding/T01/freeze/manifest.sha256)
```

v0.3 主线处于前置调查 PARTIAL，六个实施阶段均为 NOT_RUN。历史 OpenUSD Phase 00 为 PARTIAL，Cycles 与 OpenExec 为 NOT_RUN。详见[验收清单](../../ROADMAP.md)。
