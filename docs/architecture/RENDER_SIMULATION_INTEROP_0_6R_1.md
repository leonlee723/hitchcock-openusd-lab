# 渲染与仿真交接 · 0.6R.1

## 持久可信路径

1. 0.5 的标准参数与 OpenExec 结果按 revision 和版本匹配。独立 Quadrants CUDA 以 4×3 个小端 float32 为输入，计算四个 xy z r 元组，每条 16 字节，共 64 字节。显式同步后导出到主机。见 jobs/q1/bridge-cuda-warm.json、jobs/q2 及 rebake/trace.json。重新从本次 payload 写入四个 USDA，逐字节对照后才使用同内容的权威副本。
2. 重建公式为 (0.25−y, x−0.125, z+0.5, length(p))，前三项构成米制 Y-up 点列，索引由程序固定。USD 只保存持久结果和稳定路径，宿主按相机、时刻和变体读场景。实际 rigid USD 来自旧审核轨迹，dynamic3 新模拟作为独立字节与 sensor 对照。Newton 本轮未重跑求解器。
3. Cycles src/hydra/mesh.cpp 读取 points，要求 VtVec3fArray 并 std::copy_n 到 ATTR_STD_POSITION。随后 scene/geometry.cpp 和 device/cuda/device_impl.cpp 执行打包与上传，OptiX 路径由 device/optix/device_impl.cpp 构建加速结构。CPU staging 已证实。内部上传次数、每帧单项耗时不可直接分离，记 UNKNOWN。绝不以渲染总时间代替上传时间。

## 临时路径及租约

Quadrants 的 python/quadrants/lang/_ndarray.py 与 quadrants/python/dlpack_funcs.cpp 可导出 DLPack。独立进程创建 4096×3 f32，按元素 stride (3,1)。qd.sync 后导出一次性 capsule，PyTorch 在同卡消费并与整数序列比较。两个 view 的地址仅在进程内比较。cuCtxGetCurrent 和 cuDeviceGetUuid_v2 验证上下文和物理设备。CUDA event 包围 clone，写入共享张量后同步，再由 Quadrants 读回。别名值变成 99，独立副本仍为 7。销毁消费端引用并同步后再销毁生产端。计时包含首次调用，单样本不用于估计吞吐。详见 [探针](../../reports/phase-0-6r-1/gpu-data-interop.json)。

拟议描述符包括 revision、frame、producer build、GPU UUID、上下文作用域、有效租约、类型、shape/stride、单位轴系、ready 与 release。持久记录只存 Artifact 和哈希。跨进程不能传裸指针。CUDA IPC 还需受支持的可导出 allocation、进程间事件、崩溃回收和明确的 Hydra 消费入口。当前无此入口。拒绝过期、跨设备、跨进程和未完成的临时引用，显式回到有 receipt 的 USD。

## 资源

同一 GPU UUID 只允许一项受管重任务。单卡候选固定 device 0，文件锁覆盖整个任务，Genesis 内部 Quadrants 按同一进程组归账。最多请求 8192 MiB，保留额外 2048 MiB 余量。使用 nvidia-smi 轮询进程，短暂峰值可能漏采。协作锁只约束本实验，不控制桌面和第三方进程。崩溃后查真实 PID、GPU 客户和锁，确认无存活工作后才重试；dynamic2 缺尾事件保留。取消只终止作业进程组。没有硬显存分区、跨设备调度或并发重负载结论。
