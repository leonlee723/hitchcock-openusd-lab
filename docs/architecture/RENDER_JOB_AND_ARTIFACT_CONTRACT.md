# RenderJob 与 Artifact 候选合同

适用于受信任本地队列。示例为 [请求](../../reports/phase-0-6r/renders/base/request.json) 和 [完成标记](../../reports/phase-0-6r/renders/base/complete.json)。worker.py 运行真实宿主，consume.py 复核结果，trace.py 将历史和物理来源关联到每个 job。路径检查、独立环境和独占锁不提供安全沙箱。

1. 后端用 plugin id、SDK manifest、ELF SHA、host SHA、device 和驱动组合定位。CPU 是显式选项。CUDA 仅请求可见索引 0，还要核对实际 device、编译内核、进程显存、路径追踪日志与 maps。请求 GPU 时禁止静默退回 CPU。
2. 请求保存任务目录名、源路径与闭包摘要、variant、revision、run、build、receipt、step/timeCode、camera、分辨率、samples、passes 和 deadline。静态无 solver。物理 motion 按 step=10×timeCode。变形和计算使用各自输出 manifest。最初 q 请求只带 typed.json，trace.json 另查 bridge、worker 和本地原版摘要，新脚本已把文件加入闭包。请求由本机可信调度器产生。跨进程接受任意外部请求前必须从独立可信目录获取预期 pin。
3. owner 为每次启动的独立进程组。stdout、stderr、time、process.json 保留全部尝试，180 秒渲染、600 秒物理。只有新建独占目录；写完临时清单原子改名。complete.json 表示缓冲写完。消费还需匹配请求、backend、所有文件字节、通道形状和亮度，三个 DARK 结果不得作为通过的成像。publish 恒 false。
4. color 为底行起始、连续小端 FP32 RGBA，无去噪，未加载 OCIO，显示曝光 0，预览上翻后裁剪到 [0,1] 再取 1/2.2 次幂。颜色无已验证显示配置、独立 alpha 预乘证明或 EXR 元数据，不用于调色交付。depth 为 FP32 camera-z 米，背景约 1e10，normal 为世界 XYZ FP32，primId 与 instanceId 为 int32，背景 -1。几何内部按四周各排除 2 像素取样。实例索引不能当稳定对象 ID。
5. 工作者返回 WRONG_RENDERER、ABI_MISMATCH、UNAVAILABLE_DEVICE、WRONG_BUILD、UNSUPPORTED_PASS、STALE_REVISION、INVALID_ARTIFACT、CANCELLED、DEADLINE_EXCEEDED 或 BACKEND_LOST。当前无插件和 stage 组合错误需结合原生 rc 5/3 细分。负测以相同原始输入改变单一字段或杀死本任务组，输出目录不可复用。未来需加入资源租约、断线重接、任务所有权、种子可读回、GPU 时间和独立色彩配置版本。
6. 0.6B 可将上述数据作为 SDK 普通值类型。Capability Registry 只记可用性及版本，Provider 选择隔离 runtime 和 renderer，Backend 报实际能力，Artifact 记录 URI、schema、SHA、字节和消费者。GUI、Agent 和 Film 类型不进入核心。当前未实现产品注册、gRPC 或发布。
