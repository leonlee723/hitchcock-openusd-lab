# 本机复验

仅在已准备好的独立 phase06b1.* / worktree 根目录执行。需要已验证的本机 .venv、.lab/h、唯一 release.T2sEL9k6、可用 NVIDIA X11 显示器。用新目录名，勿复用旧项目或提交 .lab。此处 metrics 使用同一主机已锁定的 numpy/Pillow 环境。

```bash
set -euo pipefail
B=$(dirname "$PWD")
E=$PWD/experiments/world06b1
export TMPDIR="$B/tmp" PYTHONDONTWRITEBYTECODE=1
py="$B/../phase06r1.shVCGEgq/envs/SOURCE_PRISTINE/bin/python"
id=replay$(date +%s)
.venv/bin/python -B -m pytest -q -p no:cacheprovider "$E" --junitxml="$B/$id.xml"
task=$(bash experiments/render06r/sdk.sh "$B" "$E/provision.py" Y)
.venv/bin/python -B "$E/client_cli.py" "$task" trial
for spec in "a Y .8" "b Z .72" "c Y .64" "d Z .88"; do
  read -r suffix axis width <<< "$spec"
  group="$id$suffix"
  bash "$E/matrix.sh" "$group" "$axis" "$width"
  "$py" "$E/metrics.py" "$B/$group"
done
bash "$E/session.sh" "$id-denied" Y .8 denials
.venv/bin/python "$E/catalog.py" "$B/${id}a/events.jsonl" > "$B/$id.json" 2> "$B/$id-native.json"
cmp "$B/$id.json" docs/sdk/WORLD_CAPABILITY_MIGRATION_0_6B_1.json
.venv/bin/python "$E/migration.py" "$B/$id-native.json"
git diff -- docs/sdk/OPENDCC_COMMAND_MIGRATION_MATRIX_0_6B_1.json
```

最后一步按实测动作顺序重新生成盘点，请审阅差异。trial 仅在专用测试中自动确认，预期输出 r1–4。matrix 预期每组主窗口 r0–13、独立重开 r13、独立 SDK 镜像 r0–3。记录在 B/logs、B/组名、候选树 .lab/world-lab 下。手动观察可用 WINDOW_TIMEOUT=600 bash experiments/world06b1/session.sh 新名称 Y .8 manual。进程为限时实验，不要导入其他文件。自动化故障注入仅限新建的测试对象。
