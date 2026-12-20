# Phase 2 · 同一个调用如何跨越 Python 环境

[可运行示例](../../INTEGRATION_GUIDE.md)将服务名、输入和任务名传入 Invocation。业务调用方只处理事件、结果、产物引用和 Failure。进程内调用直接等待 handler，独立服务由 Channel 负责进程和协议。两套环境仍使用相同版本的解释器，依赖由各自的 venv 提供。

## 实验观察

1. [JSON-RPC 2.0](https://www.jsonrpc.org/specification) 的通知不携带 id。event 和 cancel 通过 params.request_id 指明业务请求。取消成功由原 invoke 返回一个终态，不能把取消通知本身当作完成确认。测试先等待 started，再取消任务，确认下次调用的 PID 不变。
2. [asyncio 子进程](https://docs.python.org/3.12/library/asyncio-subprocess.html)通过独立 stdin 和 stdout 管道连接。Worker 复制 stdout 的文件描述符保留给协议，再将常规 stdout 指向 stderr。这样普通打印不会形成额外帧。日志直接继承调用方 stderr。终止时要排空未读 stdout，避免写满管道的进程阻塞退出。
3. 受管 CPython 3.12.12 的 asyncio/streams.py 在 readline 读到没有 LF 的末尾时可返回部分数据。协议层必须显式拒绝截断。另测非法 UTF-8、重复键、非有限数、超长帧和错配 ID。事件序号从 1 开始，收到跳号即中断通道。
4. 任务运行和控制帧读取分处两个协程。异步 handler 等待时可以响应取消。阻塞代码可能长时间占住事件循环，所以请求预算由调用方控制。测试对不应答的进程实施强制回收，迟到的成功结果没有进入产物列表。
5. Core 使用 watchdog 的 DirectorySnapshot 差分检查新文件。OpenHands 环境使用 binaryornot.check.is_binary 检查实际内容。两者都通过相同服务签名返回文件引用。快照只在测试任务目录内执行，未注册长期监视器。

## 故障复现

运行 `bash environments/core.sh python -B -m pytest -q -s tests/test_invocation.py -p no:cacheprovider`。E02 覆盖不兼容的握手版本。E03 覆盖坏帧、事件乱序及 ID 错配。E12 覆盖错误任务、越界路径和篡改的文件。退出码 23、SIGKILL、超时和取消均为主动注入的进程故障，见[日志](../../reports/v0.3/phase2/probes.log)。

首轮错误版本探针仍尝试读取下一帧，握手被拒绝后产生 EOFError。调整测试对端，直接断言调用方关闭 stdin 且没有发出业务请求。当前测试不覆盖任意代码的资源限制、后台子孙进程清理或外部副作用回滚。
