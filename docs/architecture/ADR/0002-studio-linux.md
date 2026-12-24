# 0002 · Linux Studio 的依赖和构建隔离


> 本文记录首次接入 shapefx 的环境。当前上游、Qt.py 版本和兼容性修订见 [0003](0003-opendcc-platform.md)。
2026-12-24。获准继续 G2、G4、G5。当前主工作树已切到 integration/opendcc-phase0，旧 .lab/opendcc-tree 在 645167d detached，master 不移动。[核对记录](../../../reports/opendcc-phase0/native/inputs.log)确认 vendor 原树及 2,248 个文件。切换前两分支只差该子树，切换前后 git status --porcelain 一致。Phase 4、5 及新增应用代码仍为未提交改动。旧工作树不参与构建。

## 依赖选择

- 上游 src/lib/opendcc/base/pybind_bridge/boost.h 使用 boost::python::extract，usd.h 用它传递 pxr 对象，shiboken.h 直接引用 PySide2 生成头。cmake/modules/FindTBB.cmake 读取 tbb_stddef.h。采用 OpenUSD v24.05（2864f3d04f396432f22ec5d6928fc37d34bb4c90）与 Boost.Python 1.74、经典 TBB 2020.3，独立于 26.11/oneTBB 后台。不能在同一个进程互换两者的 Python 对象、插件或共享库。
- Ubuntu 22.04 amd64，Studio 使用与发行版 PySide2 5.15.2 配套的 /usr/bin/python3.10 和本地提取的 libpython3.10、开发头、Shiboken2。Qt5 5.15.3，Qt.py 1.2.3 经受管 uv 校验。Clang 14 使用 GCC 12 的 libstdc++ 头，C++17。Python 3.10 只用于这个 native host 的 ABI，未改系统解释器、Core 或 OpenHands。非优化 Release（-O0 -DNDEBUG）用于功能验证，不做性能结论。
- [Jammy 归档清单](../../../runtimes/studio-jammy.sha256)按 apt 本机索引的 SHA256 校验。dpkg-deb 仅解包到 .lab/studio-deps/root，不运行安装脚本。只重定位提取副本中 PySide2 与 Shiboken2 CMake 导出的绝对路径。预装的 glibc、libstdc++、Python 3.10 标准库、libtbb2、OpenGL/X11、显卡驱动等仍为宿主前提。不是跨发行版可搬运安装包。
- [源码锁](../../../runtimes/studio-sources.lock)逐份记录来源和哈希。USD 保留 LICENSE.txt、NOTICE.txt。OpenMesh 9.0 为 BSD-3-Clause，ADS 3.8.3 为 LGPL-2.1，Sentry Native 0.7.17 为 MIT，TBB 2020.3 头为 Apache-2.0。libigl 2.5.0 包含 MPL2 和 GPL 分区，本轮纹理工具关闭。发行包许可随 root/usr/share/doc/<包名>/copyright，Qt.py 随 modules/LICENSE。仅限本机开发，本次未做再分发许可评审。未加载艺术资产。

## 宿主改动

[构建脚本](../../../scripts/opendcc/build.sh)先核对 HEAD 的树，再从 git archive 展开至 .lab/studio-deps/src/host 并应用[补丁](../../../scripts/opendcc/studio.patch)。vendor 不变。以下改动针对最小桌面配置。

1. OSL 的使用者是关闭的 Cycles 代理。Imath 和 OpenEXR 的配置目标由独立 RenderView 使用，主进程仍保留 OIIO 2.2.18、OCIO 1.1.1 和 OpenEXR 2 的配套头。按实际消费者查找，不伪造 found 标记或导入目标。
2. viewport/usd_render.h 持有 RenderViewConnection，保留 display_driver_api 共享库。未将独立 RenderView 或 usd_render 纳入本次安装。
3. Sentry 使用 none backend 和 none transport，禁用依赖 Crashpad 的独立崩溃提交程序。dcc_base 不创建额外的命令服务器。插件和本地测试仅走受限 CLI。
4. Studio 通过独立运行目录启动安装的 dcc_base.bin。因上游包装器要求自带 qt-plugins，启动脚本显式设置进程私有 Qt 插件、Python 模块、USD 和动态库路径。仅传递当前显示会话所需的 DISPLAY 和 XAUTHORITY，使用新 HOME。主程序不继承模型密钥，插件发起的 CLI 再次清空环境。

## 验收边界

[测试钩子](../../../scripts/opendcc/gui/dcc_user_setup.py)只在验收运行时通过上游 hooks.execute_user_setup 加载。独立 GUI 运行不含 Hitchcock 包，桥接运行按 packages/* 导入并从 PanelFactory 创建面板。只抓取 Qt 自己的主窗口和 QOpenGLWidget framebuffer，不抓其他应用。先读 26.11 后台初值，再按 revision 写工作层，最后显式重载并由 24.05 会话读取组合值。显示验证只覆盖本机静态 USDA 子集。它不证明任意 USD 版本、动态插件、USDC、实时同步或商业分发兼容。

## 实际编译和运行中的兼容性修复

- Linux 的线程依赖改由 UNIX 条件查找，覆盖 Clang。发行版 pybind11 缺 smart_holder，改锁 3.0.1，拖放回调的 Python trampoline 按该版本要求继承 trampoline_self_life_support。构建机需有 /usr/share/qt5/translations/qt_en.qm。
- 安装器复制 USD 动态库但未附完整的 lib/usd 注册表。首次启动在 Ar 的主解析器枚举处崩溃。启动器优先使用同一次构建的 USD 前缀，显式传入 lib/usd 和 plugin/usd，避免从不完整的复制目录发现插件。
- OCIO 1 缺默认输入时 DisplayTransform 抛异常。使用项目自写的 [OCIO 配置](../../../scripts/opendcc/studio.ocio)，线性输入、Gamma 2.2 显示，仅供检查位置。viewport_color_correction.cpp 原按 PXR_VERSION 选 GLSL，而实际 OCIO 1 的 OCIODisplay 还需要 sampler3D 参数。按 OCIO_VERSION_HEX 选择对应签名，避免链接失败后禁用颜色校正。
