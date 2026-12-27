# 层归属与切换失败

核对 OpenUSD 26.11.1 sdf/layer.h 与 OpenDCC app/core/session.cpp、undo/stack.cpp、viewport_move_tool_command.cpp、usd_details_view.py。set_current_stage 会插入缓存、更新 watcher 并触发原生通知，close_stage 会移除缓存。set_enabled(False) 清除命令，因此先保留历史游标，切换完成前不释放旧 Stage。撤销重建时抑制递归。

在正式 SDK 的 experiments/render06r/sdk.sh 环境下运行以下探针。最后应恢复原层，仍保留其他来源意见时应进入 dirty。

```python
from pxr import Sdf, Usd
s = Usd.Stage.CreateInMemory()
session = s.GetSessionLayer()
before = session.ExportToString()
p = Sdf.Layer.CreateAnonymous("move")
session.subLayerPaths.insert(0, p.identifier)
s.SetEditTarget(p)
s.OverridePrim("/Part")
s.SetEditTarget(session)
session.subLayerPaths.remove(p.identifier)
assert before == session.ExportToString()
```

E02 / E12 早期测试 hook 与普通 setup 同时加载导致重复安装。驱动改为观察已有实例，并使用独立入口名。E12 增加进程日志时字段与 host pid 重名，改为 worker_pid。E12 测试收集命中同名历史 replay 脚本，移除歧义导入。失败输出继续保存在本次 lab。
E03 厘米场景 0.35 m 经 double 厘米换算读回 0.35000000000000003。按真实 metersPerUnit 做相同单位往返后精确比较，UI 与独立 SDK 的组合值仍严格相等。
