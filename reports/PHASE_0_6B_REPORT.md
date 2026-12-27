# Phase 0.6B · World SDK Foundation

**REVIEW_READY，待审核的本地候选。** 主线 B01–B10 在合成工作区和本机正式 SDK 范围内通过。普通计算、审查发布及真实重开可复验。Cycles 只验证旧范围，OpenExec 仅做独立对照。没有执行合并、打标签、推送或 0.7。

[各门命令、证据与后续](phase-0-6b/gates.json) · [原始运行索引](phase-0-6b/local-artifacts-manifest.json) · [测试结果](phase-0-6b/test-results.json) · [复验入口](../docs/sdk/WORLD_SDK_TESTING_GUIDE_0_6B.md)

## 来源与判断边界

原分支 integration/opendcc-phase0 和远端一致，phase-0.6R.1 注释对象 d81333e 解引用为 3ce67d8。独立分支 feature/phase-0.6b-world-sdk。运行源码 18586f1，双轮重放脚本 1dc9bbe，独立验证和文档 e91be0a。最后归档仅追加报告和澄清 pixels 含义。完整提交号见 [摘要](phase-0-6b/summary.json)，最终提交与 diff 在归档后写入本机证据根 exit-receipt.json，避免自引用。

本机证据根位于原项目 .lab/phase06b.ohtXLSHa，候选目录为其下 worktree。原设置和两份未跟踪附件的字节、Git 状态、原有 refs 均保留。[保护记录](phase-0-6b/baseline-and-protection.json) 含入口快照、CL06 回执摘要、25,385 项关键文件校验、329,442 项库存及元数据复核。早期 Numba 缓存例外维持旧结论。v1/v2 两个分派文件的旧输入摘要用 0.3 和 0.5 标签检验，未改写历史清单。统一上游登记七项复核，无依赖、第三方或 ABI 变更。

[身份与后端](phase-0-6b/build-runtime-identity.json) 记录正式 usd-v26.11.1-ec284aa60e6c60ce、Python 3.12.16、TBB 2021.12、实际 Host、启动器、库和设备。协议 v3 由 Gateway 在原有 JSON-RPC 路径分派。[迁移](phase-0-6b/migration-summary.json) 覆盖 97/97，交叉校验 61 个 gap。旧项 USD 全部 NOT_RUN，未创建别名。新增 5 项 ordinary.cpu 均 LIMITED，READY 0，未开放 Agent。详见 [API](../docs/sdk/WORLD_SDK_API_REFERENCE_0_6B.md) 和 [架构](../docs/architecture/WORLD_CORE_0_6B.md)。

## 两组实测

[详细数值、层摘要与 PID](phase-0-6b/cases-and-evidence.json)。按行是标准 rack、标准 container、缩放 rack、缩放 container。按列是首次发布、改变尺寸、回退。图为真实抓帧缩略图。红色基座、相机和两目标中心保持不变。箱体同色同尺寸，物性按独立证据写入。

![OpenDCC Storm 视口](phase-0-6b/viewports.png)

|场景与比例|修订 1 左/右 px|修订 2 左/右 px|修订 3 左/右 px|
|---|---|---|---|
|Rack 1|229/229|322/323|229/229|
|Container 1|227/228|321/321|227/228|
|Rack 0.85|194/195|274/274|194/195|
|Container 0.85|193/193|273/273|193/193|

Rack 的 /Assembly/Rack 下为 Beam、Rail，Y 向上、米、24。Container 的 /Item/Container 下为 Body、Lid，Z 向上、厘米、30，无默认 Prim，保留 dark 变体。两者组合本地引用、覆盖和时间样本。局部宽度 1.1→1.55→1.1 m，第二轮 0.935→1.3175→0.935 m。投影检查正面宽高及透视轮廓，误差小于 5 px。12 个独立 dcc_base.bin 进程，4 组首尾 PNG 摘要完全相同。独立 USD 重读确认法向、尺寸、中心、源层、闭包、旧标签和惯量。

在 run.m1nt1s6_ 与 run.n5yc48et 各查 trace.jsonl 的 24 次调用。每轮有 4 次规划、4 次审查、4 次合法发布、2 次过期重放拒绝、2 次回退和 8 次检查。projects/{rack,container}/current.json 的 history 记录每个 root 与依赖，按记录读相对文件。每个场景的 -before、-after、-rollback 目录有原图和 viewport.json。原始质量 2 kg 来自 original.usda，另一个未知→测试审批 3 kg→未知。未从形状推断质量。V0/V1 做静态检查，V2/V3 NOT_RUN。试验还覆盖竞争、票据与闭包改变、ABA、越界、锁失效及切换前后退出 91/92。合成审批不能用于真实项目，原子替换无断电持久性承诺。

## 回归与问题记录

入口 sanity 33 通过，原测试集合 236。归档统计只取每套最终运行，原始 236、渲染合同 31、收尾合同 29、World 22、运行时 15，均收集并通过，失败和跳过均为 0。共 333 项次，不累计探索性复跑或宣称用例互斥。新增代码通过限定 Ruff 检查。基线两文件原有 F401、PLW1510、PLC0206 保留，诊断逐项相同。

探索阶段各一次失败。viewtest 暴露层速率默认值，mini2 缺响应身份，replay1 代理遮挡，finalB 将侧面纳入正面。依次明确输入速率、补响应、隐藏碰撞代理、分开亮面与全轮廓检查。两组都按原容差重放。另有 lint 告警和隔离 HOME 找不到工具，显式路径与基线对照结果见 static2 和 diagnostics-HEAD。保留命令、退出码及 stderr。

Cycles BX2 在既有 adapt 三设备与 Genesis 帧 8 CPU 共四次，最大 RGB MAE 2.13e-9 以下，深度和 ID 与参考差为零，publish=false。这不证明测量准确或新场景可用。[运行合同](../docs/architecture/WORLD_RUNTIME_CONTRACT_0_6B.md) 实读历史 Genesis、Cycles，动作只校验。OpenExec BX1 比对 18 个输出逐字节一致，取 1 m 通过同一审批发布，未加载到正式 SDK。

两次完整重放 66.87 与 70.61 秒。Linux RTX 3080 Laptop GPU 串行，板卡采样峰值 1,281 MiB，最低空闲 15,103 MiB。计时命令最高 RSS 582,200 KiB，无全进程树持续内存计量。目录约 2.1 GiB，余量约 98 GiB。未改系统或下载资产。

[遗留与决策](phase-0-6b/limitations-and-next-steps.md) · [提交范围](phase-0-6b/delivery-manifest.json) · [校验和](phase-0-6b/tracked-checksums.sha256)。先审核受控写边界、证据及旧能力限制，另行 Closeout，之后再决定启动 0.7。
