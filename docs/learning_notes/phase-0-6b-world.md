# 从组合值追到源层

按[复验](../sdk/WORLD_SDK_TESTING_GUIDE_0_6B.md)取得 run。以下以正式 USD 的 stage.h、property.h、massAPI.h 和 labelsAPI.h 为依据，运行 Python 绑定。检查的是组合后的对象，不能只读取最新补丁。

```bash
bash experiments/render06r/sdk.sh "$lab" - "$run/projects/rack" <<'PY'
import json, sys
from pathlib import Path
from pxr import Usd, UsdPhysics, UsdSemantics
d = Path(sys.argv[1])
for r in json.loads((d/'current.json').read_bytes())['history'][1:]:
    s = Usd.Stage.Open(str(d/r['root']), load=Usd.Stage.LoadNone)
    p = s.GetPrimAtPath('/Assembly/Rack/Beam')
    a = UsdPhysics.MassAPI(p).GetMassAttr()
    print(r['revision'], a.Get(), [x.layer.identifier for x in a.GetPropertyStack()],
          UsdSemantics.LabelsAPI(p, 'legacy').GetLabelsAttr().Get(),
          p.GetChild('Visual').GetAttribute('extent').Get())
PY
```

预期质量 2 kg 来自 original.usda，旧标签 keep 保留。观察两次改变的 extent，再按 [SDK 示例](../sdk/WORLD_SDK_0_6B.md)改变 size 并重新审查。另一个对象没有 authored opinion 时保留 unknown。C++ 对应片段仅供阅读，未另编译。

```cpp
auto stage = pxr::UsdStage::Open(path, pxr::UsdStage::LoadNone);
auto prim = stage->GetPrimAtPath(pxr::SdfPath("/Assembly/Rack/Beam"));
auto sources = prim.GetAttribute(pxr::TfToken("physics:mass")).GetPropertyStack();
```

复盘时发现未显式设置层速率会引入 24 的默认值。碰撞代理默认可见也会遮挡美术网格。分别在输入层明确速率和代理可见性，静态检查仍单独计算碰撞覆盖。
