# 源码、构建与运行身份

研究运行时的信任根为受审查的本地构建和外层调度器。清单在调用方控制的工作目录，适用于可信任务。没有签名或恶意同用户进程防护。

- 源码对照 HEAD:third_party/cycles、锁、索引和工作树。构建前拒绝已存在的 build 或 install 目录，检查 13 个 LFS 内容散列。GPU 内核由本次 nvcc 编译并压缩，运行前验证 SHA 和 sm_86。启用多设备编译依赖并行时 Ninja 总并发仍为 4。
- 目标为 Linux x86_64 native，libstdc++ CXX11 ABI 1。Cycles 使用 GCC 12，Hydra 两目标由 CMake launcher 切换到 Clang 14，以兼容 C++20 下 USD 的 bool 专门化。独立 C++17 host 用 GCC。正式 SDK 使用 usd-v26.11.1-ec284aa60e6c60ce 和 CPython 3.12.16。MaterialX SDK 仅供另一个 CPU 进程，Qt 与正式 GUI 不加载 Cycles。
- 记录 CMake cache、compile_commands、实际编译路径、插件清单、ELF SHA 与 Build ID。对照进程 maps 中的 USD、TBB、OpenSubdiv、OIIO、OCIO、驱动与插件。路径变化会改变部分构建输出。相同二进制 hash 也要验证安装前缀和实际加载路径。
- 上游 src/hydra/render_delegate.cpp 在设备枚举为空时有 CPU 回退。host 比较 cycles:device 与请求，拒绝不符，读取有效 samples、seed、去噪与自适应设置。GPU 还需同进程组显存、libcuda、设备日志。OptiX 另需 libnvoptix、PTX 模块加载与创建记录。设备清单、denoiser 与 CUDA 初始化各自都不足以证明 OptiX 成像。

见 [构建身份](../../reports/phase-0-6r-1/build-identity.json) 与 [设备比较](../../reports/phase-0-6r-1/device-comparison.json)。没有向正式 Registry 注册新 renderer。
