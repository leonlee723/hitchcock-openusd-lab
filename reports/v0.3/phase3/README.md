# Phase 3 · P3-05 构建验收

2026-12-20 · **P3-05 PASS，Phase 3 PASS**。研发基线 42acb2b 加当前工作区，Linux x86_64，受管 CPython 3.12.12，uv 0.13.15。本页保留首次构建记录。后续 [P3-07 迁移和回归](subtrees.md)已通过，未推进 Phase 4。旧 Phase 00 仍为 PARTIAL，Cycles 和 OpenExec 本轮 NOT_RUN。

## 产物

本机输出目录为 `.lab/p3/run.jd15Cg7d/wheels/`。同级 core 和 openhands 是全新非可编辑安装环境。产物与临时源码副本由 .lab 忽略，不进入 Git。详见[本地 wheel 哈希](SHA256SUMS)、[构建与运行摘要](build.log)和[上游对照](comparison.log)。

| 源码 | 后端 | 已编译 Python 文件 | 运行验证 |
|---|---|---:|---|
| strands-agents 1.70.0 | hatchling + hatch-vcs | 399 | 子 Agent 作为工具调用并返回结果 |
| openhands-sdk 1.73.1 | setuptools | 339 | Conversation 进入 finished，检查事件与工具调用 |
| openhands-tools 1.73.1 | setuptools | 113 | 创建、修改脚本，subprocess 运行返回 0 |
| func-timeout 4.3.5 | setuptools | 单独验证 | 源码构建 wheel，正常返回和超时异常均符合预期 |

四个包均生成 py3-none-any wheel。三个本地组件合计 851 个 Python 文件通过 compileall。func-timeout 自带仅 Python 2 使用的 py2_raise.py，未对它做整包 Python 3 字节码编译。原生依赖使用已有锁对应的二进制 wheel。tree-sitter 与 Bash 语法库执行语法解析，lupa 执行 Lua 表达式，pydantic-core 解码 JSON，grpcio 加载 cygrpc 原生扩展。未源码重编这些传递依赖或测试 gRPC 服务。

## 复核

在仓库根目录运行。依赖受管环境、tar、curl、bwrap 和可用的用户命名空间。若首次准备，先执行 `./hitchcock bootstrap`。缓存齐备时可设置 UV_OFFLINE=1，本次成功构建即采用此方式。

```bash
bash experiments/build/wheels.sh
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
bash experiments/runtime/check.sh
sha256sum --quiet -c benchmarks/domain_coding/T01/freeze/{manifest,runtime}.sha256
```

- [构建脚本](../../../experiments/build/wheels.sh)在新的 run.* 目录中按[构建版本约束](../phase0/build.txt)准备 wheel。只向 Strands 传递确定的版本。固定时间戳后两次独立构建的四个 SHA-256 逐项相同。完整本机日志为 .lab/p3/final.log。
- [验收探针](../../../experiments/build/check.py)在断网并遮蔽 third_party 后，用隔离解释器核对 METADATA、许可、包内资源、逐文件内容及 site-packages 导入来源。Core 48 包，OpenHands 178 包，uv pip check 均通过。模型回复为固定测试数据，无真实推理。原可编辑环境复测、79 项 pytest、T01 两份清单均通过。
- 按 [Phase 0 的 SHA-256](../phase0/packages.json) 校验缓存的三个上游发布 wheel。排除 dist-info 后，403、346、124 个运行文件逐字节一致。名称、版本、Python 范围、直接依赖一致。两个 OpenHands wheel 多了上游 MIT LICENSE，METADATA 和 RECORD 相应变化。未要求本地归档与 PyPI 归档整包同哈希。
- [早期故障记录](diagnostics.log)和[学习笔记](../../../docs/learning_notes/v03-phase3-build.md)保留恢复方法。func-timeout 的许可标注存在冲突，分发审查仍待处理。
