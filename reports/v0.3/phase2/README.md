# Phase 2 · 进程隔离与调用验收

2026-12-20 · 主线 **PASS**。Linux x86_64，受管 CPython 3.12.12，基线 42acb2b 加工作区 Phase 1、2 变更。[版本指纹与回归](regression.log)记录实际配置、环境锁和源码哈希。未增加第三方依赖。旧 Phase 00 为 PARTIAL，Cycles 和 OpenExec 本轮 NOT_RUN。

## 验收矩阵

以下 PID 对应[本次运行](probes.log)，复跑时会变化。仓库与临时测试根路径分别替换为 `<repo>` 和 `<pytest>`。测试使用临时任务目录和指向受管环境的符号链接。

| ID | 状态 | 实测 |
|---|---|---|
| P2-01 | PASS | 注册时不启动进程，首次调用后核对版本、能力、PID 和解释器。禁用项与无效配置被拒绝。 |
| P2-02 | PASS | wire 用例记录 initialize、invoke、两条 event 和唯一 result。带换行的中文内容正确往返，普通日志只出现在 stderr。 |
| P2-03 | PASS | 主动结束 PID 1210492，调用返回 WORKER_EXIT 和退出码 -9。下一次请求改用 PID 1210495。独立异常退出用例保留退出码 23。 |
| P2-04 | PASS | 80 ms 预算中断 3 秒任务，收到取消确认。显式取消同样成功。迟到响应丢弃，拒绝响应的进程最终退出码 -9。 |
| P2-05 | PASS | 同任务 PID 1210491 经超时、取消后仍可复用。切换任务重启。测试将空闲时间缩短至 50 ms，进程正常退出。另验关闭复用及退出上下文。 |
| P2-06 | PASS | probe.local、probe.core、probe.openhands 同用 invoke 和 v1 Schema。三份相同输入的产物 SHA-256 一致。另验错误映射、伪造产物及非法帧。 |
| P2-07 | PASS | 进程内 PID 1210479。Core PID 1210487 使用 watchdog 7.1.1 检测新文件，OpenHands PID 1210489 使用 binaryornot 0.6.0 识别文本。两端均验证另一专属依赖不可见，另有并行调用测试。 |

## 复现

在已经准备好旧研发环境和 Phase 1 依赖的仓库根目录运行。

```bash
./hitchcock runtime doctor
./hitchcock service list
./hitchcock service invoke probe.openhands --task desk-test --text '镜头一'
bash environments/core.sh python -B -m pytest -q -s tests/test_invocation.py -p no:cacheprovider
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
bash experiments/runtime/check.sh
sha256sum --quiet -c benchmarks/domain_coding/T01/freeze/{manifest,runtime}.sha256
```

本次 Phase 2 测试 30 项通过，耗时 4.03 秒。全量 79 项通过，耗时 5.83 秒，未跳过。Phase 1 三个离线探针及 T01 冻结校验通过。若缺少受管环境，使用它们的集成测试将跳过，须先 bootstrap 再验收。

## 限制与后续

- [接入示例](../../../INTEGRATION_GUIDE.md)展示同一应用内复用。通道一次处理一个请求，繁忙返回 BUSY。单次 CLI 退出时停止进程。超时后清理进程可能额外占用取消和停止宽限期。
- 调用只执行可信探针。进程隔离不提供安全沙箱。产物限单层文本文件，失败时不提交产物，不能自动撤回已有磁盘副作用。详见[学习笔记](../../../docs/learning_notes/v03-phase2.md)。
- 传输为 stdio JSON-RPC。没有运行真实 Agent、模型推理、gRPC、端到端书桌或渲染。Phase 3 仍为 PARTIAL，待复核源码构建与更新流程。
