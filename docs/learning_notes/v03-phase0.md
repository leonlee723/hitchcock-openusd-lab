# v0.3 Phase 0 · 如何复核版本与依赖

2026-12-20。调查对象为两个上游的三个 Python 包。源码由 Tag 对应的 SHA 定位，PyPI 版本用于独立交叉检查。解析快照不能代替 Phase 3 的本地源码构建和 uv.lock。

## 来源

在主仓库根目录执行。git ls-remote 只查询引用。核对返回的 SHA 与[登记清单](../../reports/v0.3/phase0/packages.json)，若标签发生漂移先报告差异。

```bash
git ls-remote --tags https://github.com/strands-agents/harness-sdk.git 'python/v1.70.0*'
git ls-remote --tags https://github.com/OpenHands/software-agent-sdk.git 'v1.73.1*'
```

读取各自固定提交下 strands-py、openhands-sdk、openhands-tools 的 pyproject.toml，另查 OpenHands 根项目。通过 PyPI 的 /pypi/{package}/{version}/json 获取 requires_dist、requires_python、发布文件和 SHA-256。默认直接依赖用 packaging.requirements.Requirement 规范化后比较，剔除仅在 extra 中启用的要求。核验 wheel 哈希后以 zipfile 读取清单中的 source_sample 与源码比较，不执行包内代码。Strands 的源码根为 strands-py/src，另外两包的源码根为同名包目录。

## 本机解析探针

以下命令仅依赖现有开发工具和网络，在独立临时目录重复解析。使用 2026-12-20 上海零点作为快照时间。Worker 把上游七天等待期转换成绝对时间，并保留三个上游特例。仅两个已选顶层发布包按当日截止时间查找，模拟将其作为固定本地源码输入。独立的 guard.txt 从上游 constraint-dependencies 提取。安装来源和任何新增模型 extra 都需重新验证。

```bash
set -eu
evidence="$PWD/reports/v0.3/phase0"
python_bin="$PWD/.venv/bin/python"
work="$(mktemp -d)"
cd "$work"
printf 'strands-agents==1.70.0\n' > core.in
printf 'openhands-sdk==1.73.1\nopenhands-tools==1.73.1\n' > worker.in
printf 'hatchling\nhatch-vcs\nsetuptools>=84.2.1\nwheel\n' > build.in
resolve_snapshot() {
    uv --no-config --cache-dir "$work/cache" pip compile --no-python-downloads \
        --python "$python_bin" --no-header --no-annotate "$@"
}
cutoff=2026-12-19T16:00:00Z
for target in core build; do
    resolve_snapshot --no-build --exclude-newer "$cutoff" "$target.in" -o "$target.txt"
done
resolve_snapshot --exclude-newer 2026-12-12T16:00:00Z \
    --exclude-newer-package "openhands-sdk=$cutoff" \
    --exclude-newer-package "openhands-tools=$cutoff" \
    --exclude-newer-package lmnr=2026-08-23T00:00:00Z \
    --exclude-newer-package certifi=2026-10-21T00:00:00Z \
    --exclude-newer-package pip=2026-10-21T00:00:00Z \
    -c "$evidence/guard.txt" worker.in -o worker.txt
for target in core worker build; do
    diff -u "$evidence/$target.txt" "$target.txt"
done
```

预期为 48、178、11 个包，diff 无差异。构建工具集合单独解析，实际构建仍取各自隔离环境。若要复现首次失败，在同一临时目录执行下列命令，预期返回非零。公开索引后续变动可能影响复现，需保留新结果与原快照的差异。

```bash
resolve_snapshot --no-build --exclude-newer "$cutoff" worker.in -o wheels-only.txt
```

## 对后续阶段的影响

Core 中使用 Strands 工具适配接口，Worker 内部按本地会话的 send_message 和 run 路径做最小验证。两端只共享 Hitchcock 消息契约。需要在真实安装后核对 SDK 签名、导入路径及实际调用，当前只有静态源码依据。模型服务未选定，涉及费用或数据传输时按研发规则处理。
