# Linux OpenUSD SDK

当前配置 ID 为 `usd-v26.11.1-ec284aa60e6c60ce`。见[兼容组](NATIVE_RUNTIME_MODERNIZATION.md)和[实测结果](../../reports/PHASE_0_2_REPORT.md)。

[原生锁](../../runtimes/native-deps.lock.yaml)的 sdk 对象按键排序，使用 Python json.dumps 默认分隔符做 SHA256。tag 和前 16 位组成配置 ID，二进制另按文件哈希核对，不能据配置相同推断可逐字复现。安装时 [manifest.py](../../scripts/unified/manifest.py) 记录源归档清单、CMakeCache 哈希、选项、文件与关键插件。路径相对于安装前缀。[上游锁](../../upstream.lock.yaml)管 OpenDCC 树，[运行清单](../../runtimes/runtime_manifest.yaml)管角色与启动器，uv.lock 只管 Python 环境。SDK 不在 venv 内，uv 不负责 C++ ABI。

## 选型及兼容

采用 [OpenUSD v26.11.1](https://github.com/PixarAnimationStudios/OpenUSD/releases/tag/v26.11.1)，复用已校验归档，省去引入另一分支。以 tag 对应提交、归档摘要和安装清单识别补丁级别。Usd.GetVersion() 返回 (0,26,11)，C++ PXR_VERSION 为 2611。按该提交 CHANGELOG.md，26.11 不再读早于 0.4 的 crate，0.4 至小于 0.8 有警告。旧资产若需转换应保留只读原件，在隔离的旧工具中另存并核验组合结果。回归使用程序生成的 USDA 与 USDC。

|范围|直接依赖及来源|用途|
|---|---|---|
|构建|Linux x86_64 Jammy，Clang 14.0.0，C++17，libstdc++ ABI 1，CMake 3.31.10，Ninja 1.13.2|Release 共享库，-O2 -fno-strict-aliasing -DNDEBUG，个别 USD 目标自带 -O3|
|绑定|uv 管理 CPython 3.12.16，共用 libpython3.12.so.1.0 和 cpython-312-x86_64-linux-gnu|pxr 使用内置 Boost.Python，Studio 使用 Boost 1.74 头及 pybind11 3.0.1|
|SDK|[归档锁](../../environments/sources.sha256)的 oneTBB 2021.12.0、OpenSubdiv 3.6.1，复用 GCC12 构建的 C++ 库|Imaging、USD Imaging、GL、Storm、Python、工具、Validation 启用。关闭 monolithic、Exec、usdview、示例、测试、教程、MaterialX、OIIO/OCIO 插件|
|Studio|[Qt 6.8.3](../../runtimes/qt6.sha256)、[PySide6 与 Shiboken6 6.8.3、Qt.py 2.0.5](../../runtimes/studio-qt6.lock)，ADS 4.3.1，Embree 3.13.5|共用 SDK 的 libtbb.so.12。保留 Jammy OCIO 1.1.1、从 Jammy 源重编 OIIO 2.2.18、OpenEXR 2.5.7、IlmBase 2.5.7|
|可选|renderer-worker、CUDA 12.8 约束、外部渲染器|本阶段未部署，不能从 Storm 推断其兼容性|

## 进程约定

- C++ 只从 .lab/h/sdk/pxrConfig.cmake 导入 targets，核对 PXR_usd_LIBRARY。安装的 lib、lib/usd、plugin/usd、lib/python3.12/site-packages/pxr 分别承载动态库、schema、插件及绑定。默认 Ar 与 Sdf、usd、usdGeom、hdStorm 由 Plug 检查。SDK headers 和开发工具保留在开发安装。
- ./hitchcock runtime sdk 输出进程合同。DCC、usd.build、usd.validate 启动 [worker.sh](../../scripts/unified/worker.sh)，清空继承环境，-I -B -S 排除用户路径和 site，显式注入源码与 SDK。Python 3.12 的 -S 会使 sys.prefix 指向基础解释器，按 sys.executable、SOABI 和实际映射判断。Studio 由应用管理 Qt、Python 与 Stage，加载 Hitchcock 包时复核身份。SDK 检查失败时不切换到旧安装。清单不具签名防篡改能力。
- Core/Strands 与 OpenHands 各用原受管 3.12.12 环境及锁，无需 pxr。CLI 只交付 JSON 请求，Worker 通信为单请求 stdio JSON-RPC。进程只传路径、revision 和结构化结果。未授予模型调用或任意代码执行权限。旧 .venv 的 Qt6、3.12 USD 和 24.05 原生前缀限历史研究与回放环境，不进入发行包。
- Studio 与 Worker 在测试时顺序交接。Studio 保存后停止写入，Worker 用目录锁、版本检查及原子替换，显式重载前拒绝未保存编辑。目录锁只协调遵守该协议的 Worker，GUI 无跨进程事务保证。不得同时在同一层编辑。只接受指定生成层的规范内容，不用于任意导演层。

## 升级和恢复

跟随[构建步骤](BUILD_AND_DISTRIBUTION.md)。新版本先在独立工作树核对官方 tag、归档、release notes、许可证和 C++ 符号；更新原生锁和对应缓存来源，复核 Clang 补丁是否可撤。旧实验冻结输入保持原样。用空前缀重建 SDK、探针、Studio、uv 环境及测试包，核对 H00–H11 后再切换整套安装。失败回到之前整套工作树与前缀，禁止单独替换一个 .so 或向产品追加旧 PYTHONPATH。OpenDCC 更新另走已批准的 upgrade.sh 检查和评审流程，不随 SDK 自动改 pin。
