# Hitchcock 系统架构

> 2026-12-19 · 目标架构，实际运行状态见 [版本台账](VERSIONS.md)

## 1. 运行边界

一个产品仓库维护共享实现。每部作品拥有独立目录和版本历史。Qt、CLI 和实验入口调用同一组应用服务。初期采用本机进程、结构化消息与文件引用，按 ABI、权限与故障隔离需求划分进程。

```mermaid
flowchart TD
    UI["Qt Studio"] --> APP["项目服务与任务调度"]
    CLI["CLI / 隔离实验"] --> APP
    APP --> H["Hitchcock Harness · Strands Python"]
    H --> AD["副导演"]
    AD --> PA["道具师"]
    PA --> NV["NVIDIA 材质 Skill 与决策校验 · P00"]
    NV -->|通过校验的材质提案| D
    PA --> OH["OpenHands 受限编码任务"]
    OH --> C["候选程序与参数"]
    C --> D["DCC Core · 生成与组合 OpenUSD"]
    D --> V["独立结构和几何校验"]
    V --> R["渲染适配器 · Storm / RTX / Cycles"]
    R --> H
    V --> H
    H --> APP
    APP --> D
    APP --> DB["SQLite 与检索索引"]
    APP --> G["作品仓库 · 本地 Git 与 LFS"]
    G -. 授权后同步 .-> REMOTE["可选 Gitea"]
```

| 组件 | 职责和约束 |
|---|---|
| Studio | PySide6 提供项目、对话、资产树、视口、进度、取消、比较、撤销和确认。交互相机直接更新预览，写入镜头相机走项目命令。耗时工作不得阻塞 UI |
| 项目服务 | 接收自然语言和直接编辑，校验权限与基线，协调本地事务、工作区、撤销和版本发布。每个作品只有一个正式写入入口 |
| [Harness](HARNESS.md) | 维护会话和任务状态，调用专业 Agent、Skills 和工具。根据校验与真实图像决定修复或展示 |
| DCC Core | 检查来源，生成或修改候选层，加载组合场景，计算语义差异与依赖影响。工具须声明读写范围 |
| [数据和版本服务](DATA_AND_VERSIONING.md) | 管理项目索引、检索、决定、快照和远端同步。模型记忆不得替代当前场景或提升权限 |
| 研究入口 | 共用产品命令，运行在隔离副本。保留独立判分逻辑及版本，禁止写制作库 |

请求携带项目、任务、资产、基础版本、候选版本与允许操作。预览额外携带相机、后端和请求序号。用户连续修改时，只有匹配当前候选及最新请求的结果能更新视口。取消后拒绝迟到的写入。渲染器崩溃可从候选重试，已确认版本保持可用。

## 2. 权威场景与生成器
```text
TheStudy/                       # 用户作品仓库示例，独立于产品源码
  project.json
  decisions/
  .hitchcock/                    # 本地状态，忽略版本跟踪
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
core: uv + 经验证的 pxr；storm: 对应源码构建的 Imaging；cycles: 与同一 USD ABI 匹配的 delegate；rtx: SDK 要求的 Python/运行时；openexec: 对应 USD 的 native plugin。可共用已验证 build，但不盲目混合 wheel 和源码动态库。通过 USD 文件和 JSON 请求/响应边界通信；本地基础流程无需 HTTP 服务。缓存不提交，大型资产按作品策略使用 Git LFS 或独立存储；源码 commit、参数、测试与小 USDA 进入 Git。

## 8. 质量与反馈
结构测试 → composed Stage 校验 → 关键帧渲染 → 实际观看 → 动画/音画检查 → 导演确认。审核者无法查看实际图像或视频时记录 PARTIAL 和缺失证据。Procedural SDK 仅沉淀通过测试且重复使用的函数。

## 9. 研发与产品的共享边界

计划由 `apps/` 承载 Studio 和 CLI，`src/hitchcock/` 承载应用服务、Harness、Agent、工具、DCC、渲染、检索和版本管理。上游源码位于 `third_party/`，由自有适配层调用。以上为目标路径，实际目录随功能建立。

新能力先做可运行探针，再接入共用实现，从实验入口和产品入口验证同一行为。版本化知识包保存来源、适用运行时、探针与失败案例。历史 DC-00 保持隔离。USDCraft 属可选几何研究，NIM 调用单独审批。人物宏观形变、微观法线和皮肤着色分开验证。资产修复写回生成器，保留导演覆盖和可追溯参数，详见[制作规范](ASSET_AUTHORING.md)。
