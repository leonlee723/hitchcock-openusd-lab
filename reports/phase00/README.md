# Phase 00 · 审计与执行提案

> 本文为实施前审计快照。最新状态见 [00.1–00.3 实施记录](bootstrap.md)。

2026-12-17，Asia/Shanghai，v0.2。已完整阅读根目录九份指导文件。初始 master 无提交，九份文件均未跟踪，无既有阶段报告。原文 SHA-256 见 [本机记录](audit.log)。未提交、未改根文件。另见 [上游记录](upstream.log)、[命令和学习笔记](../../docs/learning_notes/phase00-environment.md)、[DC-00 设计](dc00.md)、[执行计划](plan.md)。

**本轮边界**　已完成本机可见环境盘点、公开构建元数据初核及基线设计。Phase 00 总体 PARTIAL。主线程序、Storm、RTX、R-CYC、R-EXEC、DC-00 冻结与运行均 NOT_RUN。未安装软件、下载资产、接受许可、调用推理服务或上传本地代码。

## 本机观测

| 项 | 结果与限制 |
|---|---|
| 系统 | Ubuntu 22.04.5 LTS，Linux 6.8.0-149-generic，x86_64，glibc 2.35，X11 :0 |
| CPU 与容量 | i7-11800H，8 核 16 线程，进程可见 16，内存 62 GiB、当时可用 37 GiB，交换区 127 GiB，仓库与 /tmp 同盘、可用 285 GiB。构建峰值未知 |
| 显卡 | Intel UHD + RTX 3080 Laptop，16384 MiB，计算能力 8.6，驱动 580.196.07。默认 GLX 为 Mesa Intel 4.6，PRIME 为 NVIDIA 4.6。Vulkan loader 和 NVIDIA ICD 清单存在，未发现 vulkaninfo，Vulkan 设备实测 NOT_RUN |
| CUDA 与 OptiX | nvidia-smi 显示 13.0，默认 nvcc 12.8.93，另有 13.0.88。libnvoptix.so.1 可见，抽查未见 optix.h。GPU 计算与渲染 NOT_RUN |
| Python | pyenv CPython 3.12.12，cpython-312-x86_64-linux-gnu，Python.h 和 libpython3.12.so 存在。系统 Python 3.10.12。uv 0.13.15，未激活 venv/conda |
| 构建 | GCC/G++ 12.3.0，CMake 3.22.1，GDB 12.1，Git 2.34.1，pkg-config 0.29.2。PATH 未找到 Ninja、clang。GL/EGL/X11 开发包可见，TBB 运行库可见，未确认开发头文件 |
| 创作入口 | VS Code 1.136.1，PATH 中 codex-cli 0.40.0。不能据此推断本次会话的实际模型 ID、推理档位、token 或预算，这些实验字段暂为 null |
| 媒体 | FFmpeg/ffprobe 4.4.2，列出 libx264、libx265、H.264/HEVC NVENC、AAC 等，编码 NOT_RUN |
| 当前 Python 与命令 | 未发现 pxr、ovrtx、ovstage、warp 模块，pytest、types-usd、NumPy、SciPy、trimesh、PySide、PyOpenGL、MaterialX 等无对应查询记录。PATH 未见 usdcat、usdview、usdchecker、usdrecord、cycles。PYTHONPATH 和 PXR_PLUGINPATH_NAME 未设置，LD_LIBRARY_PATH 有尾部空项，启动时显式重建 |

抽查限当前解释器、PATH、包数据库、动态库缓存和部分安装前缀。/opt/containerd 无访问权，未提权。未遍历其他私有环境。以上缺项不能推断全机不存在。未运行 pytest、构建、API 探针或场景验证。

## 版本候选及已知差距

| 对象 | 公开依据与决策 | 本机功能 |
|---|---|---|
| OpenUSD、Storm、OpenExec | [v26.11.1](https://github.com/PixarAnimationStudios/OpenUSD/releases/tag/v26.11.1) 对应 96c1989167d2aaab5bd34627f32a321a6b79866b。建议用这一补丁版本细化 26.11 候选。[根 CMake](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/CMakeLists.txt) 要求 ≥3.27，系统版本不足。按[构建选项](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/cmake/defaults/Options.cmake)核对 Python、Imaging、USD Imaging、usdview 和 Exec 的最终启用值 | NOT_RUN |
| Cycles Hydra | [21981b16bd43ffe5012c689155d9c470d7ab811c 构建说明](https://github.com/blender/cycles/blob/21981b16bd43ffe5012c689155d9c470d7ab811c/BUILDING.md) 要求 USD ≥25.11。候选满足版本下限，ABI、依赖和插件加载待测 | NOT_RUN |
| RTX | [ovrtx 0.7.0.1794596436](https://pypi.org/project/ovrtx/0.7.0.1794596436/) 与 [ovstage 0.4.0.1794520352](https://pypi.org/project/ovstage/0.4.0.1794520352/) 均对应 GitHub 预发布。后者有 manylinux_2_35 x86_64 wheel，前者经 [NVIDIA 包源](https://github.com/NVIDIA-Omniverse/ovrtx/tree/v0.7.0) 获取二进制。需核对配对、[驱动矩阵](https://github.com/NVIDIA-Omniverse/ovrtx/blob/v0.7.0/docs/driver_requirements.rst)、许可和实际设备 | NOT_RUN |

上游核查限版本、构建与平台信息。未查资产答案、领域示例、存根或 Skills。完整许可审查 NOT_REVIEWED。确认后再写入根台账并锁定可复现环境。
