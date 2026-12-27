# Geometry CPU 研发运行时

世界协议仍为 v3。五项 world 请求经 stdio 到 dcc-worker。ordinary.cpu 在本地发现 22 项 derive，libigl、Far 和 RTC 使用独立的单次原生任务。受管写入沿用两个限定操作和原来的审批、revision、closure、CAS 与 receipt。仅仅安装任务不会取得发布权限。

## 身份与依赖

- runtime_manifest.yaml 的 schema 仍为 2。新增固定 native_job，要求 requires_usd=false。与 configs/runtimes.toml 中的 Managed Python 环境分开。旧表无此项时不能执行原生任务。重复键、未知 native_job 和非固定路径均拒绝。
- 研发根的客户端 Python 3.12.12 从经过验证的 .lab/h/runtime 加载 NumPy 1.26.4。SDK 隔离进程使用 3.12.16、cpython-312-x86_64-linux-gnu、usd-v26.11.1-ec284aa60e6c60ce。纯计算无需 pxr、Qt、bpy。SDK 的真实插件与 TBB 检查仍由 unified worker 执行。
- 正式输入锁为 runtimes/geometry-native.lock.json。共享 Git 主目录提供只读依赖归档、许可和 libigl 2.5 / Eigen 3.4 头文件。本树提供 SDK、Embree、编译工具和源。每次准备检查头文件路径与内容树哈希、编译器、链接工具、SDK、ABI 和 NumPy。小目标以 Release、EIGEN_MPL2_ONLY、无 build RPATH 构建。仅支持已有 Jammy x86_64 缓存布局。
- 历史 native/lock.json 的路径只用于查找历史 SHA。新构建必须得到相同 ELF。每树 .lab/geometry-runtime/v1/identity.json 记录锁、注册、ABI、NumPy、ELF 与库的摘要。每次执行前重算，进程只搜索专用 lib 下三个指向本树的已核链接。返回后比对进程映射中的真实路径。原生单次限 30 秒，输入输出各小于 32 MiB。
- world.identity 的 code 和 source 覆盖 Python、原生源、锁、启动器及正式登记。路径、PID 和计时用于本地诊断，不进入跨树稳定摘要。源码变更会使旧授权失效，只为新合成项目重新签发。受管 profile 的 apply 在编辑之前校验安装。历史单据按其原树保留。
- 本机可信源码、系统加载器与只读依赖是前提。进程分离无法防御有权并发改写 checkout 的本机攻击者。未验证可分发安装包、其他发行版、GPU 或常驻服务。

[操作指南](../sdk/GEOMETRY_SDK_RUNTIME_GUIDE_0_7.md)
