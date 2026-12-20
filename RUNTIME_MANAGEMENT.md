# Runtime Management · v0.3 设计

## 资源与分配

Runtime 是带版本和平台信息的解释器及运行时。Environment 是基于某个 Runtime 构建的依赖环境。Component 是接入的库或实现。Worker 是承载一个或多个 Service 的进程。多个组件、Agent 可以共享环境，不为每个组件复制解释器。

| 运行单元 | 环境与进程 | 验证 |
|---|---|---|
| Core、Strands、副导演、Prop | 同一 Runtime、Environment 和进程 | PID、解释器、环境前缀和导入来源 |
| OpenHands | 独立项目、锁、环境及按需 Worker。解释器是否复用由调查决定 | PID 不同、环境前缀不同、依赖互不污染 |
| OpenUSD | 优先验证已有构建与目标环境的兼容性，必要时独立 Worker | pxr 路径、原生库、ABI、实际创建与打开 Stage |
| 第二个受管 Runtime | 用轻量探针覆盖第二种解释器配置，即使两套 SDK 版本兼容 | 执行实际代码，核对解释器真实路径与版本，不能只改配置别名 |

## Bootstrap 与 Provider

开发机先用不依赖 Python 的启动入口。识别系统和架构，从随附资源或受管缓存定位固定版本的 uv 与 Python。允许按配置下载缺失版本，先核验来源和校验和，临时目录准备成功后再切换。使用绝对入口，禁用对全局工具的隐式回退。重复初始化复用有效缓存，离线缺少组件时报告具体版本与路径。

启动器只处理准备 Core 所需的最小信息。由已启动的 Core 校验完整 Manifest、注册 Provider、同步其余环境并执行健康检查。安装内容、可写缓存、环境和用户任务目录分离。按平台、架构、解释器版本和锁文件指纹识别缓存。失败保留上一可用版本，记录诊断，不能改写全局配置。

Provider 统一提供探测、准备、定位、启动参数与健康检查。Phase 1 实现 ManagedPythonProvider。BundledPythonProvider 面向随包分发，ExternalRuntimeProvider 定位已提供的运行时，VendorSDKRuntimeProvider 处理 Kit 的专用启动器和原生库。仅标准 Python 环境使用 uv 同步。跨平台安装包、离线预置和升级渠道留待后续。

## Manifest 最小契约

建议使用 configs/runtimes.yaml。以下为字段约定，SDK 目标版本见[台账](VERSIONS.md)，受管工具及平台制品须在 Phase 1 锁定。

| 对象 | 字段与校验 |
|---|---|
| 根 | schema_version、runtimes、environments、workers。拒绝未知版本、重复键、未定义字段及悬空引用 |
| Runtime | ID、provider、python_version、os、arch、enabled；解释器由 Provider 定位或显式指定，记录解析后的绝对路径 |
| Environment | ID、runtime、project、依赖配置、lockfile、env、enabled。路径相对配置约定根解析，独立锁同步，拒绝不兼容约束 |
| Worker | ID、environment、entrypoint、transport、startup、env、enabled、启动/请求/空闲/停止超时和复用策略。超时为正值，环境变量不保存密钥明文 |

## 生命周期

注册定义 → 按需定位环境 → 启动 → 握手检查版本与能力 → 就绪 → 执行或复用 → 空闲回收或停止。复用时匹配环境指纹和任务归属，清除上一任务上下文。禁用条目不启动，失效环境不复用。

Manager 观测 PID、退出码、超时和 stderr。退出时结束受影响请求并失效对应实例，下一次调用可重新启动。取消先通知 Worker，宽限期后停止未响应进程并通知受影响任务。产生文件副作用的调用不可盲目重放。由 [CLI](README.md) 暴露状态、同步、诊断及指定环境的探针执行。
