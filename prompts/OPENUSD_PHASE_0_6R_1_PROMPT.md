# Hitchcock — Phase 0.6R.1
## Cycles Hydra Source Integration, OptiX & GPU Interoperability Foundation
### AI-Native World Authoring Platform / Controlled Renderer Source and Compatibility

- 日期：2026-12-27（北京时间）
- Prompt 修订：v1.1 — Pre-phase Git remote checkpoint / CPU–CUDA–OptiX / GPU Resource & Data Interop
- 项目：hitchcock-openusd-lab
- 前置：Phase 0.6A、0.6A.1、0.6R；ROAD_MAP_V0_5.md
- 本阶段性质：候选渲染器源码治理 + 有限兼容性修复 + 可重建独立运行时 + OptiX 实证 + 统一 GPU 资源与数据交接可行性研究，不是完整渲染产品开发。
- 下一阶段：Phase 0.6B — World SDK Foundation & Generic Authoring（须依据本阶段验收与用户决策）。
- 当前候选：Cycles Hydra（DCC 渲染）；Storm（正式编辑预览）；Genesis World + Quadrants（Limited 物理/计算首选）；Newton/Warp（独立备选）。本 Prompt 的执行不等于批准正式产品默认值、分发、升级依赖或变更物理后端。
- 适用环境：当前 Linux x86_64 / NVIDIA RTX 3080 Laptop（sm86）的实测环境；其他平台保留设计与状态，不得宣称已验证。

---

# 给 Codex 的任务

在当前 hitchcock-openusd-lab 仓库中执行 Phase 0.6R.1。**第一项强制任务是 C01：冻结执行前代码、完成明确范围的 Git 提交、annotated tag 与远端 push，核验远端提交和 tag 后才开始本阶段源码集成、构建及实验。** 本 Prompt 对此前“不 push”的限制仅开放这一项前置基线归档；不自动授权发布新的 Phase 0.6R.1 成果、合并开发分支或分发第三方二进制。

用户的战略目标不是复制传统 DCC，而是建立 **AI-Native World Authoring Platform**：OpenUSD 是唯一权威持久场景；可编辑对象、计算、物理语义、仿真、渲染和验证是平台基础能力。Film、Robotics Lab、Physics Lab、Agent World 等是未来可扩展应用，不应侵入核心。

0.6R 已证明锁定的 Cycles Hydra 可以在同版 OpenUSD SDK 下独立真实成像，且可消费真实物理轨迹和 OpenExec/Quadrants 的标准 USD 输出。但其研究结论是 Limited，而非生产可用。用户此前要求将 Genesis World 与 Quadrants 以源代码形式纳入 third_party，降低未来深度定制与长期治理的风险。现在将同样原则用于唯一 DCC 渲染跟踪候选 Cycles。

本阶段必须建立下列闭环：

1. 精确锁定、筛选、合并独立 Cycles 上游源代码到 third_party/cycles，保留许可证与可追溯历史。
2. 在仓库外层建立可重现的隔离构建、设备与运行时身份；从合并源码实际构建 HdCyclesPlugin 并渲染，不能调用旧实验二进制冒充本阶段构建。
3. 对原生 Sphere/Cube 丢失、灯光归一化、基本材质/UV/细分、GPU 冷启动和设备验证等 P0 缺口实施有限、可证明的修复或显式兼容适配；将 NVIDIA OptiX 从历史 NOT_RUN 提升为 P0，完成真实源码构建/运行集成、实际 Cycles Hydra OptiX 渲染及同场景 CPU / CUDA / OptiX 量化对比。
4. 独立定位 MaterialX 在 stage composition 与 shader translation 的边界，并在可控条件下实测最小 graph；不要把该风险留成无证据的“支持”。
5. 验证渲染器仍能正确消费 Genesis/Quadrants、Newton、OpenExec 的真实历史工件；明确传感器深度与实例身份、时间、运动模糊等限制。
6. 评估 Genesis World / Quadrants / Cycles（CUDA、OptiX）各自 GPU context、显存、调度、初始化与释放行为，建立最小共享 GPU 资源治理合同和实测证据；保持 Storm 编辑视口与正式 Runtime 隔离。
7. 专项研究 Quadrants → Cycles 的 GPU 数据交接（设备 buffer、同步、所有权、跨进程及 renderer 消费边界），区分快照、CPU staging、GPU copy 与真正零拷贝；不要求生产级 zero-copy，不以 Quadrants 重写或替代 Cycles CUDA/OptiX 内核。OpenUSD 仍是唯一权威持久场景；Runtime Scene State 仅为可验证的短期运行状态。
8. 维持 0.6A.1 和 0.6R 原始证据不变，保护正式 SDK、运行时与 release，完成执行前基线提交/打标/推送验证，以及 Git 源码更新、冲突处理和回退演练。
9. 产出可信的能力矩阵与 Phase 0.6B handoff，向用户申请选择唯一正式渲染候选；不得自动开始 0.6B。

不以增加大量代码或修复全部上游问题为目标。没有安全、可维护的方案时，记录 BLOCKED 并提出最小后续方案。仅在 P0 达标后建议进入 0.6B，不因 P1 探索失败无限延长 Phase 0。

---

# 1. 前置证据、风险和优先级

## 1.1 先阅读并重新核对

必须阅读仓库实际存在的文件（以实际路径为准，不创建重复架构）：

- AGENTS.md、README、现有 phase roadmap 与本 Prompt
- reports/PHASE_0_6A_REPORT.md、reports/PHASE_0_6A_1_REPORT.md、reports/PHASE_0_6R_REPORT.md（实际命名若有差异则审计定位）
- reports/phase-0-6r/{gates.json,trace.json,analysis.json,metrics.json,checksums.sha256,local-files.json,baseline.sha256,inputs.sha256,delivery,freeze,git-exit}
- docs/architecture/{RENDER_BACKEND_COMPATIBILITY_MATRIX.md,RENDER_JOB_AND_ARTIFACT_CONTRACT.md,RENDER_SIMULATION_INTEROP.md,PHYSICAL_AI_SOURCE_INTEGRATION.md,PHYSICAL_BACKEND_BUILD_AND_RUNTIME_IDENTITY.md,UNIFIED_USD_CORE.md,COMPUTE_ARCHITECTURE.md}
- docs/decisions/phase06r-renderer-assessment.md
- experiments/render06r/{README.md,source.sh,deps.sh,build.sh,compat.cmake,clang.sh,host.cpp,host.sh,kernel.sh,worker.py,consume.py,trace.py,metrics.py,history.py,replay.sh,limits.json,locks/}
- third_party/README.md、upstreams.json、Genesis/Quadrants 的独立源码登记、原版/定制版 patch queue 和更新流程
- 正式 native build、SDK manifest、runtime manager 和发布脚本；0.4/0.5/0.6A/0.6A.1 的本地 evidence manifests。

研究用工作目录：.lab/phase06r.rVv6mGQU（只读）。源码、构建、输出、日志、真实 ELF、缓存等原始工件仅用于核验与获取已锁定输入，绝不可原地运行会写入的脚本。不得修改旧报告或重生成旧 checksums 来掩盖漂移。

## 1.2 审核已知事实（必须以现场证据复核）

| 项目 | 0.6R 基线 |
|---|---|
| 研究 Gate | 11 PASS，R10 PARTIAL；整体 Limited |
| 原 0.6R Git | HEAD 85525d81b85045564b3915e1e02de7c813d922ad；baseline/pre-0.6R 指向该提交；phase-0.6A.1 指向 5d6b516c3c28b1f5dd869c39afef1fdc75eea225；0.6R 交付尚未提交（若当前已有用户后续提交，以现场为准） |
| Cycles upstream | https://projects.blender.org/blender/cycles.git；mirror https://github.com/blender/cycles.git |
| Cycles commit | 7c48cb71e997a022595910549ab6c5a8bb6c0e8d |
| Cycles 原始 tree | 48714ef36b944c2f5a9cdddf58036c31fc0d798f |
| lib-linux_x64 | bd0e2baa6748315282b8b95749d421c4b2ed8b4c；tree aa4c626c176beaf9a4cdba6ed4d308bf30b5e155；按原 locks/libs.sha256 验 13 项真实 LFS 工件 |
| USD SDK | usd-v26.11.1-ec284aa60e6c60ce；OpenExec/MX OFF；CPython 3.12.16、CXX11 ABI 1；不得替换正式版本 |
| 构建 | Route A；GCC 12.3 + Clang14 for cycles_hydra/hdCycles；C++20 与 USD bool specialization 的 GCC 问题已由仓库外适配绕开；Host C++17 |
| 旧 ELF | HdCyclesPlugin SHA256 30d3d571f655ce9f5533a7dc4f36753f6620aac0ae130f17feb65131cc8371e2；Build ID b016b2b1e66aba07de1310a5cc444e021687e9e3；仅历史参照 |
| CUDA | 12.8.1 / driver 580.196.07 / sm86；冷 JIT 请求 180 秒 timeout；离线 kernel 403.13s；gpu2/gpu3 1.026/0.708s；旧 cubin c89a421f815995a11cf7a7cd5531c4a9013acb9beb6ceefbd44aeeefce2e4290 |
| OptiX | 0.6R SDK 缺失，实际 OptiX 渲染 NOT_RUN/BLOCKED；本阶段升级为 P0，不把历史 CUDA 实测当 OptiX 证据 |
| GPU 交互 | 0.6R 已有独立 worker 和顺序 GPU 证据；Genesis/Quadrants/Cycles 全链统一显存调度、跨进程 GPU buffer 共享及 Cycles 实际消费均未形成验收结果 |
| 真实成像 | 65 requests：54 ACCEPTED_BUFFER、3 DARK、8 NO_ARTIFACT；包括负测。成像通过不等于能力通过 |
| 原生几何 | Sphere、Cube prototype 不可见；标准 Mesh 可见；Subdiv 要显式 refine；BasisCurves 部分可见；Mesh 实例可见但 ID 恢复失败 |
| 光照 | 原 motion.usda 的 direct RGB max 6.522e-5；显式 lit.usda 的 Key.normalize overlay 有效。不能把无光源强度语义变化的转换说成修复 |
| MaterialX | 正式 SDK discovery 不支持 mtlx；独立 MX-enabled Storm 候选通过；Cycles 三次 MX stage composition rc3，未进入 shader translation |
| Camera / AOV | Beauty、camera-z、world-normal、Prim ID 限定通过；DOF 已验证；真实运动模糊 FAIL；Albedo、Motion Vector、Cryptomatte NOT_RUN；色彩管理待核验 |
| 真实交接 | Newton 和 Genesis 本地 pristine 四个时间点 0、8、24、48；Genesis custom 第 8 帧；投影边界最大误差约 .464px；真实软体与布料可消费，但近景不足 |
| OpenExec / Quadrants | S0/S2 宽 122/184px，q-exec0/2 高 93/139px；18 个 Exec binaries、10 个新 CUDA 输出与基线字节相等；标准 USD bake 非直接互通 |
| 感知 | 静态默认 147 个边缘 mask mismatch；no-MSAA 诊断为 0；动态内部 58,740 samples 中 ID 差 0、16,441 depth error >0.02m，最大约 0.1013m；深度未达标 |
| GUI & 调度 | 实际 GUI 心跳、顺序 GPU；双 GPU 重负载并行未获授权，NOT_RUN，不能把 p95 91/64ms、max 311/368ms 声称为无卡顿 |
| 回归 | 236 pytest passed，关键 C++、发布、旧 SDK 工件校验；全 solver 和全平台并未重跑 |
| 审核独立复核 | 0.6R 225 项 checksums + 1623 local-files 全部一致；0.4/0.5/0.6A/0.6A.1 相应登记清单全部一致；本次必须重新核对 |

上述数字是历史事实而非本轮验收阈值。精确路径、版本、密钥、设备变化必须现场记录。如报告与源码或实际工件不一致，先停止并呈报。

## 1.3 P0、P1、明确不做

**P0 必过：**

- C01 基线、Git 提交/tag/指定远端 push + 远端独立核验、环境冻结；C02 源码来源、筛选、更新回退；C03 独立 clean build / 真设备；C04 可预测标准几何与光照；C05 基础 USD PreviewSurface、UV/单位/颜色与必要 shape 校验；C06 CPU/CUDA/OptiX 三模式真实生命周期、成像与量化对比；C07 真实计算与物理来源交接；C09 Worker 合同/资源与负测；C09-GPU 统一 GPU 资源管理评估和最小治理实证；C07-GPU-Interop GPU 数据共享可行性评估及有边界的实证；C10 回归/可复现。
- C07-GPU-Interop 的 P0 要求是现有路径的实测基线、锁定源码/API 审查、最小安全探针以及明确可行/不可行/阻塞结论，不要求实现端到端零拷贝；能够实际消费的共享路径为 P1 扩展。需要同一物理 GPU 同时运行多个重负载或新专有 SDK 授权时遵循 C01 资源/许可门槛，未执行项必须明确。
- MaterialX：C05-MX 必须完成分层定位、独立候选和真实阳性/阴性探针或提供明确阻塞证据；实际 native MaterialX 支持是 P1（若旧沙发最低需求不可由已核验 PreviewSurface/明确 bake 表达，则升级为 blocker，用户决定）。不得把通过 composition 等同于渲染。
- C08 感知：身份、单位、时间与明确能力拒绝是 P0；跨渲染后端精确深度、完整分割、传感器精度的全面收敛为 P1。
- C11 最终决策与移交，必须包含所有 P1 未完成项及 Phase 1 影响。

**P1 有边界评估**：运动模糊、复杂 MaterialX Noise/织物、稳定 instanceId、曲线/毛发完整支持、单独 crease、高级 camera/normal graph、光谱及高级传感器、其他 GPU 平台、OptiX 特有高级功能与性能优化、端到端 GPU shared-buffer/zero-copy（OptiX 基本集成和三模式对比已是 P0）；仅在不阻塞 P0 时进行诊断或最小修复。不得为了通过 P1 大幅改引擎。

**不得开展**：OVRTX、MoonRay 或其他渲染器的并行接入；重写渲染器、全面替换 Hydra、引入另一套 USD 产品 SDK；完整 Material SDK/World SDK、全量 GPU kernel 优化、物理引擎重选、将 Cycles 核心改写为 Quadrants kernel、使 Cycles 依赖 Quadrants 作为计算后端、生产级 GPU zero-copy 或高频直连桥接（允许本阶段限定的互操作研究与最小探针）、正式 GUI Cycles 嵌入、全传感器系统、ROS 2、真实 Strands Harness、OpenHands coding agent、Film、真实商业发布、旧沙发制作。不得引入 Blender/bpy 作为正式渲染或 USD authoring 后端。用户未授权的外部资产/贴图不引入，测试纹理由小型确定性程序生成。

---

# 2. C01 — 前置代码快照、远端 Git 归档、环境写保护与计划审批（P0；先于 C02–C11）

**先保全当前代码，再做任何 Phase 0.6R.1 开发。** 当前用户明确要求在本阶段执行前将现有合法项目代码提交、打标并推送至项目既有 Git 远端。该授权只针对现有基线的正常、非强制、范围已核验的 Git 操作；不授权盲目发布不相关用户文件、私有数据、受限第三方内容、密钥，不授权新建/变更远端、向未经确认的远端发送代码、强制推送、覆盖 tag、提交本阶段新研究代码到基线。若发现授权/归属/目标不明确，先报告并请用户确认；不能先做 Phase 0.6R.1 再补打标。

## 2.1 只读进场审计

1. 确认实际仓库根目录、当前分支、HEAD、worktrees、remote fetch/push URL（输出脱敏）、tracking branch 和现有 tag/refs；使用 `git status --porcelain=v1 --untracked-files=all`、`git diff`、`git diff --cached`、`git log`、`git tag -n`、`git show-ref`、`git fsck` 等核实已提交/未提交/staged/ignored 情况。核验 `integration/opendcc-phase0`、`baseline/pre-0.6R`、`phase-0.6A.1` 及本地与远端实际历史；历史 SHA 是参考，不能盲目 checkout/reset 到旧状态。
2. 按文件列出拟入库的现有项目源码、必要构建脚本、锁、已登记的合法文档/报告和小型交付证据；明确现有合法 tracked 修改和本阶段前新增源码都需审计。独立核对 0.6R 及所有既有 manifests（checksum、bytes、path、链接闭包），复核旧真实插件 ELF/build.json、旧物理源和定制补丁、formal release、SDK、uv env、runtime caches、旧 NumPy/Numba/JIT 缓存等。缺失或不一致必须报告，不直接覆盖。保护基线不能以生成新 hash 接受已污染证据。
3. 排除 `.lab`、build/install/cache/venv、大型原始数据和二进制、凭据、私有环境变量、许可不明第三方工件、与项目无关用户内容。扫描待提交及待推送的历史范围（不仅 HEAD 文件树）的 secrets、文件体积、嵌套 repo、许可证与 LFS 指针；确认已跟踪的历史内容可向该远端发布。如发现任何敏感或不明确文件，停止，提出最小处理方案，不自动改写或清理历史。不得 `git add .`、`git clean`、`git reset --hard`、stash 用户工作、改写 history 或 force push。
4. 建立保护根清单、文件/链接目标/模式/目录清单与关键全量 hash，继承 0.6R 守卫，记录以前用户确认的 0.6A.1 六项缓存例外，不授权新变化。进场、依赖获取后、构建后、回归后、退出逐项比较。所有新 cache、日志、证据写新目录；前置 Git 审计日志先保存到新隔离审计目录，后续作为 0.6R.1 报告索引，不回写历史交付。

## 2.2 实际提交、打标和推送（执行前置，不是只生成命令）

1. 给出简短审计摘要：拟提交显式白名单、排除项、当前分支/HEAD、既有远端/目标 ref、tag 计划、预期变更。若范围明确且已有正确远端，按本 Prompt 已授予的前置归档授权实际执行，不再等待重复确认；若分支/远端/公开性/敏感路径、未归属用户修改、保护规则存在歧义，暂停并请用户决定。只 push 到已核实的 Hitchcock 项目自有/授权远端（通常 origin，以实际配置及项目惯例为准），绝不能 push 到 OpenDCC/Cycles/Genesis/Quadrants 上游；无远端、无权限时不要猜 URL 或自动执行登录/更改可见性。
2. 若 0.6R 交付尚未提交，先用明确文件路径分批 `git add -- <approved-paths>`，复核 staged diff，完成独立 0.6R 提交（保持历史 Limited 状态和 R10 PARTIAL）；其他已授权的阶段前代码按归属单独提交，不把 0.6R.1 新修改混入。若索引有用户既有 staged 内容，不能覆盖或混合提交，需安全保留或待确认；用隔离 worktree 归档时也必须确保所有经白名单核验的当前阶段前源码确实进入所推送的基线 tree，禁止仅从旧 HEAD 建工作树就把现有合法修改遗漏。若实际已归档且无变化，不制造空提交；记录现有 commit。需要保留无关 dirty 工作时，在经核验的干净 worktree 从正确基线操作，不丢弃现有工作。
3. 在实际完成 0.6R 的审计 commit 上创建 annotated tag `phase-0.6R`（实际项目命名惯例如已有同义 tag 则记录），tag message 含 Limited、报告路径、源码/证据锁与日期。若已有同名 tag，使用 `git cat-file -t refs/tags/phase-0.6R` / `git rev-parse phase-0.6R^{commit}` 等核验，不覆盖、不移动、不重打。如果 0.6R 完成 tag 与最新阶段前合法代码 HEAD 不同，则额外建立 annotated `baseline/pre-0.6R.1` 指向本次确切执行基线（若仓规范规定统一前置基线 tag，即使指向同一提交也可建立）。若 tag 与预期 commit 冲突，停下，人工确认而非强制修复。
4. 在 push 前拉取/核验远端 refs（只读 `git ls-remote` 或必要的 fetch），确认待推送分支为正确分支、是允许的 fast-forward 或新建经授权的同名远端分支，远端同名 tag 不冲突。分支已 divergence 或权限受限则 BLOCKED；不自动 rebase/merge/force。明确推送经核验的当前基线 branch/ref 和阶段 tag（以及不同的 `baseline/pre-0.6R.1` 如适用），使用显式 refspec，**不得 `git push --all`、`git push --tags`、`--force` 或推送实验分支**。示意（由真实 remote/branch/tag 展开，非直接复制）：

   ```bash
   git push <verified-project-remote> refs/heads/<baseline-branch>:refs/heads/<baseline-branch> refs/tags/phase-0.6R:refs/tags/phase-0.6R
   # 如基线另有 baseline/pre-0.6R.1，另用显式 refspec 推送该 tag；支持且适合时可使用原子推送。
   ```

5. push 后独立执行针对实际远端的 `git ls-remote <verified-project-remote> refs/heads/<baseline-branch> refs/tags/phase-0.6R 'refs/tags/phase-0.6R^{}'`；另核验 pre-0.6R.1 tag（若使用）。核对远端分支 tip SHA、annotated tag object SHA 与 peeled commit SHA 分别符合本地的准确身份；不得把本地 tag、push 日志或登录成功当远端核验通过。远端已有完全相同 ref 时允许验证后记 ALREADY_SYNCED。若 push 部分完成，准确记录已成功/未成功 refs，不回滚删除远端 ref。缺认证、网络、保护策略、冲突或远端核验失败时，C01 BLOCKED 并报告，**不开始 C02 及后续**。
6. 形成 `pre-phase-git-checkpoint.json`（实际工作区/分支、进场 HEAD、归档提交、各 tag/tag object/peeled commit、脱敏 remote/target refs、已授权提交/排除路径、push rc/时间、ls-remote 验证、剩余 dirty、保护摘要、C01 status）；保存实际命令及输出（脱敏），附可恢复的 `git checkout --detach <verified-tag-or-sha>` / 新 worktree 方法，禁止改写原分支。C01 只有基线提交、本地 tag 与远端一致性实证均完成才通过。

## 2.3 冻结后建候选分支及资源计划

1. 从经远端核验的**确切当前执行基线 commit** 创建独立 `integration/phase-0.6r.1-cycles-source`（按仓命名约定），优先干净隔离 worktree，分别提交 upstream import、integration、compatibility patch、回归和文档。保持历史 tag 与已推送基线不变；基线 push 授权不延伸为新分支 push、merge、正式启用 renderer 或阶段最终验收 tag。后续候选的本地 Git 操作按审批边界执行。
2. 检查机器磁盘、RAM、VRAM、工具链、GPU、当前进程、CUDA driver/runtime、可用 OptiX SDK/实际许可证以及环境变量；规划下载与构建预算。默认 0.6R 上限：新增实验负载磁盘 80GiB、RAM 20GiB、GPU 合计 8GiB，启动至少 120GiB 可用且保留 >=40GiB，编译并发 <=4，GPU 重任务串行。新增 OptiX SDK、授权协议、额外下载安装、大型 JIT/编译、驱动变化、用户桌面/GPU 重负载并行、GPU 超预算等，需明确审批；本 Prompt 不许可为 OptiX 自动升级驱动/全局 SDK。若预算不满足，提出具体缩减/扩容方案而非隐式超限。软监控不等于 OS 硬隔离；取消仅针对本方 job/process group。
3. 开始 C02 前交付 source allowlist、预估体积、构建路径、SDK/OptiX 依赖和获取许可、patch 边界、GPU 实验矩阵/预算、互操作探针范围、清理范围、保护根、验收表。必须确认 2.2 已 PASS，其他需要用户许可的操作先授权；不得为了早开工绕过前置 Git Gate。

---

# 3. C02 — Cycles 源码合并与长期可维护性（P0）

## 3.1 源码范围及身份

正式源代码路径建议 third_party/cycles，按实际仓库习惯放置登记但不要改写 Genesis/Quadrants 记录。优先复用 0.6R 已锁定的 commit，不追 latest。核查上游及镜像一致性、完整 Git object、tag/commit/tree、原仓许可证、AUTHORS、NOTICE/COPYING、嵌套 third_party 许可、子模块及 LFS 指针。网络受限时如本地对象足够直接离线验证，不伪造远端验证结论。

不要把稀疏 checkout 文件目录无说明复制后声称是完整上游。采用可重放的 path allowlist（根构建文件、src、third_party、必要 tools、许可及构建文档），由锁定 Git tree 生成 deterministic filtered tree（或采用完整源码树且有充分体积理由）。记录所有纳入和排除规则、文件 git blob、原 tree 与 filtered tree 的对应、子模块路径、LFS pointer 与内容验证、后续更新流程。

- 排除网站、示例资产、大型 demo、LFS 库二进制、build/install/cache、平台独立打包二进制及不需要的下载工件。不可为减少体积删除必要源码或许可证。
- 创建本地可审计的 filtered upstream commit，记录原 commit 到 filtered commit 的映射及生成命令，优先 git subtree add --squash 或仓库已有等价可升级方式；若采用等价机制，必须证明其可重建和更新。
- import commit 必须保持 pristine，不混入 Hitchcock 补丁。把 CMake、脚本、launch/worker 和 adapter 优先放在 third_party 外，无需改上游则不改。
- 若确有必要修改 hdCycles / Cycles，集中小规模补丁并单独提交，一项明确问题一个 commit；记录 upstream file/function、问题 fixture、补丁前后实际测试、可能上游提交路线和维护成本。
- 不允许嵌套 .git、下载后复制出一个无法追踪的目录、vendor 预构建库取代源码；不重写上游 commit identity。
- 真实检查 git ls-tree、git diff、实际源码文件统计、过滤树摘要；记录 tracked source tree 与 pristine、custom tree 身份。

## 3.2 依赖与分发边界

将 0.6R 的 SDK/依赖库 pin 继承到源集成 lock。官方 lib-linux_x64 预编译库仅存可重新获取的缓存或新隔离目录，不进 Git；逐项 hash 核验实际 LFS 内容，不把 pointer 当库。记录每个依赖的源、版本、构建参数、license/NOTICE 路径、静态/动态参与、编译器 ABI、CPU ISA、平台、再获取/可用条件、是否允许当前本地研究消费、是否已核查分发。

主 Cycles LICENSE 以锁定源码实读为准，不从单一许可证推出整体商用/闭源分发已无风险。保留嵌套源码和静态库的声明。CUDA Toolkit、driver、OptiX SDK 分开登记；OptiX 为 P0，但必须按锁定 Cycles 版本实际核对其 SDK 版本要求、头文件/加载方式、驱动兼容性、组件获取渠道、许可和再分发约束。仅以用户授权的合法方式取得必要 SDK；未经授权不接受协议、不下载不必要专有组件、不分发驱动/SDK/内核；相关 SDK 与专有二进制不得因前置归档进入 Git。输出清晰的未审许可阻塞项；正式商业分发不是本阶段验收前提。

## 3.3 更新、冲突与回退练习

在独立临时 worktree / 临时本地参考 repo 做演练，不能污染正式树：

- 同一锁定上游重新生成 filtered tree，结果可一致验证。
- 验证可重新导入、可重放的 patch queue，记录 import/update 命令。
- 选择一份有限的真实近邻上游 commit（如本地对象已具备且授权）进行 dry-run 或可控测试上游变化 fixture（仅模拟、明确标明非真实升级），演示无冲突更新、同一处上游修改产生的 patch 冲突、可审阅解决/拒绝、回退至原锁定 commit。
- 在临时树检验 rollback 后源码树、补丁、lock、build manifest、测试恢复。不得直接升级工作分支或改锁定正式 USD。
- 更新器需要明确 provenance + diff + 用户批准步骤，不能用自动强制覆盖。以实际证据证明与 OpenDCC、Genesis/Quadrants 等多上游治理可共存。

交付：第三方登记、filter manifest、upstream/filtered/custom tree、独立 import commit、patch ledger、license inventory、更新及回退日志。

---

# 4. C03 — 从已合并的源码隔离构建真实 Cycles Hydra（P0）

## 4.1 运行时和架构

沿用 0.6R Route A：正式 .lab/h/sdk 只读，同版 OpenUSD，Cycles 专用 host/worker 独立进程，不在 OpenDCC/Qt6/Python 主进程加载。构建适配、CMake presets、工具链、plugin discovery、安装 prefix、库查找、缓存归属全部显式化。新路径 .lab/phase06r1.XXXXXXXX（mktemp 独占）；各候选 pristine/custom build 目录分开，源自工作分支确切 Git tree，可只读导出 snapshot 供构建。禁止从旧 .lab/phase06r.rVv6mGQU/build/install 复制或加载 renderer binary，也禁止 pip 混装 USD 管道；允许只读消费经 checksum 的旧依赖/raw input（新实验报告必须标明）。

构建保持 0.6R 相同 USD ABI 和关键版本；C++20 Cycles、对应 host C++17；正确记录 Clang 14 与 GCC12 的实际职责。若已确认 GCC 编译器兼容性问题，优先外层工具链适配，不大规模重写 USD/上游。若需要使用另一套 MaterialX-enabled SDK 仅在独立 candidate，禁止正式 ./sdk 替换、在同一进程混载两套 libusd、跨 ABI 传 C++ 对象。

必须记录：
- repo、upstream commit/tree、filter tree、patch set hash、actual source root、dirty status、CMake arguments/cache、compiler/version/flags、SDK ID/manifest SHA、dependency SHA & library closure、build machine、host SHA/ELF Build ID、renderer SHA/ELF Build ID、plugin manifest SHA、device flags。
- CMake compile_commands 或同等日志证明从 third_party/cycles 对应内容编译 Hydra；readelf/ldd 和真实进程 maps/loader 输出证明实际加载的是新插件、唯一正确 USD/TBB/OpenSubdiv 组合、正确新 OIIO/OCIO 依赖；核验无错误 RPATH、无旧 Cycles、无系统 pxr 或混入旧 SDK。
- 如相同源码和 flags 导致 ELF hash 恰等于历史也允许，但须证明新目录 clean build；若因路径、编译器或构建时戳变化不同，不要求跨路径 byte-identical，重建身份要可解释。
- 标准插件 ID HdCyclesPlugin、自检、CPU / CUDA / OptiX 分别明确请求并核验实际设备和 backend 身份；OptiX 设备路径与 CUDA kernel 路径区别，OptiX denoiser 启用不构成 OptiX 渲染证明。仅渲染图片不是成功证据。

## 4.2 最小重建要求

从 pristine 源完成真实 Hydra build（CPU 基线及当前 CUDA/OptiX 所需构建能力），运行 0.6R 基础 fixture；如原版尚未具备真实 OptiX 支持，保留首次失败证据并在最小外层适配或独立 custom patch 后完成三模式实测。生产候选有 patch 则从 custom 源重新 build，保留两者可比较结果。至少再从空 build/install 目录完整重复关键目标（允许按锁离线复用已验证依赖，不允许复用旧目标或增量编译缓存），验证实际加载与结果一致；若因预算不能完整第二次构建，必须记录为 PARTIAL 并停在 Limited，不声称实现可复现重建。单独核对 CPU/CUDA/OptiX build configuration、arch、内核/管线和 runtime library，尽量同一源码/ABI/依赖配置支持三种设备；若必须独立构建 OptiX variant，保持其余条件可比且登记差异。第二空目录关键重建需覆盖 OptiX 实际插件加载及代表成像；清空任务 cache 的负测不要破坏系统/JIT 旧 cache。

如因构建依赖无法合法取得、工具链解决需变更全项目 SDK，停止并给出替代方案，禁止自动降级至老版 USD/Blender。

---

# 5. C04 — 标准 USD 几何与灯光基础兼容（P0）

本项直接服务下一阶段通用 World SDK 与 Phase 1 旧沙发，不需要全面覆盖所有 USD schema。使用小型、可确定性复现、自构造标准 USD scenes，保留旧 fixture 和失败；新 fixture 先写可计算的 oracle，不按实际输出放宽阈值。相同相机、时刻、单位、材质、光、seed 与 resolution，CPU 首先，CUDA 与 OptiX 分别验证代表场景，Storm 仅作几何/显示对照，不作为物理成像 ground truth。

## 5.1 Native Sphere/Cube 与网格

- 重现 0.6R Sphere 和 Cube prototype 丢失，分别确认普通 UsdGeomSphere/Cube、PointInstancer 中 primitive prototype、mesh prototype；查询 Hydra render index/scene index/sprim/rprim 或上游当前实际路径，核对插件支持类型、UsdImaging adapter 的生成物、sync/create 路径及 extent/transform/primvar。定位根因，而不是仅改 fixture 偷换 Mesh。
- 优先使用上游已有的标准 Hydra tessellation / SceneIndex / 适配实现；若确需补丁，最小修复并提交可上游化 patch。
- 若无法在本阶段低成本原生修复，允许提供**显式、只读来源、可撤销、非破坏性的 render-time mesh compatibility adapter**。生成独立派生渲染 layer/临时 scene index consumer，保留原 prim 路径或明确 original→derived map，继承完整 xform、单位、尺寸、材质、visible/purpose、时间、instancer 关系、映射到源对象；记录 tessellation 参数和版本。原 USD 仍原生几何，不能把 adapter 的结果叫作 Cycles native support；不得隐藏降级、改源 schema 或覆盖 stage。
- 先验验证 cube geometry bounds、sphere radius/silhouette、指定像素正面 depth、变换/旋转/缩放/多层级 parent、单位（metersPerUnit）、右手坐标/upAxis。静态两物体在中心区域必须可见、非空，预期投影/深度指标符合独立解析或射线 oracle（比如足够细分时投影边界误差 <=1px；给出镜头和网格近似误差预算）。源文件 SHA 不变。相同 fixture 各生成 native/adapter/Storm 对照，并报告各自 PASS/FAIL/LIMITED。
- 验证普通 triangle/quad、face winding、flat/hard normals、smooth normals、doubleSided、UV 和至少两个独立 Mesh part；支持范围必须准确，不得仅看到彩色像素就通过所有 geometry。
- PointInstancer 代表 fixture 至少两个实例可见、有正确空间位置；稳定 ID 未支持时必须显式拒绝实例级分割/选择合同，不能给假 ID。基本实例显示若通过显式展开，报告内存与 source identity mapping，限制大场景适用性，不替代真实 native instancing 声称。
- Subdivision：对原 cage 与 refine 同输入逐级验证，指定 level/refine 的真实可见曲面、轮廓/深度差、prim path；验证至少一项 Catmull-Clark 基础行为，不能只通过预烘焙说原生。可接受显式、可追溯 OpenSubdiv bake 路径；单独 crease 和复杂边界另列。曲线若未完整支持，拒绝缺失的能力或使用显式 tube mesh 兼容方案（不可宣称毛发原生）。

P0 验收：最小标准 Mesh、Sphere、Cube、基本实例几何通过**可见且空间正确**的 native 或声明兼容路径；源 Stage 无修改；unsupported 不能悄无声息消失，preflight 提供结构化结果。若无法实现基本几何路径或错误不可检测，C04 FAIL。

## 5.2 UsdLux 光照及归一化

- 重现 0.6R direct、preview-red/blue 黑图和显式 lit.usda 的差异；读取原 authored/effective 属性、schema fallback、光源类型、单位、intensity/exposure、normalize、尺寸/角度、shaping、环境及几何/材质/曝光条件。
- 执行正交控制：同一相机、材质、固定 seed/samples、同一物体，改变单一 normalize、intensity、exposure、light type（DistantLight + 至少一种 area/sphere/disk/rect 视支持而定），记录实际 linear radiance/ROI、响应比及光斑/阴影。根据锁定 USD 规范与 Cycles 实际转换代码推导原因；与独立解析/同后端单变量比值验证。Storm 亮度不作为绝对物理真值。
- 若系上游映射错误，在最小 patch 中修复并用失败→通过证据；若是 fixture authored light 确实物理上不合适，明确 authoring 问题，修正后由用户显式新建 renderer/scene override layer，保留旧输入；若规范存在不同实现或缺省，出明确兼容 profile、参数转换、原值/新值/理由和 opt-in 标记。不允许隐式统一所有 light.normalize=true、不允许自动调曝光/增亮遮掩错误。
- 测试有意无有效灯光的合理暗场，区分 DARK_VALID 或低亮度警告与 LIGHT_COMPATIBILITY_ERROR；不要将所有黑图视为损坏，也不能以 alpha=1 判成像成功。对 fixture 先定义预期应亮/应暗及光源/物体受光条件。
- 私有渲染设置只能放显式 renderer-purpose 层，不改变物理语义、authoritative asset 或其他 renderer 的灯。任何未验证功能必须 preflight 提示。

P0 验收：标准有光场景稳定成像，直射/面积光基础响应可解释；旧 DARK 根因有实证或明确被 profile 拒绝，物理意义不同的作者输入不得被悄悄修改。若只能人工偶然调亮，C04 FAIL。

---

# 6. C05 — 基础材质、颜色、相机与 MaterialX 独立验证

## 6.1 PreviewSurface、UV 与基础颜色（P0）

使用纯程序生成 fixture（可使用程序生成 checker，不下载贴图）。真实测试 USD PreviewSurface 的 diffuseColor、roughness、metallic 基本控制，三组可计算 ROI 或高光变化；至少一组绑定的 UsdPrimvarReader_float2/st（按锁版本实际 token）+ UsdUVTexture 确定性棋盘/色块，验证采样位置、颜色转换、UV orientation、色彩空间 metadata；不支持则明确最小 alternatives（例如顶点色或可追踪程序 bake）及 Phase 1 风险，不得仅凭写入 USD 判通过。

验证输出：
- 线性 color float raw，明确像素布局、alpha、背景、颜色空间、显示变换/曝光和版本；给出可重放的确定性显示转换/输出，不把简易 gamma PNG 称为 ACES 或已色彩管理。
- 绑定材质、未绑定材质的明确默认值、wrong shader/unsupported port 的诊断；不静默降级为灰材质。
- 最小材质测试受光响应和真实图像；高阶 normal graph、透明/玻璃、复杂织物、SSS 若未验证，标记。
- 继承相机 focalLength、aperture、fStop、focusDistance、clipping range，标明 gate units 和统一米、filmback/crop，验证一组 near/far DOF 及无景深对照。
- AOV 保留 Beauty、camera-z、world-normal、primId 代表测试；分别记录 shape、dtype、语义、sentinel、坐标、时间、像素原点、映射表、背景；对 scene-linear color、linear depth、world-normal 做独立解析检查。拒绝不支持的 pass，不生成零图假装通过。

P0：Phase 1 需要最基本的可预测材质、纹理/程序 bake 路线与可查看的渲染产物；对无法支持的语义有明确拒绝和影响。如果基本 shader 失败且无可信显式路径，不进入 0.6B。

## 6.2 MaterialX（C05-MX 分层研究，P0 诊断 / P1 完整支持）

现有 0.6R 的 MaterialX 是 stage composition 在 shader translation 之前 BLOCKED，不得直接得出 Cycles 不支持 MaterialX。分层验证，保留失败日志：

A. SDK / discovery：在独立进程中核查 formal SDK 的实际编译 feature、插件注册、Sdr/Ndr（以锁版本 API 为准）、UsdShade、resolver、默认 library 路径和版本。对 .mtlx file format 或 USD-native material network 的适用入口分别验证。
B. Composition：只读输入 .mtlx/USDA 或等价最小 fixture，证明 stage 打开、payload/reference、source asset、shader identifier/outputs、material terminal、graph ports 和连接正确。负测缺标准库、缺 resolver/文件、错误 shader id，区分组合错误与渲染失败。
C. 独立 MX-enabled candidate：优先使用 0.5 已有且确切同版 SDK/build 作为只读候选输入；重建 Cycles against that candidate 需独立 clean build、明确 runtime pin，绝不可同一进程混用 formal 与 candidate libusd，不能借旧 Storm 成功作为 Cycles 证据；若预算不允许重建，输出具体 blocker 和重建成本，停在诊断结论。
D. 实际 renderer translation：从已证明成功的 USD stage 进入真正 HdCyclesPlugin，检测 material terminal/context、graph 到 Cycles nodes 的实际路径。至少一个 constant red/blue material、一个 roughness control、条件允许一个 noise/procedural graph 与 flat 对照。相同光/seed/相机观察 ROI 实际差异，不以“加载成功”或 fixture 里有 graph 作为成功标准。选择 sourceType/context 必须有实际依据。
E. 如果 native translation 不支持且低成本 patch 不可行，可提出显式 deterministic bake/PreviewSurface approximation，仅在已验证语义范围做 demo；记录来源、单位、分辨率、参数、可重复 Bake ID 及损失，不标成 native MX 或完全等价。原材质 graph 保留，派生渲染层不覆盖资产。
F. 输出四个相互独立状态：MX SDK/discovery、composition、Cycles shader translation、实际图像语义；支持级别按版本/节点/平台列出。未来织物、噪声、物理材质与 MaterialX 的边界必须明确。

本阶段不强制升级正式 SDK 的 MX/Exec 配置；若必须变更，针对升级风险单独 proposal，经用户批准并全回归后才能实施，不能在本阶段默默做。MaterialX 深入产品化安排在后续 Material SDK，旧沙发最低需求无法达到时作为进入 Phase 1 前的独立 Gate。

---

# 7. C06 — CPU / CUDA / OptiX 真实集成、成像、可重复设备生命周期与对比（P0）

0.6R 利用离线 sm86 编译避免 CUDA 冷 JIT 超时，OptiX 因 SDK 缺失未测。现将 OptiX 真正的 Cycles Hydra 渲染接入与三种设备模式对比作为 P0。Cycles 必须继续使用自身原生设备后端；**OptiX 是 Cycles 的一个 NVIDIA 设备路径，不是另接一个产品渲染器，不是让 Quadrants 取代 CUDA/OptiX，不是 OptiX 降噪器选项。** 不引用其他产品的 OptiX benchmark 代替实测。

## 7.1 SDK、构建与真实 backend 身份

- 由锁定 Cycles upstream 源码、CMake/device 枚举及官方 SDK 文档实读确认所需 OptiX SDK 版本、驱动兼容性、NVIDIA RTX 3080 Laptop (sm86) 的实际设备支持、编译 feature/flags、库发现与运行时加载方式。不要猜版本或 CMake flag。记录 SDK 来源、版本、哈希、许可、外部依赖，按 C01 审批获取；不提交 SDK/受限二进制，不全局覆盖 SDK、不升级驱动，除非另行审批。
- 以 C03 的同版 OpenUSD/ABI 和锁定 Cycles source 构建真实支持 CPU/CUDA/OptiX 的 HdCyclesPlugin；若源版本或工具链要求冲突，优先最小外部适配，必要补丁独立提交，不换渲染器、USD SDK 或无证据升级。配置日志、CMake cache/compile commands、实际 plugin/host identity、库加载、运行时探测、device enumeration、GPU/driver UUID/PCI/SM、backend 实际 session/device type 及 native logs 全部登记。
- 必须分别指定 CPU、CUDA、OPTIX（以锁定版本实际 token/API 为准），验证实际路径: CPU 非 GPU；CUDA 实际 CUDA device/kernel；OptiX 实际选择 OptiX device、native runtime/appropriate pipeline 与 render work，不仅是 CUDA context 或加载 libnvoptix/列出可用设备；GPU 利用率仅为辅助证据。优先审计真实代码路径和独立运行日志/必要最小诊断 patch，不能只信请求参数、UI 选项或图片。CUDA 与 OptiX 可以同属一个物理 GPU，必须区分 backend 实际执行。禁用降噪的基础三模式测试必须仍然证明 OptiX 渲染；若额外测 OptiX denoiser，另表，不能充当渲染通过证据。
- 显式设备匹配失败必须返回 UNAVAILABLE_DEVICE / DEVICE_MISMATCH / WRONG_BUILD；请求 CUDA/OptiX 时不得退回 CPU 或另一 GPU backend，不得以 Cycles 独立 CLI/Blender 渲染冒充 Hydra 成像。独立 clean build 及 C03 第二空目录关键重建均需覆盖 OptiX。

## 7.2 CUDA 与 OptiX 生命周期

- CUDA 内核锁包含上游树/patch hash/compiler flags/toolkit/arch/driver/actual cache key；在新独立 cache 目录离线准备 sm86 kernel。禁止复制旧 cubin 并改名；若按精确 provenance/key 有条件复用，另做本轮独立新编验证。OptiX 按锁定源码的实际模块、pipeline、加速结构 setup 及 cache 机制建立准备/运行身份，单独记录可观察编译/初始化、cache 路径和版本；不要将 CUDA cubin 等同于 OptiX pipeline 工件或臆造不可观察的 cache hit。不得清系统 cache、旧物理 cache 或用户目录。
- 对 CPU/CUDA/OptiX 分别测试冷启动、准备/编译（如适用）、首个 warm render、重复 warm、worker 停止与资源回收。独立 job dir 和适当的新 cache；记录首次失败、准备和重试成本，不能把前置编译/加速结构构建开销藏在 warm render 指标里。负测：OptiX SDK/runtime 或驱动条件缺失、wrong requested device、wrong build、missing/incompatible kernel 或 pipeline、arch mismatch、超时、取消、不可用设备、无静默 fallback；以安全可控注入，不卸载驱动、不破坏真实 SDK。
- 对 CUDA/OptiX 使用 C09-GPU 的同一物理 GPU 预算，重负载串行；测量方式、采样频率、NVML/进程级数据可用性、峰值显存估计误差及资源释放时点明确。

## 7.3 CPU / CUDA / OptiX 三模式实测矩阵

以同一个锁定 scene closure、真实 HdCyclesPlugin 世代、相机、灯光、材质、timeCode、分辨率、seed、采样设置、光线路径/反弹设置、曝光、输出 AOV 为基准。禁用不同设备的 adaptive/denoiser 等会破坏可比性的功能，或明确标出不可一致设置并另分组。不以图片像素完全一致作为跨 backend 必要条件；先定 oracle 与合理容差，保留原阈值和统计不确定性。

| 组 | CPU | CUDA | OptiX | 必须核对 |
|---|---|---|---|---|
| 基础确定性场景：标准几何、灯光、PreviewSurface、camera/ID/depth | 实跑 | 实跑 | 实跑 | 可见性、投影、ROI、color/depth/normal/ID、实际 device |
| 代表性复杂场景：自建多 Mesh/实例、细分、程序纹理与 area light，适度 ray-tracing 负载 | 实跑 | 实跑 | 实跑 | mesh/实例/AOV 支持、视觉差异、同参数时间与显存；禁止外部资产 |
| 已核验真实 Genesis SOURCE_PRISTINE 代表时间帧（同一 USD bake receipt） | 实跑 | 实跑 | 实跑 | 轨迹身份/位姿/投影、渲染输出；不能把静态摆拍当物理输入 |
| 冷启动/准备成本及重复 warm（每模式每比较场景至少 3 次 warm 真实 render；预算不足列 PARTIAL） | 实跑 | 实跑 | 实跑 | 独立 job ID、设备身份、计时分段、成功率与峰值资源 |

- 额外保留 0.6R 确定性 base 的 CPU/CUDA 对照建议阈值（RGB MAE <=1e-4、内部 primId 差 0、depth absolute error <=1e-4m）。OptiX 同样先以该阈值及独立 geometry/AOV oracle 试验；若随机采样/后端真实差异导致 color 超阈值，保留原失败并解释、另报告预注册的复杂场景容差，不以事后任意放宽获得 PASS。代表 stochastic fixture 使用受控多个 seed/ROI 或可解释统计，差异可视化、同 backend repeat 与跨 backend 分开。
- 每项报告实际初始/准备/scene sync（可测时）、首次/热态 render、端到端 wall time、失败率、CPU/RAM、采样 peak VRAM、输出质量及运行时身份。报告 medians/min/max；小样本不做夸大统计推断。warm speedup = CPU median / 对应 CUDA 或 OptiX median，同时给 CUDA vs OptiX 比值；另列冷启动开销，不把相同 GPU 上的两种 backend 当作两个显卡。输出 `device-comparison.json`、对比表、原始 buffers/路径、同色彩转换 contact sheet。没有固定性能优势门槛，OptiX 慢于 CUDA 仍可能通过功能 gate，必须如实说明，不能基于硬件宣传预判结果。推荐默认 backend 仅作为 ADR 候选结论。
- OptiX 特有的 denoise、motion blur、特殊材质/曲线、其他硬件/OS、Metal/HIP/oneAPI 完整支持为 P1 或 NOT_RUN，基本 OptiX 实际渲染不得降为 P1。

C06 PASS 需要 CPU、当前 RTX 3080 Laptop sm86 的 CUDA 和 OptiX 三路径的真实且可重复渲染、三模式量化结果及无错误设备被接受；SDK 无法合法取得、OptiX 不可运行、三模式矩阵缺关键项、无独立 device 证据、或无法清晰解释输出正确性，C06 BLOCKED/FAIL/PARTIAL 并停止进入 0.6B 的无条件建议。已通过的 CPU/CUDA 可保留 Limited，不替代 OptiX P0；向用户报告解除阻塞方案。

---

# 8. C07 — 已真实计算的几何、物理状态与上游互操作（P0）

不重复研发仿真算法。本阶段验证 source-integrated renderer 对既有证据的消费，且有限新 smoke 保证构建身份。严禁用手写静态盒子替代 Newton/Genesis trajectory 或 Quadrants result。

1. 复核 0.6A/0.6A.1/0.6R 的原始 trajectory/receipt/build manifests、step/time、geometry schema、runtime ID/source tree 和 bake layer 闭包；绝不可回写原 fixture。把输入复制/引用到新只读输入区域并匹配哈希，记录来源。
2. Newton 与本地 Genesis SOURCE_PRISTINE 的四个实测时间点 0、8、24、48（step/timeCode 实际映射按原合同），使用同一 source closure 与相机/光照 profile，真实渲染；至少 Genesis SOURCE_CUSTOM 的第 8 帧也对照验证。比较源轨迹位姿→USD xform→视图投影与 image AOV，身份保持，建议旧 fixture >=0.6R 的可解释投影误差预算（<=1px，不能将旧约0.464px误报新实测）。源物理 state 与 renderer light overlay 严格分开。
3. 使用旧真实 cloth、softstiffdrag 的多帧顶点/拓扑、材料与 source receipts，在新任务中适量增加近景图像（确保画面有足够像素），验证非空形变、points 对应、topology、bounding box 和时间。不得把小视角只看到不变轮廓当真实变形精度通过。软体求解质量和真实老化/海绵本构仍不认证；此为非阻塞 P1 视觉补证。
4. OpenExec 0.5/0.6R 的 S0/S2，参数修改→真实 baked USD→新 renderer，证明可见尺度变化，核对 122/184px 历史 oracle 与原计算公式。原普通值计算默认，OpenExec 是派生值/依赖求解，不管理时间/仿真状态写入；渲染消费标准 USD，不称直接 OpenExec–Cycles runtime bridge。
5. Quadrants q-exec0/2 与 ordinary 的真实 typed output→Mesh 后渲染，核验源 output、shape/unit/axes/precision、渲染路径；核对 93/139px 历史 oracle，比较 ordinary/exec。当前标准 USD handoff 同样不是 GPU buffer 共享或零拷贝；共享数据路径另按 8.1 可行性研究验证。按已审隔离方法执行必要的真实新 smoke（source-pristine Genesis、Quadrants CUDA，必要时 Newton），记录是否实际重跑、使用的 source/runtime 身份、重新生成的证据差异；不依赖默认环境或既有 writable caches。历史复用和新执行分列，不能冒充全 solver 重跑。
6. 保存每项 scene closure hash、source receipt、runtime source tree、source revision、bake timeCode、actual renderer build/host/driver/kernel、color/depth/ID 统计、独立 oracle、artifact path。视口核验同一 Stage、真实 Timeline/打开更新；既有 Storm 正式 editor 不更改。不能因离散回放通过就称实时同步或 persistent simulation 已产品化。

## 8.1 C07-GPU-Interop — Quadrants → Cycles GPU 数据共享可行性研究（P0 评估；P1 端到端扩展）

目标是判断真实几何/仿真/计算结果能否减少不必要的 GPU→CPU→GPU 搬运，不是在本阶段重新开发渲染器。Genesis/Quadrants 用自己的计算/求解器，Cycles 继续使用自身 CUDA/OptiX 等原生 kernel、shader、加速结构与 renderer device memory；OpenUSD 是权威持久状态，任何 runtime buffer 只承载指定 source revision/time 的派生状态。先兼容现有独立进程和标准 USD 交接，不修改正式 runtime、场景或 SDK。

1. **真实现状与 baseline（P0）**：按锁定版本读 Quadrants device array/typed result 导出、Genesis 实际运行时、Cycles Hydra scene sync/mesh upload/device memory/OptiX acceleration structure 对应源码，绘制从真实 typed vertices/positions/normals/indices → CPU/标准 USD baked layer → Hydra/Cycles scene/device 的数据流，标注可观察的 copy、dtype/shape/stride/layout、CPU/GPU residency、序列化、时间/revision、所有权、临时和持久分界。使用小规模确定性真实 Quadrants CUDA 输出及已验收 USD handoff、真实 Cycles 渲染，记录 payload size、同步/导出/USD 写入及加载/可观测 upload 时延、峰值资源与原始输出 hash；不可观测内部 copy 列 UNKNOWN，不凭推测计数。
2. **候选路径的证据分级（P0）**：对锁定实际 API 检查 (a) 标准 USD/CPU staging（必保留可验证 fallback）；(b) explicit GPU-to-GPU copy / device import（如实际支持）；(c) 单进程同设备上下文的借用 buffer/array interop（只作隔离探针，不能破坏正式进程/ABI 边界）；(d) 独立进程的受控共享机制，例如 CUDA IPC / external memory 与同步，但仅在版本/API/平台实际可用时评估。对 DLPack、CAI 或其他可用机制检查 Quadrants 是否真实导出、谁拥有内存、指针是否只在原 context 生效、Cycles 是否存在可接收外部 buffer 的真实入口；**互操作协议可导出不等于 Hydra/Cycles 能直接消费**，不要把 Python 对象、数值相同、同 GPU、统一虚拟地址或 OptiX 加速结构建立视为零拷贝实证。记录每路径可行/需要 adapter/不支持/未验证、限制与风险、最小原型成本。
3. **最小安全探针（P0）**：在独立小进程/受控新环境使用程序生成的少量顶点/粒子 typed array（优先从真实 Quadrants device result 开始），验证实际 device ID 与 context、数据完整性、consumer readiness、stream/event 或其他明确同步、lease/所有权、producer 完成与释放顺序。在确有合法支持接口且预算允许时做受控 GPU copy 或共享 handle 的 producer/consumer 试验，以真实 kernel 或受控消费者读取并与 CPU oracle 比较；否则保留实际 API 探测与阻塞证据，并用已验证标准 USD/CPU staging 基线完成正确交接。三个层级分别记录 `API_SUPPORTED` / `PROBE_VERIFIED` / `CYCLES_RENDER_CONSUMED`（或 UNSUPPORTED/BLOCKED/NOT_RUN）。非 Cycles 消费者成功只能证明通用互操作，不写成已集成 Cycles。禁止向不同进程直接传指针、裸 GPU pointer 作持久标识或采用未经验证的内存读写；失效 handle/设备不匹配/旧 revision/producer crash 采用安全负测或预检拒绝，不故意访问已释放内存。
4. **进一步实际 renderer 消费（P1）**：只有锁定 Cycles/Hydra 存在清晰且可维护的受支持入口、不会改变核心内核/破坏 ABI、资源预算获准时，才可在候选 worktree 增加小型 adapter 探针，实际 Cycles CUDA 和/或 OptiX 渲染由真实 Quadrants 数据驱动的 Mesh，对照标准 USD 同一几何与源 revision，独立图像/数值 oracle、同步/寿命/复制证据；哪种 backend 通过就仅声明该 backend。若仍有 device copy、renderer packing、BVH/OptiX AS 重建，逐项说明，不以避免一次 CPU staging 就宣称端到端零拷贝。不得引入全新 renderer、改写 Cycles kernel/solver、向正式 GUI 加载额外 runtime、要求生产 SDK 主流程零拷贝。
5. **合同和决策（P0）**：建议可选且 backend-independent 的 Runtime Data Exchange descriptor（source revision/frame/producer build、device/context、opaque handle 或 artifact、dtype/shape/stride/layout、单位与 axes、producer completion、consumer release、ownership/lease、失败/回退、是否 host staging/GPU copy/共享已实测）；正式持久化仍是 USD + 可验证 receipt。所有 fallback 显式。产出 `gpu-data-interop.json`、copy/residency trace、API 源码证据、最小探针日志、真实历史 handoff 对照、ADR（当前应继续 USD/bake，或值得进入后续 GPU bridge 研究；不是必须采用 IPC/零拷贝）。在 0.6B 提供合同边界；更深 Runtime IPC/共享桥接单列后续工作。

C07-GPU-Interop P0 通过条件：完成真实标准 USD/CPU staging 基线、实际接口证据与小规模安全探针（支持的可测路径需实跑，无可用共享入口则须有可复核的实际负探针/阻塞证据），明确可行性结论和 fallback。真正 Cycles GPU shared buffer / zero-copy 实测是 P1；无入口不是强迫改写 Cycles 的理由。不能因候选未实现而声称 GPU 共享已支持，也不能仅输出纸面方案当通过。

---

# 9. C08 — 传感器/渲染交接，精度边界（P0 合同 + P1 校准）

Genesis Camera/Nyx 与 Cycles Hydra 各有不同用途。Genesis 原生 sensor 是感知候选；Cycles DCC renderer 不自动成为可认证的工程传感器。

- 保留 0.6R 原始动态 4 帧、静态 default/noMSAA 的全部证据，证明读取和比较不修改源。P0 必须支持 scene identity（stable source prim/path 映射）、frame/step/source revision、camera 标定、单位/坐标、depth convention、pixel center/origin、AA、背景 sentinel、ID mapping、shape/dtype 和明确质量状态。为无法稳定恢复的 instanceId 提供 UNSUPPORTED 信号，不假定 Prim ID=semantic ID。
- 解析已知 16,441/58,740 depth outliers（>0.02m，最大约0.1013m），分对象和帧，不裁掉 ground 来取得假 PASS。先验证两端是否都为 camera-z 米或 ray distance、相机外内参、裁剪与 axis、像素中心、row flip、MSAA 与 resolve、深度精度、几何代理和时间抽样；用前向平面、离轴平面、倾斜地面、离轴箱子/运动物体构造独立射线解析 oracle。检查 AA 改变后 mask 及边界、内部误差。禁止降低分辨率/随意提高容差/重新 mask 以隐藏错误。记录 default 与 explicit diagnostic mode 的区别。
- 若定位为可维护的 adapter/单位/投影错误，最小修复，固定旧阈值回归并加入真动态测试；若后端内部深度采样差异暂不可消除，明确 PASS 限定/FAIL、输入和不能用于哪些用途。不能通过数学拟合使输出表面接近而损害独立几何正确性。
- 运动模糊、instance ID、分割、软体传感、深度精度、Albedo/Motion Vector/Cryptomatte 等状态各自列出。若运动模糊补测，真实 timeSamples 与 shutter interval 开关、运动方向拖尾证据，禁止后期图像模糊冒充。
- 不建立产品 Sensor SDK，不做高频 GPU sharing。仅给 0.6B typed contract 和 can/cannot 使用边界。

P0 验收：真实来源、时序、数据语义、unsupported capability 明确且可校验；已有误差不得伪造消失。若 P1 深度仍 FAIL，保留 sensor accuracy blocker，不能据此宣称 Physical AI 感知闭环精度通过。

---

# 10. C09 — 独立 Renderer Runtime 与最小能力预检（P0）

延续现有 RenderJob/Artifact 草案，不另造完整 SDK/Registry。组件仅为 render integration lab，接口可在 0.6B 采纳/迁移。建议：
- Provider 从可信 manifest 解析 renderer build ID、host、SDK、plugin、support matrix、device/arch、dependency closure；外部任意 job 不能给自己声明可信 pin。
- 每个 request 包含 job ID、source closure SHA、stage/revision/purpose/variant、source receipt/build/run、camera/time/units、requested device、samples/passes/seed/resolution/deadline、opt-in compatibility profile、expected artifact schema、publish=false。
- Preflight 查询实际 scene graph 与 capability profile，返回 EXACT_NATIVE / EXPLICIT_ADAPTER / UNSUPPORTED / UNVERIFIED 和原因、affected prims 与必要用户确认。严禁未知 shader/shape/passes silently accepted。
- Worker 使用独立进程组、新独占 task dir、实际插件/SDK/设备身份与日志；任务生命周期 QUEUED / PREPARING / RUNNING / SUCCEEDED / FAILED / CANCELLED / DEADLINE_EXCEEDED；明确设备租约、超时、取消、crash、孤儿进程清理。避免覆盖完成 job 或跨 revision 复用。
- Artifact 合同固定 dtype/shape/endianness/颜色/坐标/单位/背景/时间及对应 camera、scene/renderer identity、文件 bytes/SHA。先临时写再原子 finalize；只有验证内容/身份/所需通道后才可接受，complete.json 不等于渲染成功。合理暗场按预期处理；科学数据不使用 gamma PNG 代替原始线性值。
- 继承 0.6R negative fixtures：WRONG_RENDERER、ABI_MISMATCH、UNAVAILABLE_DEVICE、WRONG_BUILD、UNSUPPORTED_PRIM/MATERIAL/PASS、STALE_REVISION、INVALID_ARTIFACT（缺失、坏 hash、shape 错）、CANCELLED、DEADLINE_EXCEEDED、BACKEND_LOST、stage composition、missing dependencies；增加 source snapshot drift、unknown adapter 和 kernel arch mismatch。每项真实运行/独立注入只改变一个要素，记录 rc、错误码与实际无错误产物被接受。
- 正式 OpenDCC 不注册新 renderer、不 import candidate USD，不建正式 GUI panel；通过既有正式 GUI 实测一个独立渲染运行与编辑心跳/Timeline，报告 GUI heartbeat p50/p95/max、操作可响应、GPU 使用预算。GPU-heavy job 默认串行；未获并行授权则重负载并行标 NOT_RUN，不更改旧 R10 结论。按 C09-GPU 实际完成三组件资源治理评估；可选 CPU worker 与 GUI 共存用例。
- 与 runtime manager 保持隔离、可查询可取消；不强制 gRPC/真实 Harness/Agent，使用现有机制与最小 job wrapper，提供日后协议约束。受信任本地执行不等于安全沙箱。

## 10.1 C09-GPU — Genesis / Quadrants / Cycles 共享物理 GPU 的资源管理评估（P0）

Genesis 运行时可能通过 Quadrants 执行计算，需实查依赖、实际 CUDA context、进程及显存归属，不能把 Genesis 与它进程内的 Quadrants 资源重复计数，也不能把独立 Quadrants compute worker 与 Genesis 等同。Cycles CUDA/OptiX 独立 render worker，Storm/GUI 与系统桌面是外部或既有 GPU 使用者。通过统一的资源治理合同协调，而不是统一所有内核后端。

**(A) 实际盘点与观测**：确认物理 GPU UUID/PCI/arch、总/可用 VRAM、driver/runtime、申请逻辑与真实设备；记录 Genesis SOURCE_PRISTINE + 其 Quadrants、独立 Quadrants CUDA job、Cycles CUDA、Cycles OptiX、Storm/GUI 的实际 PID/process tree/context 可观测性及 allocation/caching 行为、warm/cold setup、peak/steady/release VRAM、运行时和资源归还时间。使用 NVML/实际工具的全局和可用 per-process telemetry，标注采样频率、未知 context/granularity、桌面背景和 reserved/cached allocator；同物理设备归一，不加总重叠指标。实测前/运行中/完成/worker 退出后的时间序列，不只出静态 `nvidia-smi` 截图；分别保留 native logs、退出码与场景/设备身份。无权观察项明确限制。

**(B) 最小资源治理 lab（不是产品级新 scheduler）**：在既有 runtime/job 机制上实现或扩展独立实验中的单 GPU resource lease / admission guard，按物理 GPU UUID 统一管理 Genesis、独立 Quadrants、Cycles CUDA 与 OptiX 的请求；资源估计包含 warm context、kernel/OptiX pipeline、scene buffers/acceleration structures、各 runtime persistent cache 与 GUI headroom。默认 GPU heavy 独占，先测单任务估计再准入，不因 CUDA/OptiX 两 mode 名称不同允许重复占用。同一 Genesis job 内的 Quadrants 资源归该 lease，由实际设备证据核对。记录 requested/estimated/observed memory、priority、lease owner、queued/active/released/failed 状态、实际运行 PID、cancel/deadline、拒绝或延期原因；超预算请求 fail-fast/QUEUE，不抢占外部用户进程，不假装 NVML 软件监控能硬限制所有分配；不能用隐式 CPU fallback 掩盖容量问题。

**(C) 实测矩阵**（在 C01 单 GPU 合计预算内、保留用户 GUI/桌面 headroom）：

| 模式 | 必测/范围 | 验证 |
|---|---|---|
| Genesis 本地原版、独立 Quadrants CUDA、Cycles CUDA、Cycles OptiX 分别运行 | P0，真实小任务 | 来自真实 solver/typed compute/render，记录实际 GPU 与 warm/cold/资源时序；不以 mock 替代 |
| Genesis → Quadrants → Cycles CUDA / OptiX 依次真实任务；保持同一资源 broker/lease 记录 | P0 | 标准 USD/receipt 交接、无错误设备、释放或安全复用、下一任务获取前一 lease、峰值/等待/总时延、输出正确 |
| 受控同时提交两个或多个 GPU heavy 请求（实际执行仍串行），模拟/真实保守资源预估超预算、重复租约、worker crash/cancel/timeout | P0 | 排队/拒绝、释放与恢复、守卫防止超限或错误准入；故障注入不刻意驱动 OOM、不杀用户进程；合规小型真实 jobs |
| 正式 GUI/Storm 和一个独立 GPU worker 或 CPU render worker 共存 | P0 使用已获许可的轻量代表用例 | GUI heartbeat、p50/p95/max、交互响应、显存、背景占用；不把 heartbeat 等同于帧率或无卡顿 |
| Genesis/独立 Quadrants 与 Cycles 同时真实 GPU 运算（先小负载，再考虑重负载） | P1，需明确额外并行授权且安全 | 事前预算、同时 operation 的真实日志/时序（不是仅两个进程存在），吞吐、lease、GUI、竞争、资源和数值正确性；无授权 NOT_RUN |

若单任务实际内容就超预算，缩减有可解释意义的 fixture/限制并记录差异，请用户批准追加资源；不得擅自超过 8GiB、全量并行、恶化桌面或旧缓存。驱动 reset、外部进程异常、OOM 等只做安全诊断或可控注入；不主动制造有破坏性的真实故障。

**(D) 决策与交付**：输出 `gpu-resource-inventory.json`、`gpu-lease-trace.json`、`gpu-resource-metrics.json`、device/profile 对比与调度 ADR。明确本机当前可用策略（串行/轻负载受控并发/需独立 GPU）、容量/初始化/缓存的实际限制、0.6B `GpuResourceProvider`/lease/data ownership 合同、将来多 GPU/多 runtime 扩展点。不把资源调度集中等同于内核统一；不因 GPU 共享研究通过而自动改变 renderer/simulation backend。P0 要求真实各组件/设备及串行交接、资源观测、准入/排队/释放负测、明确策略及限制；未授权并行仅 P1 NOT_RUN，不成为通过的假证据。

---

# 11. C10 — 回归、测试与可重现证据（P0）

1. 重跑原 236 pytest（实际数量变更则解释），加本阶段独立 unit/integration tests；若原先有 expected non-zero（例如 MX discovery），按原合同核验，不伪造全 rc0。纳入至少源 identity、filter reproducibility、no fallback、wrong build、基本 geometry、灯光、shader、AOV、artifact、revision、时间与负测。
2. 执行旧关键 native geometry/libigl/OpenSubdiv、18 条 OpenExec binaries、基础材料候选、IPC、统一 USD Core/layer 保存回退、发布包/正式 GUI 等回归；使用旧报告的方法，但只读原产物，复制脚本到新上下文并隔离写路径。原有正式 release 和老 SDK 不 rebuild/overwrite。若未全量重跑 solver suite 或跨平台矩阵，列 NOT_RUN，不将历史测试冒充本轮。新原版/定制版 renderer 实际测试分开。
3. 继承及重跑 0.6R 代表矩阵：base/repeat、direct/lit、preview red/blue、Sphere/Cube、instances、subdiv、curves、UV/Preview controls、near/far、moving/points、blur、AOV、CPU/CUDA/OptiX（C06 强制三模式矩阵）、真实四帧、Exec/Quadrants；有预算则完整矩阵。C07-GPU-Interop 真实数据/安全探针及 C09-GPU 实际租约、资源观测、串行交接与负测也纳入回归。保留本轮 0.6R 全部失败项状态的 before/after，不只汇报修复成功。P0 代表矩阵必须全跑，未跑项明确。对每一项列研究 status 与 ability status。
4. 从原始 buffer/receipt 自行计算 ROI、投影、depth/normal/ID 等，避免测试自证（oracle 不由候选输出推导）。先定门槛和样本再跑，修改错误 oracle 必须保存原失败/理由/独立公式。输出原始数组或 hash/路径及直观 contact sheets；禁止 placeholder、截图合成当 renderer 结果。使用程序自建画像，外部资产须确认。
5. 生成新 checksums.sha256 和 local-files.json（路径、size、SHA、类型）覆盖本阶段登记交付、日志、构建锁、binary、真实输出、scene closure。旧清单禁止改动。保留全部失败/timeout/部分结果及相关尝试，记录每条真实命令、rc、runtime identity。
6. 写出可离线验证和 clean replay README/script；脚本需明确新空目录、锁定依赖、预算、期望 FAIL/PARTIAL 项，不覆盖历史。在第二空目录做关键重建与代表渲染；未完整 replay 则诚实说明只验证的步骤。运行之前核验脚本所有写入都指向新目录。
7. 在结束前重新独立核验 0.4/0.5/0.6A/0.6A.1/0.6R 清单、保护根清单、正式 SDK 与 release、现有 third_party trees/tags/refs；除授权增加的新源码及新提交外变化必须为零。如有漂移，留证停机，不修改清单掩盖。仅清理本阶段创建且明确可删的临时目录，不删历史工件。
8. 检查 git status、diff --stat、git diff --check、git fsck、秘密扫描、tracked size、许可证、路径可移植性；核对 C01 前置远端基线 refs 与记录一致、未移动既有 tag；独立候选分支提交需确切说明用户授权。除 C01 前置归档，不 push 本阶段新分支/提交，不自动合并、不更新正式 renderer registry、不生成或移动最终验收 tag，直至用户复核。

---

# 12. C11 — 决策、Phase 0.6B handoff（P0）

交付一份可操作 ADR，分开三种结论：

1. **源码集成 Adopt/Limited/Defer**：是否以锁定 pristine/custom 源进入仓库，来源、构建、patch/升级成本、许可边界、退回方案。
2. **DCC 渲染能力 Adopt-with-limits / Limited / Defer**：是否满足基本 SDK 及旧沙发所需的 geometry/material/light/camera/time/CPU+CUDA+OptiX 路径；原生与 adapter 区分；当前实测覆盖范围。只有 P0 全部通过才建议用户将单一 Cycles 候选用于下一阶段，不称完整产品和跨平台 release。若采用显式 adapter 满足最小需求，写出各限制与升级任务。
3. **Physical AI 与 sensor 能力**：与 0.6A.1 同一独立 solver/data state 合同；Genesis/Quadrants Limited 首选，Newton/Warp 备选；不因渲染成功自动改变求解器选择或物理精度结论。Genesis sensor 精度与 engineering validation 仍按证据状态，独立于 DCC 成像。

为 0.6B 提供最小 handoff（不得在本阶段提前产品化）：

| 合同 | 必须移交的信息 |
|---|---|
| RendererProvider / RuntimeIdentity | upstream/filtered/custom tree、SDK、CPU/CUDA/OptiX requested vs actual backend、driver/kernel/pipeline、renderer/host/adapter ABI、feature profile、三模式对比与默认模式建议 |
| Capability | 稳定 ID、条件/平台/设备/schema graph 支持与版本、native/adapter/不支持、limits 与错误码；不把 P1 或 mock 当 READY |
| RenderJob / Artifact | request/source closure/revision/time/camera/units/passes、资源/取消、响应/校验、路径/原始数据语义 |
| World SDK 与 USD Core | OpenUSD 唯一权威持久层、renderer 只读、派生 layer/适配回退、资产 ID 与 provenance、低频 publish |
| Compute / OpenExec | typed output、依赖求值、普通计算 fallback 仍显式、标准 USD bake；Cycles 保留自身内核和设备 backend |
| GPU Resource / Device Lease | 共享 GPU UUID、三个组件与 CUDA/OptiX resource identity、预算/admission/lease、排队/取消/释放、实际显存与限制 |
| Runtime Data Exchange | GPU 数据路径证据矩阵、ownership/device/context/revision/sync、显式 CPU staging fallback、可验证复制及指针/handle 生命周期，不将接口可行性称为已完成 Cycles 零拷贝 |
| Simulation & Sensor | physics runtime step/clock/state、bake receipt、sensor calibration/observation/identity、深度误差与 adapter 的质量合同 |
| Phase 1 | 旧沙发几何、程序磨损材质、视觉渲染与刚体物理化的最低能力清单，MaterialX/曲线/纹理/体积/布料缺口及可接受 workaround；不制作沙发 |
| 扩展边界 | 后续 Film/Robotics/Physics/Agent World 应用可消费 Core/SDK，renderer/sensor/solver provider 可替换，不耦合 UI 与 Agent |
| License / Platform | 不可发布依赖、设备/操作系统实测状态、明确技术债与提升优先级 |

同时输出一页 roadmap delta：0.6R → 0.6R.1（本阶段）→ 0.6B World SDK Foundation & Generic Authoring → 0.7–0.9f 既有阶段 → Phase 1 Old Sofa Revisited → 后续 Agent 产品化与平台应用。保留 ROAD_MAP_V0_5 的大方向，不擅自重排全阶段或编号。列 MaterialX 深化、色彩、运动模糊、稳定 instance、sensor depth、OptiX 高级功能/跨平台、GPU 调度与可选共享数据 adapter、license 的计划归属，区分进入 0.6B 的 blocker、Phase 1 blocker、Beta blocker、研究 backlog。尚未验证的完整传感器/传感器工程精度不进入 P0 强制范围。

---

# 13. 验收 Gate 与退出条件

统一输出 machine-readable gates.json 和人类可读报告，research_status / capability_status / native_or_adapter / evidence / blocker / next / scope 单独记录。每个 Gate 以真实命令和工件为证，状态 PASS/FAIL/PARTIAL/BLOCKED/NOT_RUN；不能用总体“通过”掩盖个别 FAIL。

| Gate | P | 验收 |
|---|---|---|
| C01 | P0（先决） | 旧证据一致、环境保护；现有合法代码提交、annotated tag、经核验项目远端 branch/tag 实际 push 或已同步并独立 ls-remote 核验；基线正确后才开独立工作分支 |
| C02 | P0 | third_party/cycles 真正纳入、锁定来源/筛选树、许可证、patch 独立；更新与回退实证 |
| C03 | P0 | 从已纳入源码 clean build + 第二空目录关键重建，实际新 HdCyclesPlugin、ABI 和加载身份；涵盖 CPU/CUDA/OptiX |
| C04 | P0 | 原生或明确 adapter 可正确呈现基础几何/实例、基础灯光可解释，未支持对象不可静默消失 |
| C05 | P0 | 基础 PreviewSurface/纹理可用路径、相机/AOV 与色彩原始数据合同；C05-MX 分层定位真实证据，不将组合等同渲染 |
| C05-MX-Native | P1 | MaterialX 实际 shader translation 与图像控制；失败明确对 Phase 1 的影响 |
| C06 | P0 | CPU、当前 sm86 CUDA 与 OptiX 各自真实身份和实际 Hydra 渲染，独立准备/缓存、三模式同场景量化对比、重复成像、负测无静默 fallback；OptiX denoiser 不等于 OptiX 渲染 |
| C07 | P0 | 两种真实物理轨迹、计算结果标准 USD handoff、真实新 renderer 成像；history vs new 执行可追溯 |
| C07-GPU-Interop | P0（可行性） | 真实标准交接 baseline、锁定源码/API 与 device/context/ownership/sync 审查、最小安全实证探针或有具体证据的不可用路径、明确复制/回退边界与 ADR |
| C07-GPU-Consumer | P1 | Cycles 实际 GPU 共享数据消费的最小 adapter 试验（如有支持入口）；证明实际复制/同步/成像，不宣称未证实零拷贝 |
| C08-Contract | P0 | sensor frame / time / source / depth / ID 语义与不可用条件明确 |
| C08-Accuracy | P1 | 静态/动态 oracle 校准，完整保留原阈值及未达标项 |
| C09 | P0 | 独立 Worker、preflight、negative tests、GUI/资源串行不污染 |
| C09-GPU | P0 | Genesis/Quadrants/Cycles CUDA+OptiX 真实资源观测、统一物理 GPU 预算/lease、真实串行交接、排队/拒绝/取消/释放、可审计调度决策 |
| C09-GPU-Concurrency | P1 | 获额外授权后受控并发实测，GUI/吞吐/资源/正确性；无授权则 NOT_RUN |
| C10 | P0 | 实际回归、新/旧工件校验、可复现关键路径、无未授权工作树变更 |
| C11 | P0 | 三项决策、限制与 0.6B handoff、用户选择点清楚 |

退出规则：
- C01 未完成本地提交/tag 及真实远端 ref 核验，禁止开始 C02–C11。本阶段其余 P0 任一 FAIL/BLOCKED/PARTIAL/NOT_RUN 或必需证据缺失：交付实际状态及最小解除阻塞方案，不自动进入 0.6B；不为通过而放宽标准。OptiX 真实渲染/三模式对照是 P0，不可因 CUDA 已通过而跳过。
- P0 达标而 P1 未达：可以建议 Adopt-with-limits，并由用户批准 0.6B；P1 不自动阻塞，也不升级为已实现。
- 已登记的 Phase 1 material/geometry 最低需求被证明不可满足：列独立 blocker，提出小范围修复或用户决定的显式替代方案；不得无限扩大渲染器专项。
- 可接受 P1 NOT_RUN（如受限多组件 GPU 并行、Cycles 端到端共享 buffer、跨平台/OptiX 高级功能、深度精度全面修复），但必须实报。所有旧证据与正式环境仍保留。
- 用户审查后才可合并 integration branch / 打 phase-0.6R.1 tag / 正式选择 renderer。即便用户采纳，本阶段仍不直接开发 0.6B。

---

# 14. 建议目录与必须交付

实际以仓库现有命名和设计为准，避免重复目录。以下为建议（.lab 保持本地，不能将全量构建工件提交 Git）：

    third_party/cycles/                       # 真上游筛选源码，pristine import + 独立 patch
    <existing third_party metadata>/         # source/filter/patch/dependency/license locks
    experiments/render06r1/
      README.md
      locks/
      source/                                # 可重放 filter/update/rollback scripts
      build/                                 # 外层 CMake/toolchain/host config，CUDA 与 OptiX 可重建配置
      compatibility/                         # 显式 adapter/preflight，非正式 SDK
      gpu/                                  # 独立 resource/lease 与 data interop lab（沿实际目录约定）
      fixtures/                              # deterministic self-generated scenes
      tests/ or tests/test_render06r1.py
      replay.sh
    .lab/phase06r1.XXXXXXXX/                 # 全新独占目录
    docs/architecture/CYCLES_SOURCE_INTEGRATION.md
    docs/architecture/RENDERER_BUILD_AND_RUNTIME_IDENTITY.md
    docs/architecture/RENDER_BACKEND_COMPATIBILITY_MATRIX_0_6R_1.md
    docs/architecture/RENDER_JOB_AND_ARTIFACT_CONTRACT_0_6R_1.md
    docs/architecture/RENDER_SIMULATION_INTEROP_0_6R_1.md
    docs/decisions/phase06r1-cycles-source-integration.md
    docs/learning_notes/phase-0-6r-1-rendering.md
    reports/PHASE_0_6R_1_REPORT.md
    reports/phase-0-6r-1/
      gates.json
      pre-phase-git-checkpoint.json
      device-comparison.json
      gpu-resource-inventory.json
      gpu-lease-trace.json
      gpu-resource-metrics.json
      gpu-data-interop.json
      source-lock.json
      filter-manifest.json
      patch-ledger.json
      dependency-license-inventory.json
      build-identity.json
      trace.json
      analysis.json
      checksums.sha256
      local-files.json
      delivery
      protection/
      update-rollback/
      build/
      regression/
      renders/                               # 小图及 manifest，原始大数据按 local-files 登记

不得覆盖 0.6R 已冻结文档。需要新版本的合同时创建版本化文件或在本阶段报告中给出 delta；是否更新正式文档索引以用户授权和审查为准。

**最终报告** 至少包括：

1. 一页结论和总 Gate 表，清楚区分源码治理、真实渲染、sensor 研究结果。
2. 执行前 Git 归档结果（commit、tag object/peeled commit、远端 branch/tag ref 与独立核验、推送状态）、当前 Git 状态、候选分支、变更清单、上游映射、回退命令、尚未合并/推送项。
3. 版本、依赖、source/build/runtime 实际身份、编译失败/解决、重建证据、CPU/CUDA/OptiX 实际渲染及三模式对比（图像质量、设备、耗时/显存、冷/热状态、失败与成本）；OptiX SDK/许可与分发边界。
4. 原问题→根因→修复/adapter→独立前后对照→残余限制，no silent mitigation。
5. 0.6R vs 0.6R.1 能力矩阵、实际图片/动态/几何数值、MX 分层、物理和 sensor 对照；完整失败及 NOT_RUN 清单。
6. 资源开销、真实测试及退出码、旧环境和工件 hash 复核、license/跨平台边界。
7. Genesis/Quadrants/Cycles 统一 GPU 资源管理实测、调度策略、lease/资源边界和并行未测项；Quadrants–Cycles GPU 数据共享路径、实际探针、哪些复制可减少、实际 Cycles 消费是否验证、限制与 ADR。
8. 对 0.6B 的适配建议和 Phase 1 风险，以及下一次用户需批准的决策。只有本阶段证据充分才建议选定 Cycles；不能用研究 pass 等同正式产品支持。

执行顺序：先完成 C01 中现有代码的归档提交、打标、远端推送独立核验与隔离分支安排，再开展 C02–C11。结束时向用户提交报告、三模式设备对比、GPU 资源与互操作实证、兼容性矩阵、ADR、完整交付索引与复现入口。除已获明确授权的前置基线归档外，新成果仅在获相应授权的候选本地 Git 范围内保留。等待用户审核，不自动 merge/push 新阶段成果或执行下一阶段。
