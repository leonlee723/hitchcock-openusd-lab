# World 0.6B.1 受管操作参考

限定 Linux 本机合成会话、ordinary.cpu、Protocol 3。能力解析入口为 [world.effective(True)](../../src/hitchcock/world.py)。[快照](WORLD_CAPABILITY_MIGRATION_0_6B_1.json) 是生成结果。保留旧目录及 v1/v2/v3 旧调用。以下是 world.plan_patch 的单元素 ops 联合类型，均 LIMITED，tool=false。无单独的命令解释器或 Agent 授权。

|kind|除 kind 和 target 外的必填输入|持久结果|
|---|---|---|
|create_box@1|size、center|新 Xform、translate、Visual Mesh 和显示变体|
|translate@1|center|覆盖受管对象的绝对父空间平移|
|visibility@1|value 为 inherited 或 invisible|切换 shown 或 hidden，解析标准 visibility|

target 是登记父 Xform 的直属 Prim 绝对路径，名称以 ASCII 字母或下划线开头，后接至多 39 个字母、数字或下划线。拒绝实例及带变换的父链。size 为局部三轴米数，各分量 0.001–100。center 为父空间米数，绝对值不超过 100。向量为三元素列表，拒绝布尔值、非有限数、额外字段或未声明类型。客户端不交换 Y/Z 分量。服务按 Stage 的 metersPerUnit 换算。visibility 不保证穿透不可见父级。

## 最小调用

按[复验说明](../../experiments/world06b1/README.md)创建新 task。在候选根目录使用 PYTHONPATH=src 和 .venv/bin/python，task 取新登记名称。

```python
from uuid import uuid4
from hitchcock.managed_client import Session
c = Session(task)
r = c.inspect()["revision"]
gesture = uuid4().hex
op = dict(kind="create_box@1", target=c.spec["allowed"] + "/Trial",
          size=[0.8]*3, center=[0,0,0])
proposal = c.review(r, op, gesture)
print(proposal["detail"])
if input("Apply? ") == "yes":
    out = c.confirm(proposal["intent"], gesture)
    print(out["revision"], out["receipt"])
```

review 先 plan_patch 后 review_patch，返回含 scope、changes、review、expected、expires 的 detail。恢复用同一调用传入 dict(restore=0, reason="undo") 之类的历史内容索引，reason 也可为 redo。confirm 重新 inspect、创建一次性批准票据、调用 publish_patch 或 rollback_revision。以 current.json 的历史及 receipt 为准。每个请求 30 秒截止，审核意图 60 秒。BAD_SCOPE、INVALID_INPUT、RESOURCE_LIMIT 需修正输入。STALE_APPROVAL 或 CONFLICT 需重新读回并重新审核。INTEGRITY、IDENTITY_MISMATCH 停止操作。写入结果未知先查历史中的 request，禁止直接重发。单用户测试票据不提供生产认证。
