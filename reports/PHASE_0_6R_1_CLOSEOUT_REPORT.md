# Phase 0.6R.1 Closeout · 2026-12-27

**源码 Adopt，限本地研究及后续研发。DCC Adopt with Limits，Physical AI 与传感器 Limited。** OpenUSD 仍是唯一权威持久场景。正式视口为 Storm，Cycles 仅允许明确请求的研究任务。未接入默认 UI、注册表或发布包。未启动 0.6B。

## 冻结边界

| Gate | 冻结报告时 | 实证与适用范围 |
|---|---|---|
| CL01 | PASS | [进场](phase-0-6r-1-closeout/entry.md)和[保护](phase-0-6r-1-closeout/protection-before-after.json)，原用户文件单列 |
| CL02 | PASS | [七个目录](phase-0-6r-1-closeout/source-registry-verification.json)，不改权威锁 |
| CL03 | PASS | [固定能力](phase-0-6r-1-closeout/capability-profile.json)，29 项检查包括拒绝用例 |
| CL04 | PASS | [合并审计](phase-0-6r-1-closeout/merge-review.json)，保留导入历史，11 项增量 |
| CL05 | PASS | [命令及结果](phase-0-6r-1-closeout/regression.json)，合并树实测 236 + 31 + 29，历史回读 48 + 12，新渲染 3 + 1 |
| CL06 | NOT_RUN | 冻结后才执行快进、主线复核、标签、推送。最终状态以本机独立回执为准 |

本机证据根为 `.lab/phase06r1-closeout.Ggorw7Ac`。收尾提交仅追加本报告与 reports/phase-0-6r-1-closeout 内的证据。其后生成的 `git-exit/remote-receipt.json` 记录最终提交、相对合并树的差分、推送返回码、标签对象及远端剥离目标。只有该回执确认 CL06 PASS 才完成归档。不得在被标记的提交上补写回执。

主线 integration/opendcc-phase0 起点 8d1b780，原候选 c3b7f54。派生分支 integration/phase-0.6r.1-closeout 的登记 1c659e2、合同 74a3a08、文档 81a24ab 经普通双亲合并进入 integration/phase-0.6r.1-merge-review。被测提交为 **61fb47a4bab99bb79716bbf0beb1de587a9ea2ce**。保留源导入 0b7cc9c、上游 7c48cb71、过滤提交 f0c7505 和 pristine tree a49d75fa71bb6098167a43b95c487e88ab2b0c2a。1,010 个 blob，共 9,738,219 字节，无本地上游补丁。26 个空白警告来自原版，非上游变更检查通过。既有模拟更新、冲突处理与回退仅适用于演练，未来真实升级 NOT_RUN。[统一入口](../third_party/SOURCE_REGISTRY.json)和[治理规则](../docs/architecture/THIRD_PARTY_SOURCE_GOVERNANCE_0_6R_1.md)保留逐文件声明和发行限制。

## 本次复核与新运行

- 对照 Git mode 和 blob、工作树 SHA、路径与大小。候选 1,169 个交付含校验文件自身，1,168 条摘要及 4,928 项本地工件一致。五期历史共 1,021 条摘要和 4,783 项本地登记，另验 14 项交接。旧保护范围的 25,385 个关键文件和 329,442 项历史库存分别比较，存在重叠，不累加。原 Numba 缓存例外按既有状态保留。未修改旧 manifest，SDK、release、运行时和旧第三方目录保持不变。
- 原 17 项研究评估保留 13 个 P0 PASS、2 个 P1 能力 FAIL 和 2 个 P1 NOT_RUN。[重新读取原始输出](phase-0-6r-1-closeout/raw-review.json)核对请求、来源、时间、米制单位、ELF、内核、设备日志和 maps。48 份中只有 36 份 ACCEPTED_BUFFER，另 12 份用于诊断原生缺失。各次与场景 CPU 首帧对比，最大 RGB MAE 4.379e-6、轴向深度最大差 1.622e-5 m、primId 差异 0，符合原 1e-4 阈值。第二构建与对应设备首帧 12/12，RGB MAE 最大约 2.80e-9，深度与 ID 差异 0。第一版复核脚本误把半开包围框当闭区间，按冻结 results.py 的 max+1 修正，未改 oracle 或阈值。
- 原测试首轮 220 通过、3 失败、13 跳过。隔离检出缺旧 USD 前缀、构建目录与运行库，并使用原根解释器。补齐只读构建路径、复制 venv，按隔离位置替换临时 CMakeCache 中的前缀，第二轮 235 通过。native-stress 检测到 extra 符号链接解析至原前缀，改为复制其 40 MiB 库后 240 次循环通过。完整第三轮 **236 passed in 69.23s**，无跳过。三轮命令、rc 和时长均在 regression.json，原日志按本地索引保留。未改测试代码和正式运行环境。
- OpenUSD 26.11.1、ABI 1、TBB 2021.12。正式发布包执行 IPC、Python 创建、C++ 修改和重开、authoring 五轮。正式 Studio 实际加载 hdStorm.so，Newton 0/8/24/48 时刻均可见，未加载候选。几何、层、材料、7 组 Exec 二进制测试按原合同返回，正式 MX discovery 预期 rc 2。**OpenExec** 另测 18 份计算输出逐字节一致。4 份 Quadrants CUDA 历史计算结果按独立公式验证并重新 bake，USD 字节一致。检查 Newton 与 Genesis SOURCE_PRISTINE 四帧、SOURCE_CUSTOM 第 8 帧的交接与回执。未重跑物理解算器全套，未证明 Hydra 直接求值或实时共享。
- 旧重建为分步恢复。本轮复用第二前缀已核验的 host、插件与内核，未编译或下载，未下调 120 GiB 门槛。首组小图与独立材料检查的时段有交叠，未据此评价性能。材料与 Studio 退出后重新单独串行执行并采用以下记录。CPU、CUDA 和 OptiX 路径均核对实际设备与插件，OptiX 额外检查 PTX 模块加载、创建、BVH 和驱动库。观察到桌面音频连接警告，未影响画面与退出码。

| [本期独立实测](phase-0-6r-1-closeout/device-smoke.json) | 端到端秒 | GPU 采样 MiB | 相对同设备历史 RGB MAE |
|---|---:|---:|---:|
| CPU adapt | 0.361 | — | 0 |
| CUDA adapt | 0.645 | 1106 | 2.09e-9 以下 |
| OptiX adapt | 2.471 | 606 | 2.07e-9 以下 |
| CPU Genesis 第 8 帧 | 0.321 | — | 0 |

320×180、8 samples、seed 0。本轮四组 depth 和 primId 差异均为 0，球体 3,504 像素，原型 702 像素。已查看预览。采样值并非显存硬上限，单次启动时间不能推断生产吞吐。仅 Linux、RTX 3080 Laptop sm86、CUDA 12.8、已授权本机 OptiX 9.0。跨平台 NOT_RUN，正式发行 NOT_REVIEWED。

![按行依次为 CPU、CUDA、OptiX 和物理帧](phase-0-6r-1-closeout/review.png)

## 限制与移交

MaterialX 原生红蓝灰片相同、sRGB 与 raw 同图、运动模糊开关同图。默认动态深度在 58,740 个内部样本中超 2 cm 的有 16,441 个，地面占 16,284，最大 101.26 mm。单采样同掩码超差 0，最大约 0.461 mm，仅属诊断。原生球及原型缺失须显式派生 Mesh，实例 ID 不可用。GPU 重负载并发、Cycles 外部显存消费与 CUDA IPC 未测，DLPack 仅到 PyTorch。此前 GUI 心跳 p95 约 1775/1310 ms，不能承诺流畅。

[分项能力](../docs/architecture/RENDER_CAPABILITY_ACCEPTANCE_0_6R_1.md)与[移交 ADR](../docs/decisions/phase06r1-closeout.md)给出 0.6B 接口边界、Phase 1 材质小样门槛、Beta 前调度及延迟事项。参见[复现入口](../experiments/render06r1_closeout/README.md)、[增量清单](phase-0-6r-1-closeout/delivery)、[现场索引](phase-0-6r-1-closeout/local-files.json)和[旧候选报告](PHASE_0_6R_1_REPORT.md)。回看原基线可用 `git worktree add --detach ../review-pre-06r1 baseline/pre-0.6R.1`。撤销共享合并需另审第一父节点和后续报告依赖，不自动改写历史。
