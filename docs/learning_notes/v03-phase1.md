# Phase 1 · 解释器、依赖环境与 SDK 验证

同一份 CPython 可供多个 venv 使用。用 `sys.base_prefix` 确认解释器来源，用 `sys.prefix` 确认依赖写到哪个环境。只看 Python 版本会漏掉串用全局环境的问题。比较时应解析目录符号链接，同时保留 venv 的 bin/python 入口。

```bash
./hitchcock bootstrap
for id in py312 py313 core openhands; do
    ./hitchcock runtime run "$id" -c 'import sys; print(sys.executable, sys.prefix, sys.base_prefix)'
done
bash experiments/runtime/check.sh
```

## 构建和检查

- [uv 受管 Python](https://docs.astral.sh/uv/concepts/python-versions/) 存放在项目内的专用目录。启动器用固定版本引导，后续版本和项目由 TOML 指定。两个项目共享缓存，各自执行锁定同步。使用 `--no-bin` 避免给用户添加全局入口。
- [uv 构建配置](https://docs.astral.sh/uv/concepts/projects/config/#build-isolation)允许为单个包传入构建变量。Strands 用 hatch-vcs 推断版本，筛选后的源码没有上游 Git 标签。只给它传 SETUPTOOLS_SCM_PRETEND_VERSION，再用 importlib.metadata.version 核对运行版本。动态版本可不出现在 editable 锁项中，测试同时检查构建变量、声明版本和实际版本。
- doctor 先看解释器，再检查 uv sync --locked --check --offline 和 uv pip check。隐藏 watchdog 的 METADATA 时前者仍返回无需修改，后者才发现损坏。测试只在临时挂载命名空间中遮蔽目录，退出后立即重查。
- [Strands 的 Agent.as_tool](../../third_party/strands-agents/src/strands/agent/agent.py) 把子 Agent 暴露成工具。测试依次提供工具请求、子回复、父回复，检查子入参、toolResult 和结束原因。返回文本可带尾部换行。
- [OpenHands 的 Conversation](../../third_party/openhands-sdk/openhands/sdk/conversation/conversation.py) 使用临时工作区和内存事件。在 LLM.generate 边界依次返回固定的创建、编辑、执行请求和最终消息。使用 FileEditorTool 新建脚本并替换文本，经 TerminalTool 的 subprocess 后端运行脚本。检查三次工具观测、文件内容、终端输出、退出码和 finished 状态，最后关闭会话。会话关闭后不要求持久化。

## 失败与恢复

E02 涉及动态版本与锁项假设，E12 涉及符号链接路径及探针文本比较。网络下载和缓存锁超时单独记录为环境故障。两次同步同一个大型 wheel 时，后启动的进程在等待 300 秒后退出。停止并发下载后，从清华 PyPI 镜像获取与锁文件 SHA-256 一致的 Linux wheel，使用本地 uv 预装。离线重建时单独的 wheel 文件不会自动命中 PyPI 缓存。以下命令适用于本机已下载并核对过的文件及已创建的空 OpenHands 环境。

```bash
base="$PWD/.lab/p1"
echo "4ac55c4a80be5b131659b1f42487de96fed69c6717745953c74fede1d6a5113c  $base/wheels/litellm-1.108.3-cp310-abi3-manylinux_2_28_x86_64.whl" | sha256sum -c - &&
UV_CACHE_DIR="$base/cache" "$base/uv" --no-config pip install --offline --no-index \
    --find-links "$base/wheels" --no-deps --python "$base/envs/openhands/bin/python" 'litellm==1.108.3' &&
./hitchcock bootstrap
```

没有改动默认索引或依赖锁。完整命令和输出见[阶段报告](../../reports/v0.3/phase1/README.md)。
