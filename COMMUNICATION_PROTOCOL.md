# 调用与通信协议 · v0.3 设计

应用服务和 Agent Adapter 面向 Invocation 接口。进程内由 Python 调用，跨进程验证采用 stdio + JSON-RPC 2.0。正式跨进程目标为 gRPC + Protocol Buffers。只有 Transport 负责封包、读取、分帧和协议映射。

## Phase 2 已验证范围

见[协议代码](src/hitchcock/protocol.py)和[实际帧记录](reports/v0.3/phase2/probes.log)。采用 JSON-RPC 2.0 的单请求子集，UTF-8 单行带 LF，总长最多 65536 字节。请求 ID 使用字符串，不接受批量帧。initialize 协商 protocol_version 1 和 service_id，握手成功后发送 invoke。业务 request_id 映射到外层 id。event 和 cancel 为通知，取消确认通过原请求的 CANCELLED 错误返回。只有确认取消的 Worker 可以继续复用。Worker stdout 专供协议，普通输出与日志经 stderr 传递。

测试方法 run 的 probe.input.v1 接收 text（最多 4096 字符）和可选的 delay_ms、fail。probe.output.v1 返回进程身份、文本及环境检查结果，附带同一任务目录内的文本文件引用。当前限制单层文件名，拒绝路径穿越和符号链接。调用方核验任务、文件大小和哈希。失败时通过 Failure 获取 request_id、code、details 和消息。超时、取消或退出在错误中标记 candidate 为 incomplete，未提供磁盘事务或自动回滚。后续真实服务仍需定义各自的消息结构。

## 统一消息

| 对象 | 最小内容 | 行为 |
|---|---|---|
| Request | protocol_version、request_id、service_id、method、input_schema、input、timeout_ms、task_id | 调用前校验契约、可用能力与剩余预算 |
| Response | request_id、output_schema、output、artifacts | 每个请求至多一个终态，拒绝错配或迟到结果 |
| Event | request_id、sequence、type、payload | 表示启动、进度、工具活动和产物就绪。按请求排序，可检测缺失或重复 |
| Error | request_id、code、message、retryable、details | 分开标注无效输入、版本不兼容、服务不可用、超时、取消、进程退出和执行失败。诊断脱敏 |
| ArtifactRef | task_id、artifact_id、相对路径、媒体类型、大小、SHA-256 | 接收方检查任务归属、路径和内容哈希。大型代码包、USD 和渲染图不内联 |

## 实验约定

- 建议以 UTF-8 单行 JSON 加 LF 分帧，字符串中的换行转义。stdout 只传协议，子命令输出由 Worker 捕获，普通日志转 stderr。限制单帧大小，检测无效 UTF-8、坏帧、截断与 EOF。
- JSON-RPC 的 id 对应 request_id。调用方法可统一映射为 invoke，params 承载业务请求。成功写 result，失败写 error，领域错误放在 error.data。事件与取消使用带目标 request_id 的通知。协议解析错误可没有关联 ID。
- 调用方持有截止时间。超时或取消后停止接收新产物，回收失联进程，已写候选标记为未完成。任务终态只提交一次。记录是否真正停止和哪些副作用已发生。
- 测试进程内与跨进程的相同输入、错误和产物。覆盖日志与协议并行、多个事件、非法帧、错误 ID、迟到响应、Worker 崩溃和取消后复用。

## 迁移验证

先固定业务 Schema 和契约样例，再为请求、终态、事件和错误分配 Protobuf 字段。普通查询映射为单次调用，长任务可使用服务端事件流，关联 deadline 与 cancellation。保留领域错误和产物引用。Phase 6 用替代 Transport 跑同一组样例，核对业务代码无需更改。真实 gRPC 部署与兼容性测试另行验收。

## Phase 4 编码服务

coding.openhands 的 run 使用 [coding.task.v1](src/hitchcock/coding.py)，输入为 task、model 和 endpoint。Worker 发出 started、action、observation 和成功时的 artifacts。终端事件含命令、退出码和测试判断。coding.result.v1 返回摘要、tests_passed、test_runs、edits、pid 及两个 text/x-python 引用。调用方核验任务、路径、大小、SHA-256 和预期文件集合。FORBIDDEN、TEST_FAILED 和 TASK_EXISTS 均不发布成功产物。示例见[调用记录](reports/v0.3/phase4/events.log)。

## Phase 5 · 书桌与 USD 服务

director.task.v1 和 prop.task.v1 都接收 task，返回 desk.result.v1。Director 调用 Prop 沿用任务 ID，使用各自的 request_id。编码任务使用新的 code- 前缀 ID 隔离每次尝试，父级 trace.jsonl 的 delegate 和 coding 事件保留映射。重试只在 Prop 层发起。

服务 usd.build 与 usd.validate 使用 usd.case.v1 和 usd.result.v1，case 限 desk、repeat、wide。服务在 Core 进程注册，分别通过独立命令读取已核验的本机文件，返回执行身份、退出码、产物引用。失败不会返回通过状态。参见[实际事件](reports/v0.3/phase5/chat/trace.jsonl)。
