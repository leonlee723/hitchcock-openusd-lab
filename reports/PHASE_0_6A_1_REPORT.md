# Phase 0.6A.1 · Genesis World 与 Quadrants 源码集成

**源码已合入研发分支，运行时评估仍为 Limited。** 用户批准后，`integration/opendcc-phase0` 通过双父提交 `30663d40421544fa5e55001f892226e2c14ec07b` 合入 `phase-0.6a1-source-integration`。直接从仓库根访问以下源码，无需切换工作树。

| 已合入目录 | Git 跟踪文件 | 当前只读诊断补丁 |
|---|---:|---|
| [Quadrants](../third_party/quadrants/) | 1,349 | [export_lang.cpp](../third_party/quadrants/quadrants/python/export_lang.cpp) · `hitchcock_build_marker()` |
| [Genesis World](../third_party/genesis-world/) | 424 | [scene.py](../third_party/genesis-world/genesis/engine/scene.py) · `Scene.hitchcock_step_count()` |

合并的第一父提交是冻结基线 `802acab`，第二父提交是实验交付 `b9c0fbd`。合并提交与第二父提交的 Git tree 相同。两次 Subtree 导入和两次定制提交均保留，演练分支的合成变更没有纳入。正式运行依赖和 solver 选择不变。下列性能和物理数据来自合并前的同一份源码，合并复验单独记录。

**实验结论。** 两个本地 wheel 已在独立环境真实执行。三套环境、两种设备、同一组输入的 10 个刚体工况，两个源码版本相对官方对照的状态数组最大差均为 0。编译和装载证据支持继续评估本地原版。不要据此切换正式 solver、承诺性能等价或批准商业发布。

**保护偏差。** 官方 Rasterizer 的 Numba 生成了旧环境内的缓存写入。phase-0.6A 交付及登记对象的哈希未变。旧目录完全只读这一要求没有满足，详细范围见下。本次合并未改变这项历史记录。未推送，未启动 0.6R 或 0.6B。

阅读入口为 [实验命令](../experiments/physical06a1/README.md)、[补丁目录](../experiments/physical06a1/PATCH_CATALOG.md)、[决策](../docs/decisions/phase06a1-physical-source-integration.md)、[架构](../docs/architecture/PHYSICAL_AI_SOURCE_INTEGRATION.md)、[身份合同](../docs/architecture/PHYSICAL_BACKEND_BUILD_AND_RUNTIME_IDENTITY.md) 和 [失败与学习记录](../docs/learning_notes/phase-0-6a-1-source-integration.md)。证据目录为 [phase-0-6a-1](phase-0-6a-1/)，其内部路径以下直接写相对名称。

### 合并后复验

在研发分支运行 `bash environments/core.sh python -B -m pytest -q -p no:cacheprovider -ra tests`，**222 项通过**，包含原项目 202 项和本期 20 项。已核对两棵物理源码树、10 个原生依赖、三个既有 SDK Subtree、历史交付及 1,676 个本地证据文件。详见[复验记录](phase-0-6a-1/regression/merge.log)。本次没有重编 wheel 或重复 GPU 性能实验，6 项 PASS、3 项 PARTIAL 的阶段裁决维持不变。

当前版 `delivery` 和 `checksums.sha256` 覆盖更新后的文档及合并复验记录。原交付清单保存在 `b9c0fbd`。历史 `inputs.sha256`、`entry`、`post` 和 `regression/history.sh` 记录合并前状态，其中第三方目录说明的输入摘要对应 `phase-0.6A:third_party/README.md`。当前检验步骤见[重放手册](../experiments/physical06a1/README.md)。

## 基线与版本

合并前的构建与试验使用 `.lab/physical061/candidate` 独立 worktree，分支 `phase-0.6a1-source-integration`。`.lab/physical06a1` 是同一实验目录的本机别名。获批后 integration/opendcc-phase0 由 1e58d86 前进到 802acabfd19e3e77734f7910ed9e389a0cd3db95，仅提交原 402 条白名单，tree b6fee2fb7401c95c4a1c69339a981ffaabb384ab，本地 annotated tag phase-0.6A 对象 95452192616c5db5f799b462b9285902d0c21afd。phase-0.5 及既有 refs 保留。entry、dirty、post、refs、freeze、resource-plan.json 和 inputs.sha256 是原项目根视角。第三方源码由独立 Git tree 管理，交付清单不重复收录。

| 组件 | 官方仓库、锁定 tag 与 commit | 原始 tree → 过滤 tree | filtered split · squash 合并 | 定制提交 · 定制 tree |
|---|---|---|---|---|
| Quadrants | [v1.6.0](https://github.com/Genesis-Embodied-AI/quadrants/tree/fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc) · fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc | d5c1cdf976f8161ccd73494cd8f17dbdd8353740 → d8e70db689ececc0f3c6b375d3f649a29f956ae8 | 23fb923092da854d05938be480aba39d721a2b2f · 8d57bc5 | 50d198e · 3793db8d6c4d7ac07726f2ad382d18baf0091709 |
| Genesis World | [v1.7.0](https://github.com/Genesis-Embodied-AI/genesis-world/tree/1b0fa6340ec76f0b711b880cb9fc2cf4925807a6) · 1b0fa6340ec76f0b711b880cb9fc2cf4925807a6 | 11056c2280fdec0df1ff86f09ea7eb2ee492fd8f → ddeac3b5e3f459f3dd3b53b7a5610ce5f8ab2e93 | 0175f1841b1d8d16bc2664bc02a614119a351875 · 1816ff6 | c2fb93f · 1e6126864a0d06ed0226f51d1443e54c5bf94a3a |

分别保留 1349/1456 与 424/1066 个路径，逐项原因、mode、OID 在 locks 下。10 个原生子依赖独立 gitlink 与选中 tree，见 source-inventory.json 及 native.trees。未下载运行素材。35787a9 记录锁与构建入口，8de43bc 加入运行器、校验与交接。fresh worktree 恢复 base-restore 与 restore，验证日志见 update-rehearsal。原有三个 Python subtree 与 OpenDCC 既有验证路径保留。

## 从构建到实装

Ubuntu 22.04 x86_64、i7-11800H、RTX 3080 Laptop sm86，CPython 3.12.16，uv 0.13.15，CMake 3.31.10，Ninja 1.13.2，最多 4 路编译，GPU 串行。Quadrants 用 clang++ 22.1.8、libstdc++、C++17、Release -O2、LLVM 静态组件、nanobind、LLD，CPU 和 CUDA runtime bitcode，关闭 Vulkan、Metal、AMDGPU。QD_WITH_CUDA_TOOLKIT=OFF 与 QD_WITH_CUDA=ON 并存，实际走驱动 JIT。现场 LLVM 与官方显示的 22.1.0 有差别。编译参数、安装记录、WHEEL、METADATA 摘要、Requires-Dist、RECORD、native 与 .bc 文件清单见 build-manifests、build-logs 及本地索引。编译失败、外层 143 与续建见学习记录。Q1 全量 17m19.59s，Q2 增量 1m12.65s。未验证跨机位级重现。

| 环境 | build_id 前缀 | Q / G wheel SHA-256 前缀 | 实装 .so SHA-256 前缀 | 原生提交前缀 |
|---|---|---|---|---|
| WHEEL_REF | 99cae47ef06b | 8e52b935f061 / 76a6d377c671 | 44f54ea3cb89 | fbf1db63 |
| SOURCE_PRISTINE | 5e45ce7c589e | a1941142a99c / 86a934afaf41 | a4cf4858fa5d | aada5c77 |
| SOURCE_CUSTOM | 167766152415 | e8bf249ef6ff / be33c1d2d164 | 8cebd86da448 | 83b1b0cb |
| UPDATE | ccab6b6704c9 | 513ec4729d1d / 264a659120d2 | 见运行清单 | 257b7cb8 |

本地 wheel 逐文件校验，依赖按 90 + 2 分装，离线 --no-index、--no-deps、--require-hashes，uv check 92 包。官方对照复用经核对的实装环境，官方归档摘要来自冻结锁与 PyPI 元数据，没有重新下载官方 wheel。上游版本号在三个环境都相同。原生 ELF、SONAME、Build ID、ldd 和实装 RECORD 在 runtime-manifests。readelf 对部分第三方 notes 发出 gap 警告，日志保留。只有定制和更新版返回 `hitchcock-qd-diagnostic-v1`，Genesis 新 API 在重置前实际返回 480 或 960，原版和官方检查接口不存在。现场运行通过 -IB、独立 cwd、受控 PATH 及进程 maps 复核。首次 preflight 中位数按每环境 21 个主任务统计约 273 / 240 / 249 ms。

Torch 2.8.0+cu128 复用旧依赖，未重新安装系统 CUDA。实际加载驱动 libcuda.so.580.196.07，九组目标库从 /usr/local/cuda-12.8 解析，包括 cudart 12.8.90、NVRTC 12.8.93。另有 Torch 环境的非 Toolkit 依赖，不声称整个 PyTorch 仅依赖系统库。Z3 是本地链接的运行依赖，已独立校验。每套主任务最大 RSS 约 2142 / 2149 / 2151 MiB，nvidia-smi 采样的 worker 显存峰值各 471 MiB。采样可能错过短峰值，编译 time 的单进程 RSS 不能代表并发总和。

## 实测矩阵

[完整结果](phase-0-6a-1/comparison/summary.json) 和 comparison/measure.log 覆盖 63/63 次子进程。每环境 6 次点集、4 次桥接、10 次刚体、1 次相机。上游用例、预跑、GUI、负例、重试及恢复均不计入这 63 次。正式测试前归档 screening 缓存，按 build/device 创建 HOME，保持 GPU 串行、固定 4 线程、seed 6081、FP32 和旧 limits。A/B 原始复建仅 B.json closure 键序有差异，使用冻结字节和同一 revision。初始官方与本地并发编译期间的试跑只用于功能检查。

点集为 Z 轴 +90°、平移 (0.25, -0.125, 0.5) 米及半径，对照 double。三个进程各 12 次每规模，首轮轮换顺序。表格单位为微秒，显示热 launch+sync 的 p50 / p95。独立记录分配连同上传、提交、同步、回读与打包；未将一次 API 内的分配与上传拆成虚构的两项。设备各自最大绝对误差 2.80843e-7 和 2.45251e-7，三套一致。

| 环境 | CPU 100 | CPU 1 万 | CPU 100 万 | CUDA 100 | CUDA 1 万 | CUDA 100 万 |
|---|---:|---:|---:|---:|---:|---:|
| 官方 | 28.2 / 139.5 | 45.3 / 147.8 | 1922.9 / 2921.4 | 33.7 / 154.0 | 25.5 / 124.4 | 108.3 / 291.8 |
| 原版 | 25.8 / 139.7 | 51.0 / 153.9 | 2047.0 / 2976.3 | 33.0 / 197.5 | 31.2 / 144.2 | 104.3 / 272.2 |
| 定制 | 29.3 / 141.4 | 47.4 / 154.7 | 1929.4 / 3054.7 | 33.7 / 161.7 | 39.5 / 143.0 | 102.4 / 259.9 |

三点首次 launch+sync 在 CPU 约 76 / 74 / 80 ms，CUDA 约 126 / 169 / 146 ms。相同 HOME 新进程再调用约 20–24 ms 与 9–12 ms。缓存文件和时间变化支持复用可能性，未对每个 kernel 的磁盘命中做跟踪。启动、编译和采样均受时钟、桌面和存储波动影响。

| 刚体运行 | 官方 | 原版 | 定制 |
|---|---:|---:|---:|
| CPU 240 Hz A 构建 / 步进观察，秒 | 46.53 / 1.28 | 45.56 / 1.15 | 44.03 / 1.09 |
| CUDA 240 Hz A 构建 / 步进观察，秒 | 68.97 / 2.43 | 72.04 / 2.35 | 69.58 / 2.42 |
| CPU 480 Hz A 构建 / 步进观察，秒 | 7.81 / 2.01 | 7.71 / 1.97 | 7.87 / 1.94 |

每环境 9 个施力工况各过 F01–04，另有 1 个 Genesis coast，所有状态有限、重置有效。12 N 持续 0.1 秒，两物体 2/6 kg 的响应约 0.6/0.2 m/s，24 或 48 步停推，首次接触约 0.52083 秒。A/B 以及普通和 Exec 等价性通过 F06，CPU/CUDA A 最大分量差约 4.41 微米。CUDA 240 Hz 最大穿透 19.9213 mm，CPU 480 Hz 为 13.5696 mm，仍只适用于当前受控盒体。宽度 2 → 3 m 后，质量保持 2 kg，x 边界 [-2.7,-0.7] → [-3.2,-0.2] m，惯量 Iyy 约 0.8333 → 1.6667 kg·m²，无关变更不改变轨迹。

0.5 的独立 graph、plain、time、reopen 真进程按回调增量验证。每环境 24 份 typed 输出均重新解包核对，普通与 Exec 各生成碰撞模型。桥接值由独立 SDK 消费，碰撞宽度来自原 typed 输入。没有共享设备缓冲、C++ 直接回调或缓存零成本的结论。每个 job 保存 states.npy、session、接触、action、maps、退出码与实际解释器。

相机标靶 160×90，三套 RGB、depth/ID 归档相同，中心和偏轴均 2.5000024 m，背景约 20 m，ID 1/0。原数值门槛通过。额外严格逐像素边缘对齐 **FAIL**，147/14400 像素不一致，三者均复现。不能用这个标靶证明动态、多传感器或与离线渲染器的对齐。

独立 SDK 每个环境从 gs4 的 481 个状态每 10 步取样，生成 49 个双物体 pose，复核每个四元数、平移、线速度、角速度、时间和源闭包。三个新 motion.usda 同摘要 19c0233bb0eda0946fe3756c3b2ee480eeae2e2871774e71f6844567d2a8c54d，usdchecker 9/9。原生 Studio 实际加载 NVIDIA hdStorm，检查 [0](phase-0-6a-1/comparison/viewport/f0.png)、[8](phase-0-6a-1/comparison/viewport/f8.png)、[24](phase-0-6a-1/comparison/viewport/f24.png)、[48](phase-0-6a-1/comparison/viewport/f48.png) 帧，悬空、下落到落地稳定可见。仅定制版做 GUI 回放，未做成片验收。

## 更新演练、恢复与范围

两条真实历史更新均在隔离工作树执行。Genesis 的 e3d79d0143ec8c9727832ba2f3b26b53dfff4886 → 锁定版实际变化 3 个文件，rehearse-drill2 的 d3bcb20 保留接口。Quadrants 的 9cc776610609a5cdea8a1f2f49b9568c03f482f0 → 锁定版实际变化 22 个文件，rehearse-realqd 的 978469e 自动合并 export_lang.cpp，保留原生标记。过滤父树和发布树分别建立有祖先关系的 split，合入后逐树核对，结果与 G1/Q1 源码一致。已完成的是历史版本前进，未来新 release 的兼容性 NOT_RUN。

rehearse-drill 第一次未产生计划的冲突，保留并停下。rehearse-drill2 另有两组 SYNTHETIC 变更，每组件一次无冲突文档、一次真实 Git 同区冲突。冲突停止、检查、记录批准摘要、人工保留两边意图后提交 fdb2010、15786b3。最终相对于定制树只增加两个演练文件和两行注释。G2 重打包，Q2 在已独立编译的 Q1 临时副本上增量重新编译 export_lang.cpp 和重新链接，独立保存 513ec4729d1d… wheel。UPDATE 的两端实际运行均观察到原生提交 257b7cb8 和诊断值。详情见 update-rehearsal 下的真实日志、冲突、审批摘要、retained.diff 与补丁。归档日志的项目路径可缩写为 $ROOT。

14 个真实子进程拒绝错误源或破损工件，1 次独占锁冲突。故意把官方环境当本地、定制当原版、清单对换、错误 SHA、ABI、功能、设备、解释器、缓存、路径注入、Genesis 实装清单不符、截断原生文件、缺失 .bc 或 NumPy 元数据，均未得到成功凭证。对 ABI 和功能用构造的不相容预期输入验证，未切换操作系统驱动。仅在一次性 ROLLBACK 副本中临时移动或损坏文件并复原。另有 6 次在真实快照的内存副本上拒绝缺帧、过期、步号错误、未完成、姿态与 SHA 不符。见 negative-tests。

原项目 recheck 20/20 命令符合预期，包含原项目 202 passed，discovery 的预期退出码为 2，非全零。覆盖 0.5 compute、0.4 几何与材质、0.3 GUI/IPC 与 0.2 native/release，实看选择、移动、材质红蓝与 flat 对照。候选新增 20 项单独执行。上游真实测试体每版本 Quadrants 三项 × CPU/CUDA、Genesis test_all_fixed 一项 CPU，三环境合计 21/21，选中调用 0 skip、0 xfail、0 fail。仅取每环境一组终态，通过/补跑不重复计数，不等价于上游完整 pytest。相机走独立探针。原版持续负载下 CPU 和 CUDA 各收 12 条 IPC 回复，有心跳、NOT_OWNER 和 REVISION_CONFLICT；实看预览、发布、回滚与冲突。只终止本期进程组，两个 worker 退出 -15，未发验证凭证，两个新进程恢复核算通过。未测崩溃租约接管或故意 OOM。

## 历史保护例外与复验

0.4、0.5、0.6A 的 delivery 依次 111、110、402，哈希条目 110、109、401，本地摘要及字节 105、595、784，另有 14 份 handoff，全量重验。旧原始数据、SDK/release、源码、输入锁、旧 tags 和用户工作区的 90 项状态已核对。未读取无关用户文件内容做额外审计，路径状态和 mtime 覆盖剩余用户改动。

**S01 / S09 保护偏差**。第一次官方相机和正式矩阵官方相机在旧环境 genesis/ext/pyrender/__pycache__ 下新增 4 个 .nbc，Numba 原子替换 2 个 .nbi 索引。它们不在冻结清单，见 regression/cache-incident.sha256。-B 只控制 Python 字节码，独立 HOME 不能覆盖 Numba 的源码旁缓存。没有旧索引的可信备份，未猜测性重写、未清除或伪报还原。两次运行的原始证据保留。此后显式设置 NUMBA_CACHE_DIR，并把 NUMBA_CACHE_LOCATOR_CLASSES 限定为 UserProvidedCacheLocator。冻结资产、仓库和 SDK 检查通过不能抵消本项偏差。未来正式对照应做只读挂载或完全复制环境，先验写保护是解除保留项的条件。


## 性能复查与回退裁决

CUDA 万点首轮两种源码版 p50 均超过官方的 1.2 倍复查线。因此追加三环境六种排列、每排列每环境一进程、每规模 12 次，合计 18 个新 CUDA 进程。数据见 comparison/repeat-cuda.json。

| 追加 CUDA · p50 / p95 µs | 100 | 1 万 | 100 万 |
|---|---:|---:|---:|
| 官方 | 27.96 / 136.43 | 31.21 / 111.68 | 98.15 / 274.69 |
| 原版 | 29.98 / 132.82 | 29.41 / 120.35 | 97.84 / 263.14 |
| 定制 | 27.98 / 144.40 | 26.68 / 126.72 | 105.89 / 318.54 |

各轮进程中位数相对官方的配对比值再取中位数，原版三个规模为 0.977、1.026、0.999；定制为 0.985、0.861、1.049。两种统计口径不同。万点变慢未持续复现，定制百万点 p95 仍较高。没有实验证明全面等价或必然更快。采用本地候选前应对目标生产负载做长时间尾延迟预算。

回退从复验的 pristine tree、依赖锁及 A1Q0/G0 文件恢复到独立 ROLLBACK，重新安装并检查，归档旧缓存后重新实跑。更新与回退各 2 个 kernel + 2 个 solve，8/8 均有 verified 与 rc=0。更新原生库 5ee014e98995… 保留两处补丁；回退原生库 a4cf4858fa5d… 恢复且 marker 为空。与各自基线相比 4 个求解工况全列最大差 0，点集摘要相同。长时间等待的外层 shell 退出 143，已单独保留 recovery-wrapper.rc。子步骤的退出码和 8 份凭证重新检查，另跑 check_recovery.py，结果在 update-rehearsal/recover-comparison.json。recovery.rc 是后续凭证复核状态，不能当作外层退出码。


## Gate 裁决与交接

[九项明细](phase-0-6a-1/gates) 按研究结果计 **6 PASS、3 PARTIAL**。S02–06、S08 通过所列实验范围，S01、S07、S09 因旧缓存写入或附加传感限制保留。主线已证实受控本地编译、来源拒绝、实际运行、维护与回退。旧环境严格保护是未关闭的 P0 例外，不能签发无保留通过或正式替换授权。对未跑的能力不计入成功分母。

| 路线 | 本期结论 | 后续责任 |
|---|---|---|
| 主线 | PARTIAL / Limited，核心物理、来源及 USD 小闭环通过，旧目录保护有偏差 | 环境维护者提供只读挂载或一次性完整副本，评审是否接受已发生的旧缓存偏差。物理负责人进一步确认生产场景误差和性能预算。源码合入已获批并完成，正式 solver 仍待后续决策。 |
| OpenExec | 文件 worker 组合 PASS，整体 Limited。C++ 直接调用 BLOCKED | 维护者保留 0.5 活值路线，直接回调、C-API 与共享 buffer 延期。 |
| Cycles | NOT_RUN，RTX 同样未运行 | 渲染负责人在获准的 0.6R 用本次快照与独立 Stage 对齐，检查动态可见性和深度，不能以 Storm 替代。 |
| 运行时 | 正式 Provider/Registry NOT_RUN | 获准后 0.6B 再验证只读来源、任务租约、进程故障和事务发布，当前不得标 product READY。 |

直接导入非米制惯量、布料、软体、关节、IMU、ray、Nyx、复杂控制、跨平台和商业授权仍是缺口。实验没有重写求解器、JIT 或恢复 C-API。保留所有临时 worktree、失败日志和构建环境供本机复查。原始文件在原项目的 .lab/physical061，Git 中只收小型证据与索引；本次无外部资产新增、无发布与推送。

4ea2a0c 收入复测与专用缓存修复。delivery 以当前研发仓库根为准，包含清单自身及 checksums.sha256；后者只排除自身。local-files.json 按原项目根定位本地大型产物及运行证据，实际运行日志中的绝对路径不作为重建输入。

修复后的独立相机复跑 3/3，指定缓存下各有 13 份 jit_render .nbc，RGB 和深度/ID 归档与本轮正式结果摘要一致。复跑前后对旧目录 108174 条路径比较大小与 mtime，变化 0 项。退出时检查旧目录中晚于入场时间的文件清单，仍只有此前六个缓存文件，相关摘要未再变化。详情见 regression/isolated-camera.json。新目录总占用约 46 GiB，local-files.json 索引 1676 项、2338479865 字节，是证据子集，不含完整环境和所有中间物。汇集脚本首次缺少 json 导入，保留 collection-first.log，49373ca 修复后重新汇集。报告副本的 .conflict 用 JSON 逐行保留 Git 空白及换行，拼接解码得到原始批准摘要；其余展示日志可裁剪行尾空白，完整原日志留在本机。
