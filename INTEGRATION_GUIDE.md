# 组件接入与替换指南 · v0.3 设计

先确定组件需要的能力、进程与许可，再选最小接入方式。Phase 2 已提供下列服务示例，其他接入方式按后续阶段推进。

| 要接入的对象 | 修改位置与步骤 | 最小验收 |
|---|---|---|
| Python SDK | 查上游约束和原生依赖，按[源码规则](THIRD_PARTY.md)锁定，在 integrations/ 写适配器。兼容时共用环境 | 实际导入路径、最小调用、升级与回退 |
| 新 Python Runtime | 向 Manifest 增加已支持 Provider 的配置，绑定独立环境和锁 | 执行解释器探针并核对路径，原环境不变 |
| 新 Provider 或 Vendor SDK | 实现定位、准备、启动与检查，登记 Provider。专用启动器自行管理原生库和扩展 | 用小型替代 Provider 验证无需修改 Manager |
| 普通 Service | 注册方法、输入输出、能力、实现或 Worker 绑定 | 例如通过 API 调用文件摘要服务，无需创建 Agent |
| Internal Agent | 实现自有接口，注册工厂、权限和 Schema，按需转换为 Strands Tool | 进程内调用、延迟实例化、拒绝未授权调用 |
| External Agent | 增加独立项目、Worker、服务定义和 Adapter，通过 Registry 引用服务 | 指定环境启动、事件、取消、异常与产物返回 |
| 其他 Agent Framework | 在适配器中转换工具、消息、上下文和事件，公共对象保持自有类型 | 相同任务契约，无需改写已有 Agent |
| 替换 UI | 新前端通过 Application API 查询、委派、观察和取消任务 | 用第二个轻量调用入口复用 CLI 的同一任务，无需安装 UI 框架 |
| 替换传输 | 转换[统一消息](COMMUNICATION_PROTOCOL.md)，重跑成功和失败样例 | 不更改 Agent Registry、Prop 或 OpenHands 业务适配逻辑 |

未来 Kit / USD Composer 可作为前端和场景服务，通过 VendorSDKRuntimeProvider 保持独立 Python、扩展、原生库和图形进程。计划经 gRPC 接入 Core，可由自研前端替换。本轮不安装 Kit，不移植专有组件。用户项目 Git 服务接入方案另议。

## Phase 2 · 在同一应用中复用 Worker

在仓库根目录完成 bootstrap 后执行下列代码。开发示例使用 src.hitchcock 导入路径，与测试一致。将服务 ID 换为 probe.local 或 probe.openhands 即可切换执行位置。

```bash
.lab/p1/envs/core/bin/python -B - <<'PY'
import asyncio
from src.hitchcock.invocation import probe_services
from src.hitchcock.runtime import ROOT, RuntimeManager

async def main():
    async with probe_services(RuntimeManager(ROOT / ".lab/p1")) as api:
        for text in ("first", "second"):
            result = await api.invoke("probe.core", {"text": text}, task_id="example")
            print(result["output"]["pid"], result["artifacts"][0]["path"])

asyncio.run(main())
PY
```

[Invocation.register](src/hitchcock/invocation.py) 将服务 ID、方法、输入与输出 Schema、验证函数绑定到一个异步 handler 或一个已启用的 Worker。新增独立服务时要同时提供相应 Worker 实现和握手信息。worker.py 按服务选择 probe 或 coding.openhands 处理器。调用方可用 asyncio.create_task 启动 invoke，收到 started 后用 task.cancel() 取消，等待任务并处理 Failure。单通道不会自动排队或重放。示例见[生命周期测试](tests/test_invocation.py)。

## Phase 4 Agent 接入

通过 [configured](src/hitchcock/agents.py) 获取 Registry。在 `async with registry.invocation` 内用 `await registry.invoke("openhands", task, caller="cli", task_id=task_id)` 直接调用，或将 `as_strands_tool(registry, "openhands", task_id=task_id)` 交给 Strands Agent。工具绑定一次编码任务，重试须换新的任务 ID。可执行示例见[跨进程回放](experiments/agents/check.py)。

进程内实现可用 register 传入 AgentSpec 和无参工厂，或用 load 显式提供工厂名到工厂的映射。配置不能任意导入 Python 模块。首次调用才构造异步处理函数。两条路径见[注册测试](tests/test_agents.py)。

## Phase 5 · 离线复核

完成 SDK 和现有 OpenUSD 本机构建后，运行 `./hitchcock runtime run core experiments/desk/recheck.py`。脚本核验归档清单，在临时目录执行三套生成程序及其测试，重新打开九份场景并比较字节和宽度变化。不会请求模型。说明见[阶段报告](reports/v0.3/phase5/README.md)。
