# 0.6B 复验

在本机候选 worktree 根执行。需要已锁定的 .venv、.lab/h SDK 与唯一 release 的 Qt6 图形会话、归档工作区、空闲 GPU 和既有分析解释器。不要在用户项目运行。首次布局可审查本机证据目录的 prepare，里面的软链接引用只读 SDK 和 Host。执行前保留 40 GiB 及实验增量。以下每轮生成新目录，首行输出绝对路径。

```bash
set -eo pipefail
repo=$PWD
archive=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
lab=$(mktemp -d "$repo/.lab/phase06b.XXXXXXXX")
mkdir "$lab/home" "$lab/tmp"
export WORLD_ANALYSIS_PYTHON="$archive/.lab/phase06r1.shVCGEgq/envs/SOURCE_PRISTINE/bin/python"
export EVIDENCE_ROOT="$archive" TMPDIR="$lab/tmp" PYTHONDONTWRITEBYTECODE=1
.venv/bin/python -B experiments/world06b/catalog.py | cmp - docs/sdk/WORLD_CAPABILITY_MIGRATION_0_6B.json
.venv/bin/python -B -m pytest -p no:cacheprovider -q experiments/world06b
for scale in 1 .85; do
  bash experiments/world06b/replay.sh "$lab" "$scale" | tee "$lab/$scale.log"
  run=$(head -1 "$lab/$scale.log")
  bash experiments/render06r/sdk.sh "$lab" experiments/world06b/verify.py "$run" "$scale"
done
```

依次查 trace.jsonl 的请求与响应、projects 下的 current.json 及其 history、每个进程的 viewport.json 和 frame.png。检查两目标、米制尺寸、法向、中心、来源、时间、惯量及未知属性。summary.json 的 pixels 是左右两个目标的实测宽度。按 replay.py 的相机投影计算期望值，允许误差小于 5 px。检查回退 hash、PID、层集合。verify.py 可单独重读归档，不写旧目录。失败留存整个 run，检查 DISPLAY、GPU 租约和程序 stderr，禁止切换渲染器或沿用审批票。

可选对照依赖本机已冻结的 0.5、0.6R.1。只在新 lab 各执行一次。

```bash
.venv/bin/python -B experiments/world06b/compare.py "$lab" "$archive"
(cd "$archive" && "$WORLD_ANALYSIS_PYTHON" -B "$repo/experiments/world06b/sidecar.py" "$lab/sidecar")
```

历史回归用 [原样命令及 cwd](../../reports/phase-0-6b/test-results.json) 的 original2、finalContract、finalPrior，重放时更换 JUnit 目标。保留归档 PHASE_JOB，只读取旧证据。完整性检查在候选根执行 sha256sum -c reports/phase-0-6b/tracked-checksums.sha256。
