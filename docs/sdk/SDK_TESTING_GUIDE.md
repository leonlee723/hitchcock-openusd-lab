# 离线复验

先核对 [环境](../architecture/RUNTIME_ARCHITECTURE.md)。以下命令在仓库根运行，使用临时目录或新任务。Storm 需要可用图形会话。

```bash
.venv/bin/python scripts/subtrees.py verify
bash scripts/opendcc/probe.sh
.lab/p1/envs/core/bin/python scripts/opendcc/catalog.py ../hitchcock-blender-lab --check
.venv/bin/python -m pytest -q tests/test_dcc.py
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
.venv/bin/python scripts/opendcc/replay.py "$(mktemp -d)/capture"
```

确认 2×1 m 矩形移至 x=0.55，两个 usdchecker 成功，原层哈希不变，重复旧版本返回 REVISION_CONFLICT。手工检查 PNG 边界，勿用进程成功代替看图。并发、越界、符号链接、外来编辑、损坏层、只读检查和超时另见 tests/test_dcc.py。超时测试为注入，包测试只解析 TOML 和 Python AST。通过本套测试不代表上游 Studio、旧接口或模型已实测。

原生验收另运行 `bash scripts/opendcc/gui-test.sh`。本机已完成[双宿主复验](../../PHASE_0_REPORT.md)，详见[环境和命令](../architecture/RUNTIME_ARCHITECTURE.md)。比较同一任务 bridge 目录内的 before-viewport.png、after-viewport.png 和两张 panel 图，核对选中对象、工作层路径、revision 与后台 PID。

Phase 0.1 的双向探针、交互和发行回归另见[构建与发行](../architecture/BUILD_AND_DISTRIBUTION.md)。tests/test_unified_sdk.py 需先安装统一 SDK，跳过不能计作通过。
