# Runtime Management · v0.3 设计

## 资源与分配

Runtime 是带版本和平台信息的解释器及运行时。Environment 是基于某个 Runtime 构建的依赖环境。Component 是接入的库或实现。Worker 是承载一个或多个 Service 的进程。多个组件、Agent 可以共享环境，不为每个组件复制解释器。

| 运行单元 | 环境与进程 | 验证 |
|---|---|---|
| Core、Strands、副导演、Prop | 同一 Runtime、Environment 和进程 | PID、解释器、环境前缀和导入来源 |
| OpenHands | 独立项目、锁、环境及按需 Worker。与 Core 共享 py312，按请求启动 openhands-coding | PID 不同、环境前缀不同、依赖互不污染 |
| OpenUSD | 优先验证已有构建与目标环境的兼容性，必要时独立 Worker | pxr 路径、原生库、ABI、实际创建与打开 Stage |
| 第二个受管 Runtime | 用轻量探针覆盖第二种解释器配置，即使两套 SDK 版本兼容 | 执行实际代码，核对解释器真实路径与版本，不能只改配置别名 |

## Bootstrap 与 Provider

开发机先用不依赖 Python 的启动入口。识别系统和架构，从随附资源或受管缓存定位固定版本的 uv 与 Python。允许按配置下载缺失版本，先核验来源和校验和，临时目录准备成功后再切换。使用绝对入口，禁用对全局工具的隐式回退。重复初始化复用有效缓存，离线缺少组件时报告具体版本与路径。

启动器只处理准备 Core 所需的最小信息。由已启动的 Core 校验完整 Manifest、注册 Provider、同步其余环境并执行健康检查。安装内容、可写缓存、环境和用户任务目录分离。按平台、架构、解释器版本和锁文件指纹识别缓存。失败保留上一可用版本，记录诊断，不能改写全局配置。

Provider 统一提供探测、准备、定位、启动参数与健康检查。Phase 1 实现 ManagedPythonProvider。BundledPythonProvider 面向随包分发，ExternalRuntimeProvider 定位已提供的运行时，VendorSDKRuntimeProvider 处理 Kit 的专用启动器和原生库。仅标准 Python 环境使用 uv 同步。跨平台安装包、离线预置和升级渠道留待后续。

## Manifest 最小契约

[configs/runtimes.toml](configs/runtimes.toml) 使用 schema_version 1，由标准库 tomllib 解析。平台为 Linux x86_64 glibc。启动脚本固定 uv 0.13.15 的 wheel 和可执行文件 SHA-256，使用 uv 内置下载清单安装 CPython 3.12.12，随后由 Manager 准备其余项。引导版本升级须同步修改脚本和注册表。

可将 HITCHCOCK_HOME 指向绝对路径，默认 .lab/p1。其下 uv、python/、cache/ 和 envs/ 分别存工具、解释器、缓存和环境。UV_OFFLINE=1 禁止联网下载。两个项目各有 pyproject.toml 和 uv.lock，按目标执行 uv sync --locked。当前环境原地同步，升级失败时的原子回滚仍待实现。

runtime list 与 status 输出启用项的路径和安装状态。doctor 实测版本与前缀，对环境额外运行离线同步检查和 uv pip check。run 使用指定解释器的 -I -B 模式运行 Python 参数，返回子进程退出码。此入口执行本机可信代码，不提供沙箱。

| 对象 | 字段与校验 |
|---|---|
| 根 | schema_version、runtimes、environments、workers。拒绝未知版本、重复键、未定义字段及悬空引用 |
| Runtime | ID、provider、python_version、os、arch、enabled；解释器由 Provider 定位或显式指定，记录解析后的绝对路径 |
| Environment | ID、runtime、project、lockfile、enabled。路径相对配置约定根解析，独立锁同步，拒绝不兼容约束 |
| Worker | ID、environment、entrypoint、transport、enabled、reuse 以及 startup_ms、request_ms、idle_ms、stop_ms。超时为 1–86400000 的整数，入口限仓库内 Python 文件，当前仅支持 stdio-jsonrpc |

## Phase 2 生命周期

[两个 Worker 配置](configs/runtimes.toml)均按需启动。RuntimeManager 解析环境与解释器，[Channel](src/hitchcock/stdio.py) 管理子进程。工作目录为受管目录下 tasks/<task_id>/，子进程环境仅设置 PATH、HOME、VIRTUAL_ENV 和 LANG。测试服务按请求生成文件名。每个通道一次只允许一个活动请求，并发占用返回 BUSY。不同通道可并行。

握手核验版本、服务、方法、Schema、PID、Python 版本、环境及前缀。复用比较任务目录、解释器路径及修改时间、site-packages 修改时间、项目配置、锁和入口文件哈希。它不扫描每个依赖文件，依赖检查另用 runtime doctor。切换任务时重启进程。同一任务内允许保留已写文件。默认启动和调用上限各 5 秒，空闲 30 秒后回收，取消确认及停止各等待最多 500 毫秒。进程分离不提供安全沙箱。

## 后续扩展原则

注册定义 → 按需定位环境 → 启动 → 握手检查版本与能力 → 就绪 → 执行或复用 → 空闲回收或停止。复用时匹配环境指纹和任务归属，清除上一任务上下文。禁用条目不启动，失效环境不复用。

Manager 观测 PID、退出码、超时和 stderr。退出时结束受影响请求并失效对应实例，下一次调用可重新启动。取消先通知 Worker，宽限期后停止未响应进程并通知受影响任务。产生文件副作用的调用不可盲目重放。由 [CLI](README.md) 暴露状态、同步、诊断及指定环境的探针执行。

Phase 4 的 [openhands-coding](configs/runtimes.toml) 复用 openhands 环境，每次请求新建进程，预算上限 300 秒。任务目录必须为空，启动后通过独占创建 .hitchcock-request 标记占用。失败保留现场。查询注册信息不会创建会话或启动进程。

## Phase 5 · 本机 OpenUSD

受管 Core 通过 Worker 使用 USD。Phase 0.1 起，usd.build、usd.validate 和 dcc-worker 使用[统一 SDK](docs/architecture/UNIFIED_OPENUSD_SDK.md)和受控 CPython 3.10.12。每次服务启动独立解释器。旧 environments/core.sh 和 .venv 保留为研究、测试驱动和构建工具环境。运行 `./hitchcock runtime sdk` 查看合同，运行 `bash scripts/opendcc/probe.sh` 核验实际加载。

编码 Worker 仍为 300 秒上限。内部 Agent 上限为 900 秒，单次 USD 服务上限为 30 秒，父请求超时会中止子调用。执行生成代码仍需可信任务，子进程与用户拥有相同的本机文件权限。
