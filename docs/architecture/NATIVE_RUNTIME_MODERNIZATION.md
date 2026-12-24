# Linux 原生运行时迁移

采用 [ADR 0004](ADR/0004-native-abi.md)。版本、实际 SHA、错误与证据见[专项报告](../../reports/PHASE_0_2_REPORT.md)。[SDK 合同](UNIFIED_OPENUSD_SDK.md)与[构建顺序](BUILD_AND_DISTRIBUTION.md)共同约束开发和内测包。

|依赖边|Phase 0.1 隔离回退|Phase 0.2 活动配置|
|---|---|---|
|Studio → OpenDCC → Embree → TBB|Jammy 3.12.2 → libtbb.so.2|RenderKit 3.13.5 AVX2 → SDK libtbb.so.12|
|Studio → OIIO → OpenCV → TBB|Jammy 2.2.18 → opencv_core 4.5d → SONAME 2|同版重编 ImageBuf API，关闭 OpenCV、OpenVDB、TBB、外部格式插件，保留宿主当前所需像素操作|
|Studio / C++ / Worker → USD → TBB|26.11.1 → oneTBB 2021.12|同一源码，重编共享库和 Python 绑定，使用同一 SONAME 12|
|Studio → Qt / QPA / ADS|Qt 5.15.3、ADS 3.8.3|Qt Linux gcc_64 6.8.3、xcb、ADS 4.3.1|
|Studio → PySide / Shiboken|5.15.2、Qt.py 2.0.5|两个 6.8.3 wheel 系列、Qt.py 2.0.5、生成器 6.8.3|
|pxr / Studio / Worker → Python|Jammy 3.10.12|uv 0.13.15 管理 3.12.16，共用 libpython3.12.so.1.0|
|工具链|Clang 14，Release -O0|Clang 14，Release -O2 -fno-strict-aliasing，保留上游部分 -O3|
|数据与驱动|OpenSubdiv 3.6.1、系统 GLX|同一版本，NVIDIA GLX，CUDA 12.8 约束保留|

Python 3.12 与受管 Agent 的次版本一致，满足[维护状态](https://devguide.python.org/versions/)和现有 wheel 要求。仍按进程分开加载。CPython 安装中的默认可执行文件与嵌入用共享库分开验证，Worker 通过极小 Py_BytesMain 入口直接链接该共享库。启动前清空外部搜索路径。Qt 使用 [6.8 Linux 二进制](https://doc.qt.io/qt-6.8/linux.html)和同版本 [Shiboken 工具](https://doc.qt.io/qtforpython-6.8/shiboken6/gettingstarted.html)。[归档摘要](../../runtimes/qt6.sha256)、[wheel 锁](../../runtimes/studio-qt6.lock)和 [prepare.sh](../../scripts/unified/prepare.sh)记录来源。aqt 仅用于下载，实际 Qt 归档按哈希校验。Jammy 旧缓存包含历史头和库，构建时显式指定新前缀，再审查编译命令、链接闭包和进程实际映射。

Qt 开源构建和 PySide/Shiboken 以 LGPLv3 等适用条款审查，内部测试保持动态链接；ADS、Embree、OpenDCC、OpenUSD、oneTBB、CPython 与 Python 包以各自 LICENSE、NOTICE 和元数据为准。发行前补齐各 Qt 模块、插件、ICU、编解码、发行版包及 python-build-standalone 传递依赖清单与许可文本，审查源码提供、替换、商标及专利义务。测试包不构成商业授权。

更新 OpenDCC 继续通过 opendcc-upstream 的 dev 和现有 subtree 评审流程，先在独立工作树检查 SHA、补丁、Qt 分支与 CMake，再整组验证。历史 release 必须按自身前缀启动，禁止复制其中的库到活动组。无在线更新器。

## 需要随版本重新判断的兼容措施

* LLVM 18 头只供 Shiboken 自带解析器使用，正常编译仍用 Clang 14。Qt 6.8 的类型表是 TypeInitStruct 指针。Linux 可执行文件优先链接 libpython，避免静态方法构造解析到 Shiboken 的兼容实现。
* [Sdf 补丁](../../scripts/unified/sdf-identity.cmake)仅作用于销毁注册表时的零引用对象。它进入 SDK 哈希，不能对已经加载的进程热替换。[复现与对照](../learning_notes/phase-0-2-native.md)记录作用范围。
* [OIIO 构建](../../scripts/unified/oiio.sh)仅安装两个共享库，使用原版本开发头。OIIO 格式插件、视频读写和 OpenVDB 文件支持不在此次 ImageBuf 使用范围。Jammy OpenVDB 8.1 自身也需要 libtbb.so.2。
