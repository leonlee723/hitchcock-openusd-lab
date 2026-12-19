# 组件接入与替换指南 · v0.3 设计

先确定组件需要的能力、进程与许可，再选最小接入方式。以下为设计约定，实际模块路径和可执行示例随阶段测试补齐。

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
