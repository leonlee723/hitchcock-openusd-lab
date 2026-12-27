# 审核边界

- 主线仅 Linux、协作写者、受信任本地合成目录、平级 USDA 和静态箱体。文件票据不防恶意同用户。dirty 或未知禁止刷新，实际试验每次重开。没有跨平台、断电恢复、产品并发或商用分发结论。
- Cycles 沿用 [旧结论](../PHASE_0_6R_1_CLOSEOUT_REPORT.md)。原生 MaterialX、sRGB、默认 metric depth 和 motion blur 仍 FAIL。0.8 先做颜色 oracle，再验证原生图。0.9c 处理默认深度、运动和通用场景。instanceId 不能作稳定身份。设备间直接共享、GPU 重负载并发 NOT_RUN。旧探针见 [复验](../../experiments/render06r1_closeout/README.md)。
- Genesis 和 Quadrants 保持 LIMITED。无新场景动力学、控制、传感或 GPU 任务抢占证明。OpenExec 仅隔离纯值对照，正式 SDK 未启用。0.9d–f 再验。
- [后续接口](../../docs/decisions/phase06b-world-sdk.md)。建议先审核当前分支与合成审批边界，再独立 Closeout。未进入 0.7。
