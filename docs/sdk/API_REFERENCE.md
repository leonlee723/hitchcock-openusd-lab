# CLI 与应用接口

从仓库根运行。每条请求包含 request_id、version、workspace、capability_id 和 parameters。写入另需 expected_revision。客户端调用 gateway.dispatch，子进程内部使用 JSON-RPC 2.0。结果含 request_id、version、workspace、capability_id、ok、status、diagnostics、error、metrics、artifacts 和成功时的 output。completed 即同步终态。成功退出 0，业务错误 1。

```bash
call_dcc() {
  printf '{"request_id":"%s","workspace":"demo","version":"1","capability_id":"%s","parameters":%s%s}\n' "$1" "$2" "$3" "${4:-}" | ./hitchcock dcc
}
call_dcc q1 capability.list '{"domain":"Geometry","backend":"portable","verification":"tested","readiness":"closed"}'
call_dcc q2 capability.describe '{"id":"geo.contour.round"}'
call_dcc q3 runtime.check '{"runtime":"dcc-worker"}'
call_dcc q4 scene.create_fixture '{}' ',"expected_revision":"new"'
rev=$(call_dcc q5 scene.inspect '{}' | .venv/bin/python -c 'import json,sys; print(json.load(sys.stdin)["output"]["revision"])')
call_dcc q6 scene.apply_operations '{"prim":"/World/Props/Tile","translation":[0.55,0,0]}' ",\"expected_revision\":\"$rev\""
call_dcc q7 scene.inspect '{}'
```

list 的四项条件可选，按原 domain 全名、原 backend、原 verification 和本地 readiness 精确匹配。describe 返回原契约及迁移字段。runtime.check 为只读 ping。inspect 每次重开并校验组合结果。apply 仅设绝对平移，revision 为 work.usda 的 SHA-256。demo 已存在则拒绝初始化，换新任务名复验。详见 [实际报文](../../reports/opendcc-phase0/replay.log)。

## Phase 0.1 双对象用例

在新任务的 scene.create_fixture 中使用 `{"profile":"unified"}` 创建只读基线和可写工作层。仍要求 expected_revision 为 new。scene.inspect 额外返回 marker 和 build_id。scene.apply_operations 可指定 /World/Props/Marker 并传入 translation 及最新工作层哈希。单物体任务仍只允许 Tile。脚本见 [slice.sh](../../scripts/unified/slice.sh)。
