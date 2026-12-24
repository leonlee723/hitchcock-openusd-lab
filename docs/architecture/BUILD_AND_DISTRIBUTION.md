# Linux 内测构建与发行

在仓库根运行。目标 Ubuntu 22.04 amd64，原 [Phase 00](../../reports/phase00/bootstrap.md) 的 .venv 提供 CMake、CPack、Ninja。另需项目 bootstrap 的 .lab/p1/uv、uv 管理的 CPython 3.12.16、GCC 12 工具链、Git、patch、binutils、tar、dpkg-deb、可用的 X11 与 GLX。版本见[原生合同](UNIFIED_OPENUSD_SDK.md)。本次复用锁定缓存，未重新安装系统组件。下面前三步仅供缺少缓存时使用，不要覆盖冻结工作树或历史安装。

```bash
./hitchcock bootstrap
bash scripts/sources.sh
bash environments/core.sh bash scripts/build.sh tbb osd
bash scripts/unified/prepare.sh

.venv/bin/python scripts/opendcc/verify-native.py

bash scripts/unified/usd.sh
bash scripts/unified/embree.sh
bash scripts/unified/oiio.sh
bash scripts/unified/ads.sh
bash scripts/unified/probe.sh
bash scripts/opendcc/build.sh
./hitchcock runtime sdk
bash scripts/opendcc/probe.sh
.venv/bin/python scripts/opendcc/replay.py "$(mktemp -d)/capture"
bash scripts/unified/slice.sh headless
bash scripts/unified/stress.sh 1200
.venv/bin/python scripts/unified/native_audit.py
bash scripts/opendcc/gui-test.sh
bash scripts/unified/slice.sh
bash scripts/unified/package.sh
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
# 将 release 设为上一步 Output 打印的绝对路径
bash scripts/unified/relocate.sh "$release"
.venv/bin/python scripts/unified/audit.py "$release"
```

旧 Phase 00 前缀名称中有 py312，usd.sh 仅从其中的 tbb 和 osd 构建目录重新安装原生库，绝不从其 USD 安装导入绑定。Studio 的 OpenMesh、Sentry 同理。ADS 和 Embree 在 .lab/h 独立构建。默认并发为 USD 14、Studio 12，可指定 JOBS。切换上游或原生 ABI 需另用工作树和空构建目录，避免历史 CMakeCache。原 24.05 的 build-usd.sh、native-probe.sh、verify-native.py --captures 及显式 --legacy 只供历史比对。

## 唯一装配流程

1. SDK、宿主、C++ probe 分开 install 至 .lab/h/sdk、host、bin。外层 [assemble.py](../../scripts/unified/package/assemble.py) 按白名单从这些安装、Jammy 提取树、系统 dpkg 清单和业务源码收集运行文件。解释器使用 Py_BytesMain 入口及同版共享库，标准库从受管基础安装收集，排除 site-packages。运行无需 uv。只发行 DCC、Studio 和 probe，Agent、构建工具及 SDK headers 不在包内。
2. stage/sdk 保留 USD 插件和资源位置，stage/host 存原生宿主、包和 UI 资源。Qt plugins 在 plugins/qt，PySide6、Shiboken6、Qt.py 等在 packages，基础动态库在 lib，Python 在 runtimes/python。入口 ./hitchcock probe、./hitchcock dcc、./hitchcock studio TASK 和 ./hitchcock cpp DIR。开发入口 ./hitchcock runtime sdk 仅在仓库可用。
3. 对 ELF 的 NEEDED 递归收集，CMake 只改 staging 副本，保留相对 $ORIGIN。记录原始和重定位后摘要。用 ldd 检查未解析库和外部 SDK，按 dpkg 实际归属生成 deb_depends。动态插件需显式列入，再用真实进程检查。manifest.json 含来源、版本引用、文件哈希、平台、系统库和入口。licenses 及 sdk 下保留版权、许可与 NOTICE。系统基础库随主机提供，GPU 驱动不随包分发。
4. [外层 CMake](../../scripts/unified/package/CMakeLists.txt) 只安装这份 stage，CPack 由同一 install 规则生成 TGZ 和 DEB，目标 /opt/hitchcock-test。包外保存 SHA256SUMS、metadata.txt、contents.txt。relocate.sh 使用 env -i、独立 HOME 和 HITCHCOCK_DATA，按清单验证后分别运行开发 staging、TGZ、DEB。安装目录不写任务，默认数据路径为 ~/.local/share/Hitchcock。临时解包不执行维护脚本。
5. 此路径只验证本机内测。动态库扫描无法覆盖全部延迟 dlopen、字体、驱动和数据文件。尚需干净机测试、系统安装及卸载、源代码提供义务和 Qt/LGPL 等许可审查、签名及更新回滚演练。无商业再分发结论。

## 平台扩展

CI 按 OS、架构、Python SOABI、Qt major、GPU 后端分矩阵，分别缓存锁哈希，先 CPU 探针再真实 GPU 交互。Windows 需独立 MSVC/CRT 锁、DLL 目录、Qt plugins、NSIS 或 WiX。macOS 需 Frameworks、@rpath、.app/.dmg、签名公证和图形后端验证。两者均未执行。

## 0.2 重放

以仓库根为工作目录。使用 Ubuntu 22.04 的 x86_64、AVX2、GCC 12 标准库，系统还需 libboost_filesystem.so.1.74.0、IlmBase/OpenEXR 2.5.7 运行库及 libjpeg、libtiff、zlib 开发输入。使用仓库内提取的 Clang 14 和独立的 Clang 18 解析头。首次构建所用 Jammy 缓存包括历史文件；由 unified/prepare.sh 调用的 opendcc/prepare.sh --modern 分支仅处理所需部分，未在空机器验收。aqt 和 uv 将公共依赖写入项目目录，下载失败先核对来源和哈希。旧 `scripts/opendcc/prepare.sh --unified` 只为历史缓存保留。升级时复核 CMake 顶层输入、生成器、VFS 和绑定。

`scripts/unified/keywords.sh` 用来独立复现已知错误，首个对照进程可能发生段错误，正常构建无需运行。执行下列基准前停止本项目的其他编译、压力和渲染任务，使用两个完整测试发行目录的 stage。参数由各版本 package.sh 输出提供，日志按新建的 Output 目录保存。不要用发行包覆盖旧目录。

```bash
.venv/bin/python scripts/unified/lifecycle.py
.venv/bin/python scripts/unified/native_audit.py "$release/stage" >"$release/edges.json"
bash scripts/unified/compare.sh "$previous/stage" "$release/stage"
.venv/bin/python scripts/unified/compare.py "$comparison"
```

程序生成的数据保留在独立临时目录。首次打开包含进程内初次加载和可能的系统页缓存，五轮热样本报告最小值、中位数和最大值。Qt 窗口以设备像素比换算逻辑控件大小。测量的是通过事件循环编辑到读取不同帧的耗时，包含 Qt 调度和同步读回，不能解释为刷新率。使用同一套旧版与新版栈对照，不作编译选项单因素推断。
