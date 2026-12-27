# World SDK 0.6B · 开发者入口

[实际 API](WORLD_SDK_API_REFERENCE_0_6B.md) · [重放](WORLD_SDK_TESTING_GUIDE_0_6B.md) · [数据流](../architecture/WORLD_CORE_0_6B.md)

在候选树运行。SDK 只接收本地已登记工作区，不接收任意源文件或脚本。执行项目的普通 Python 函数只需要数值和单位。调用 Gateway 后才在独立的 dcc-worker 内加载正式 USD。下面的最小示例创建测试夹具并写入合成审查票。它不授权真实用户项目。

```bash
repo=$PWD
lab=$(mktemp -d "$repo/.lab/phase06b.XXXXXXXX")
mkdir "$lab/home" "$lab/tmp"
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$lab/tmp"
bash experiments/render06r/sdk.sh "$lab" experiments/world06b/fixtures.py "$lab/projects"
PYTHONPATH=experiments/world06b .venv/bin/python -B - "$lab/projects" <<'PY'
from pathlib import Path
import sys
from client import invoke, plan, rollback
root = Path(sys.argv[1])
view = invoke(root, "rack", "world.inspect")
op = dict(target="/Assembly/Rack/Beam", size=[1.25, .9, .6],
          center=[-.95, 0, 0], physics=None)
approval = plan(root, "rack", view, [op])
result = invoke(root, "rack", "world.publish_patch", 0, **approval)
reopened = invoke(root, "rack", "world.inspect")
assert reopened["stage"] == result["stage"]
print(reopened["stage"]["items"][op["target"]])
assert rollback(root, "rack", reopened, 0)["revision"] == 2
PY
```

上例调用的 plan 依次运行 plan_patch 和 review_patch，以合成审批器签收审查摘要。发布不会修改 entry.usda。把宽度 1.25 改成 1.5 会使局部 extent 两端从 ±0.625 变为 ±0.75 米。以新的当前修订重新计划，不能重用原票据。完整示例在 [replay.py](../../experiments/world06b/replay.py)，包含第二个无 defaultPrim 的项目。
