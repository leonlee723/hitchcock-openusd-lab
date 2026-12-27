# World API v3 · 0.6B

入口为 [world.invoke](../../src/hitchcock/world.py) 或现有 gateway.dispatch(bytes, root)。Protocol 3 是请求中的字符串，内部仍由 JSON-RPC 2.0 承载，单个消息上限 65,536 字节。SDK 实现版本 0.6.0。request_id、workspace 为有界 ID。context 携带 project、actor、expected、绝对秒 deadline、cancel 和 identity。客户端负责生成身份，Gateway 和 Host 独立重算。响应有 ok、status、request_id、capability_id、workspace、version、artifacts、diagnostics、error、metrics。成功另有 output，客户端只返回此字段，失败抛 Failure，调用方读取 code。

| 能力 | parameters | 返回与权限 |
|---|---|---|
| world.inspect | 空对象 | stage、revision、record、actual、identity、writable，只读 |
| world.plan_patch | ops 长度 1–4 | 写 staging，返回 manifest SHA、patch 文件、review、evidence、validation，未切换 |
| world.review_patch | manifest SHA | 重组再验证，返回 changes、scope、review、checks、V0–V3、risk |
| world.publish_patch | manifest、approval 两个 SHA | 经票据和 CAS 成功返回 revision、stage、receipt |
| world.rollback_revision | restore 非负旧编号、reason ID、approval SHA | 新编号指回旧内容，不删除 |

每个 op 仅允许 target、size、center、physics。target 必须是项目登记的独立 Xform。size 为局部米制三元组，每边 0.001–100，center 为父空间米制三元组，绝对值不超过 100。physics 可为 null，或对象 `{"assumption":"solid-uniform-local","label":"box","kg":null,"source":"authored"}`。后者要求源质量已存在。未知体必须另给 synthetic-test 和正数 kg，不能覆盖已有质量。Visual 子 Mesh 由服务生成，六个四边形，八点，右手坐标。单层最多 256 KiB，最多 40 个本地文本层，目录中只允许平级依赖。数值非有限、重复字段、越界和额外参数拒绝。工件以路径、长度和摘要返回，不能传入任意点云。

失败例为 `{"ok":false,"status":"failed","error":"CONFLICT","diagnostics":["CONFLICT"],"artifacts":[],"version":"3","workspace":"rack","request_id":"stale","capability_id":"world.publish_patch","metrics":{"elapsed_ms":0}}`，耗时为示意。CONFLICT 或 STALE_APPROVAL 需重读、重算并重新审查。INTEGRITY、BAD_PATH、MASS_OVERRIDE、IDENTITY_MISMATCH 和 UNSUPPORTED_BACKEND 先停。REVIEW_REQUIRED 保留未知，RESOURCE_LIMIT 拆小输入。取消和超时后先查 current 及 request 再决定是否重试，不自动重复发布。其他协议版本遵循原 v1/v2 路由，未知工具不会执行。

## 登记

运行 `.venv/bin/python -B experiments/world06b/catalog.py`。唯一有效视图由 effective() 从冻结 registry 加 SPECS 求出。[迁移快照](WORLD_CAPABILITY_MIGRATION_0_6B.json)仅是输出。97 个历史 ID 与 61 个 Gap 是多对多映射，没有验证过的等价别名。v1 capability.describe/list 仍可按原 ID 查询。新增项先定义受限参数、运行权限、版本、错误与真实 Host 消费者，再注册 SPECS 并更新输出与正反例。READY 需在指定 backend、设备、输入规模、数值与失败条件下独立验收。当前五项均 LIMITED、tool=false。没有动态加载和模型调用。
