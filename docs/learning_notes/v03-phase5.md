# Phase 5 · 分开验证生成程序和最终资产

Strands Agent 的工具回调可在 Core 进程直接执行内部 Agent。使用 PID、sys.executable 和 sys.prefix 区分共享解释器、共享环境和同进程。OpenHands 在独立环境先测布局算法，USD 服务以新进程运行 build 和重新打开场景。两次进程启动消除了复用生成时 Stage 的可能。

在本机 .lab/src/usd 中核对 usdGeom/bboxCache.h、usdShade/materialBindingAPI.h 和 usdShade/material.h。以 `bash environments/core.sh python -B` 启动后可复核下例。

```python
from pxr import Usd, UsdGeom, UsdShade
s = Usd.Stage.Open("reports/v0.3/phase5/chat/desk.usda")
p = s.GetPrimAtPath("/Desk/Top")
cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default"])
print(cache.ComputeWorldBound(p).ComputeAlignedRange())
material, _ = UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial()
print(material.GetPath(), material.ComputeSurfaceSource()[0].GetIdAttr().Get())
```

桌面应覆盖 X ±0.70、Y 0.72 至 0.76、Z ±0.35 m。预期 Wood 与 UsdPreviewSurface。BBoxCache 在一次校验中复用，每个新场景独立构造。每件还核对世界变换，避免仅看包围盒放过错误旋转和反向缩放。

- E01，绑定关系存在时 ComputeBoundMaterial 仍可能找到材质，但 usdchecker 要求显式应用 MaterialBindingAPI。检查 HasAPI、实际生效材质和输出连接三项。
- E12，校验器将抽屉背板上界误写成低于下界。按中心 -d/2+0.152 和厚度 0.014 推导 Z 范围 [-d/2+0.145, -d/2+0.159]。失败候选另有材质错误，没有改写原产物。
- E01，省略单位和 Cube.size 导致回退到 0.01 和 2。程序自己的布局测试无法覆盖 USD 默认值。Prop 用独立报告打回后重新生成，详见[拒绝记录](../../reports/v0.3/phase5/prop/rejected.json)。
- E12，Storm 预览初次关闭相机灯后几乎全黑。检查 usdAppUtils/frameRecorder.cpp 后保留默认相机灯，重新调整镜头覆盖四脚，移除未生效的灯。最终两张预览在[报告](../../reports/v0.3/phase5/README.md)中，仅用于静态结构复核。

完整离线命令为 `./hitchcock runtime run core experiments/desk/recheck.py`。检查部署边界和每个阶段的失败，不把测试脚本或 API 返回的文字当作几何验收。

## Strands 工具循环

[Agent.invoke_async](../../third_party/strands-agents/src/strands/agent/agent.py) 使用 [Limits](../../third_party/strands-agents/src/strands/types/agent.py) 限制模型回合。自定义工具中启动的新 Agent 有自己的限额。SequentialToolExecutor 串行执行同一模型回合中的多个工具，顺序由模型给出。传输和 USD 验收仍由宿主负责。脚本化重放故意先生成宽版，确认没有固定 Python 调度顺序。见[复核报告](../../reports/v0.3/phase5/loop/README.md)。
