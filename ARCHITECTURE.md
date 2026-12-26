# Hitchcock v0.3 系统架构

> OpenUSD 专项 0.3 使用[托管项目和独立工作层](docs/architecture/UNIFIED_USD_CORE.md)。OpenDCC 与独立 Worker 各自持有 Stage，经版本化 Gateway 合同发布，使用 Storm 验证，不依赖真实 Agent。下文沿用此前 v0.3 编号。

## 1. 从原方案到本期实现

| 原有基础或评审提案 | v0.3 决策 | 验证位置 |
|---|---|---|
| 本机固定 Python 3.12.12、uv 锁与源码 USD | 保留旧环境，新增受管解释器和独立依赖锁。先实测 ABI 再决定 USD 的位置 | Phase 1–3 |
| Qt Studio 为首个入口 | CLI 先调用 Application API。保留替换前端的能力 | Phase 5–6 |
| 各脚本直接启动进程 | 以 Provider 管理运行条件，以 Invocation 统一调用并处理错误 | Phase 1–2 |
| Strands 和 OpenHands 的概念委派 | 自有 Agent Interface，进程内 Prop 与独立 OpenHands Worker，[三个受管 Git Subtree](third_party/README.md) | Phase 1、3–5 |
| 电影级椅子与 NVIDIA 材质配对 | 本期先验收带抽屉的参数化书桌。六阶段后再评估 NVIDIA 能力 | Phase 5 |
| 本地作品 Git、数据库及 OpenHands 沙箱 | 先用独立工作目录、文件清单和事件记录跑通流程。上述产品设施后移 | 后续 |

```mermaid
flowchart TD
    CLI["CLI"] --> API["Hitchcock Application API"]
    UI["未来可替换 UI"] -.-> API
    API --> APP["Core · 项目、工作区与任务服务"]
    APP --> H["Harness · Strands Adapter / 测试副导演"]
    H --> AR["Agent Registry"]
    AR --> PROP["进程内 Prop Agent"]
    PROP --> AR
    AR --> OA["OpenHands Adapter"]
    OA --> INV["Invocation Layer"]
    APP --> INV
    INV --> SR["Service Registry"]
    INV --> RM["Runtime Manager / Runtime Registry"]
    RM --> W["OpenHands Worker"]
    INV --> T["Transport · 进程内 Python / 跨进程 stdio JSON-RPC 2.0"]
    T --> W
    T --> USD["OpenUSD 执行与独立校验"]
```

### 调用如何落到进程

1. Application API 负责准备环境、查询能力、发起任务、观察事件、取消和取回产物。CLI 只做参数、输出和退出码转换。Core 仅接收业务对象。
2. Agent Registry 查询定义、权限、输入输出和工厂。Internal Agent 延迟实例化并采用 Python 调用。External Agent 通过 Adapter 将业务任务转换为服务请求，不直接管理进程。
3. Service Registry 将服务 ID、方法、能力、契约版本关联到实现或 Worker ID。普通服务无需 Agent Loop。Invocation 检查调用参数、预算和取消状态。
4. Runtime Registry 记录 Provider、解释器、环境、Worker 定义及运行状态。Manager 根据绑定启动或复用进程，Transport 传递调用。能力查询不会启动全部进程。
5. OpenHands 返回程序与测试证据。Prop 通过应用提供的 USD 能力执行生成器和独立校验。可兼容时允许进程内执行，出现 ABI 或依赖冲突时切换 Worker。产物以任务相对路径和哈希关联。

见[运行时](RUNTIME_MANAGEMENT.md)、[通信契约](COMMUNICATION_PROTOCOL.md)、[Agent 设计](AGENT_HARNESS.md)与[接入指南](INTEGRATION_GUIDE.md)。

### Strands 与宿主职责

副导演和 Prop 各有独立的 Strands Agent Loop。Prop 选择规划、编码、单个变体的构建及检查工具，也可根据错误重新委派。宿主只提供能力并检查前置条件与发布证据。详见 [Agent Harness](AGENT_HARNESS.md)。工具的本地函数签名与跨进程协议独立。更换为 MCP 客户端时仍需保留宿主的任务约束和结果校验。

### 跨 Python 环境的 Agent 调用

**v0.3 用 stdio + JSON-RPC 2.0 调用独立 Worker，正式跨进程接口规划为 gRPC + Protocol Buffers。** [Phase 2](reports/v0.3/phase2/README.md) 已用探针服务验证进程边界和通信。[Phase 5](reports/v0.3/phase5/README.md) 已跑通书桌委派。下文的示意帧用于说明协议，实际文件名和请求见运行记录。RPC 边界由进程决定。即使两个环境都采用同一版本的 Python，OpenHands 仍在独立进程运行。

| 调用段 | 执行位置 | 调用方式 |
|---|---|---|
| 测试副导演 → Prop | Core 进程 A，环境 `hitchcock-core` | Strands Tool 适配器调用进程内 Python 方法 |
| Prop → OpenHands Adapter | 进程 A | Agent Registry 解析 `openhands`，校验权限和输入。Adapter 构造服务 `coding.openhands` 的 `run` 请求 |
| Invocation → Worker | 进程 A → 进程 B，环境 `openhands` | Service Registry 绑定 `openhands-coding`。Runtime Manager 提供进程和通道，Transport 负责收发 |
| Worker → OpenHands SDK | 进程 B | Worker 端 Transport 解包，服务处理器创建 SDK 会话并执行 Agent Loop。Core 无需安装或导入 OpenHands SDK |
| Prop → USD 执行与验证 | Core 服务分别启动独立 pxr 子进程 | usd.build 运行生成器，usd.validate 从磁盘重新打开 Stage。两个子进程使用 environments/core.sh 启动，输入输出为本机文件 |

#### 一次书桌任务的调用顺序

```mermaid
sequenceDiagram
    participant P as Prop Agent（A）
    participant I as Registry / Adapter / Invocation（A）
    participant M as Runtime Manager（A）
    participant T as Transport（A）
    participant W as OpenHands Worker（B）
    participant S as OpenHands SDK（B）
    P->>I: 委派 desk-01 的编码任务
    I->>M: 获取 openhands-worker
    alt 没有可复用的就绪实例
        M->>W: 用目标环境的解释器启动入口
        M->>T: 绑定子进程管道
        T->>W: initialize（版本与所需服务）
        W-->>T: 协议版本、服务能力和进程身份
        T-->>M: 握手通过
    else 已有兼容的空闲实例
        M->>M: 检查健康与环境指纹，清理上个任务上下文
    end
    M-->>I: 返回就绪通道句柄
    I->>T: 调用 coding.openhands.run
    T->>W: invoke（请求 r-17）
    W->>S: 在 desk-01 工作目录执行编码和测试
    loop 可有多条进度事件
        S-->>W: 工具活动
        W-->>T: event（r-17，序号）
        T-->>I: 转发到任务事件流
    end
    S-->>W: 程序、参数和测试结果
    W-->>T: r-17 的 result 或 error
    T-->>I: 统一响应或错误
    I-->>P: 校验后的产物引用或失败原因
```

启动示例为 `<openhands-env>/bin/python -m hitchcock_openhands_worker`。Manager 通过 Provider 解析目标解释器的绝对路径，传入指定工作目录和允许的环境变量。Core 保持原解释器和依赖路径。双方交换结构化值与文件引用，不传递 Python 实例、SDK 会话或 USD Stage 对象。握手失败时不下发任务。

#### 当前实验的 JSON-RPC 报文

假设两个本机进程已约定任务目录。下面四行依次是 Core 写入子进程 stdin 的请求、Worker 从 stdout 发出的进度和成功响应，以及同一请求的**替代失败响应**。一次调用只能返回其中一个终态。示例路径、长度和哈希为占位值。

```jsonl
{"jsonrpc":"2.0","id":"r-17","method":"invoke","params":{"protocol_version":1,"task_id":"desk-01","service_id":"coding.openhands","method":"run","input_schema":"coding.task.v1","input":{"spec":"input/desk.json","output_dir":"candidate/"},"timeout_ms":120000}}
{"jsonrpc":"2.0","method":"event","params":{"request_id":"r-17","sequence":1,"type":"progress","payload":{"step":"testing"}}}
{"jsonrpc":"2.0","id":"r-17","result":{"output_schema":"coding.result.v1","output":{"tests_passed":true},"artifacts":[{"task_id":"desk-01","artifact_id":"program","path":"candidate/generator.py","media_type":"text/x-python","size":1024,"sha256":"0000000000000000000000000000000000000000000000000000000000000000"}]}}
{"jsonrpc":"2.0","id":"r-17","error":{"code":-32001,"message":"生成器测试失败","data":{"code":"TEST_FAILED","retryable":false,"details":{"exit_code":1}}}}
```

- 一行一帧，UTF-8 编码，以 LF 结束。Worker 捕获 SDK 与子命令输出，普通日志走 stderr。外层 `id` 映射统一消息的 `request_id`。同一 `task_id` 下的修复、执行和验证各用新请求 ID。
- Core 校验任务归属、相对路径、文件长度与 SHA-256，再把产物交给 USD 执行服务。编码任务成功只说明程序已返回。资产通过还需要独立 pxr 校验。
- 用户取消或超时后，Core 发出 `{"jsonrpc":"2.0","method":"cancel","params":{"request_id":"r-17"}}`。Worker 必须能在 SDK 执行期间读取控制消息。Core 丢弃迟到结果，宽限期后由 Manager 停止失联实例。异常 EOF 时将未完成请求标记为 Worker 退出，保留候选和诊断，不自动重放写文件操作。

#### 正式方案如何替换为 gRPC

拟由 Worker 提供 gRPC 服务，Core 的 GrpcTransport 持有客户端。Manager 负责进程与端点就绪检查。Agent Registry、Prop 和 OpenHands 业务适配器继续使用原有 Invocation 接口。以下仅为服务签名草案，消息字段沿用[统一消息定义](COMMUNICATION_PROTOCOL.md)。

```proto
service WorkerService {
  rpc Initialize(Hello) returns (Capabilities);
  rpc Invoke(InvokeRequest) returns (stream InvokeFrame);
}
```

| 业务语义 | stdio JSON-RPC 2.0 | gRPC + Protobuf 草案 |
|---|---|---|
| 协商版本和能力 | initialize 请求与响应 | Initialize 一元调用 |
| 长任务和进度 | invoke 请求与 event 通知 | Invoke 服务端流，InvokeFrame 用 oneof 区分事件、结果和领域错误 |
| 终态 | result 或 error | 最后一帧携带结果或领域错误。连接中断等 RPC 故障由状态码映射。已收到终态时不重复结算 |
| 超时与取消 | 本地截止时间与 cancel 通知 | 传播剩余时间为 RPC deadline，取消调用并由 Worker 通知 SDK 停止 |
| 文件交付 | 本机任务目录中的 ArtifactRef | 同一引用契约。跨主机需要另行提供可解析的文件传输方式 |

Phase 2 用测试服务验证管道与失败路径，Phase 4–5 用真实 OpenHands 验证委派和产物。Phase 6 用替代 Transport 重跑契约样例，正式 gRPC 互操作仍需另行实测。

## 2. USD 与长期制作约定

Phase 5 使用独立任务目录。以下为后续 The Study 的场景布局参考，完整镜头、人物和渲染系统不进入六阶段验收。

```text
TheStudy/                       # 作品目录示例，独立于产品源码
  project.json
  decisions/
  storyboard.md
  shot.json
  scene.usda
  layers/layout.usda
  layers/lighting.usda
  layers/camera.usda
  layers/performance_baked.usda
  layers/director_overrides.usda
  assets/props/chair_001/{generator.py,parameters.json,asset.usda}
  assets/characters/actor/{generator.py,parameters.json,asset.usda}
  performance/{body.json,expression.json,speech.json}
  audio/
  render_settings/{storm,rtx,cycles}/
```
目录为候选，按阶段创建。root layer 负责有序组合；最强 director_overrides 优先于生成层（具体 composition arc 强度由测试验证）。资产 Reference 复用；Payload 按需加载；Variant 表达造型选项；重复书籍可实例化。生成层只由生成器维护，手工层只承载有意修改。修改前后用 composed Stage 比较，必要时使用属性 stack 查询来源。USDA 用于结构及语义，USDC 用于大型数据。不得用 flatten 覆盖原始可编辑层；仅为测试或适配输出临时快照。

## 3. 约定
Y-up，米制，默认 Prim /World，稳定命名。明确 USD 摄像机局部 -Z 视线、+Y 上方，测试世界矩阵、焦距、画幅与构图。24 fps/timeCodesPerSecond；输出帧 0–239。独立音频使用相同零点，以秒为权威时间，映射到 frame/timeCode；记录舍入策略。台词和动作修改后重算对应时间段。

## 4. 计算能力
初期直接 pxr + NumPy，按需求增量引入 SciPy、trimesh、Manifold、OpenSubdiv/libigl；Warp 在有性能需求时引入。先对每个算法用确定性 Python 版本做测试，再考虑 GPU 或 OpenExec。PhysX/Newton 属后期可选，不为简单镜头引入完整物理引擎。
OpenExec 独立原生插件环境：读取 authored inputs → 注册/执行 computation → 请求输出 → 验证缓存/失效 → 由应用读取或 bake 标准 USD 属性。核对锁定版本的 C++ API；不假定 Python 可注册任意计算或直接写入 Stage。插件失败不影响普通 Python 路径。Warp 适配需要实验，不预设已有集成。

## 5. 人物与表演
先风格化程序生成 Mesh、Skeleton、BindingAPI、rest/bind transforms、joint indices/weights。再实现 FK、必要 IK、步态及道具抓取约束。身体、表情、台词音素/viseme 独立编辑；显式定义通道冲突、权重范围、合成规则，再写入最终 UsdSkel.Animation 和 Blend Shape 权重。不得依赖 Layer 自动叠加数组。验证权重归一化、关节顺序、变形、手与书的约束误差。TTS 或录音和音素对齐是 USD 之外的能力；Audio2Face-3D 为审批后对照实验，非必选。音频独立合成，UsdMedia 仅可选关联元数据。

## 6. 渲染接口
建议最小 Python contract（不是已实现代码）：RenderRequest 包含 stage_path、camera_path、frames、resolution、output_dir、renderer_options；RenderResult 包含 status、frames_written、versions、logs、timings、error。各 adapter 使用各自进程和环境，返回实际结果。Storm 使用 usdview/适用的离屏工具；RTX 优先 ovrtx/ovstage，必要时评估 Kit fallback；Cycles 用独立 Hydra delegate，不启动 Blender。RTX 独立 SDK 不必等同 Hydra delegate。验证相同场景、摄像机、帧和色彩配置；允许后端专用配置，明确材质差异。禁用静默 fallback。

## 7. 进程与 ABI 隔离
core: uv + 经验证的 pxr；storm: 对应源码构建的 Imaging；cycles: 与同一 USD ABI 匹配的 delegate；rtx: SDK 要求的 Python/运行时；openexec: 对应 USD 的 native plugin。可共用已验证 build，但不盲目混合 wheel 和源码动态库。旧实验保留原有文件与脚本入口。新 Worker 遵循统一通信契约，使用产物引用传递 USD。

## 8. 质量与反馈
结构测试 → composed Stage 校验 → 关键帧渲染 → 实际观看 → 动画/音画检查 → 导演确认。审核者无法查看实际图像或视频时记录 PARTIAL 和缺失证据。Procedural SDK 仅沉淀通过测试且重复使用的函数。

## 9. 研发与产品的共享边界

计划由 `src/hitchcock/cli/` 承载首个入口，`src/hitchcock/` 承载应用服务、Harness、Agent、工具、DCC和调用协议。上游源码位于 `third_party/`，由自有适配层调用。以上为目标路径，实际目录随功能建立。

新能力先做可运行探针，再接入共用实现，从实验入口和产品入口验证同一行为。版本化知识包保存来源、适用运行时、探针与失败案例。历史 DC-00 保持隔离。USDCraft 属可选几何研究，NIM 调用单独审批。人物宏观形变、微观法线和皮肤着色分开验证。资产修复写回生成器，保留导演覆盖和可追溯参数，详见[制作规范](ASSET_AUTHORING.md)。
