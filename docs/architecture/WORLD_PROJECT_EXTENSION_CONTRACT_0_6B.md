# 普通项目描述

[fixtures.py](../../experiments/world06b/fixtures.py) 创建 project-ID.json。general@1 采用 flat-local@1、synthetic-only@1，最多八个无祖先关系的登记路径，允许 targets 之外有只读内容。不依赖 Film、物理求解器或默认 Prim。通过 [WorldProject](../../src/hitchcock/dcc/world_store.py) 绑定目标集合与描述文件，当前修订由 current.json 唯一选定。

受识别的描述为 `{"id":"lab","version":1,"provides":["lab.describe"],"requires":["world.inspect"],"permissions":["read"]}`。它声明依赖，不注册可执行代码。检查重名、命名空间和字段，未知且结构合法的扩展原样保留并限制项目只读。不得以扩展声明提高写权限。新类型需要独立的 resolver、依赖闭包和权限负测，接入同一版本化审查链。0.9a 再定义完整 standalone 和 managed 项目。
