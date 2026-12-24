# Linux 内测构建与发行

在仓库根运行。目标 Ubuntu 22.04 amd64，原 [Phase 00](../../reports/phase00/bootstrap.md) 的 .venv 提供 CMake、CPack、Ninja。另需项目 bootstrap 的 .lab/p1/uv、Jammy Python 3.10.12、GCC 12 工具链、Git、patch、binutils、tar、dpkg-deb、可用的 X11 与 GLX。版本见[原生合同](UNIFIED_OPENUSD_SDK.md)。本次复用锁定缓存，未重新安装系统组件。下面前四步仅供缺少缓存时使用，不要覆盖冻结工作树或历史安装。

```bash
./hitchcock bootstrap
bash scripts/sources.sh
bash environments/core.sh bash scripts/build.sh tbb osd
bash scripts/opendcc/prepare.sh --unified

.venv/bin/python scripts/opendcc/verify-native.py
bash scripts/unified/sync.sh
bash scripts/unified/usd.sh
bash scripts/unified/probe.sh
bash scripts/opendcc/build.sh
./hitchcock runtime sdk
bash scripts/opendcc/probe.sh
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
.venv/bin/python scripts/opendcc/replay.py "$(mktemp -d)/capture"
bash scripts/unified/slice.sh headless
bash scripts/opendcc/gui-test.sh
bash scripts/unified/slice.sh
bash scripts/unified/package.sh
# 将 release 设为上一步 Output 打印的绝对路径
bash scripts/unified/relocate.sh "$release"
.venv/bin/python scripts/unified/audit.py "$release"
```

旧 Phase 00 前缀名称中有 py312，usd.sh 仅从其中的 tbb 和 osd 构建目录重新安装原生库，绝不从其 USD 安装导入绑定。Studio 的 OpenMesh、ADS、Sentry 同理。默认并发为 USD 14、Studio 12，可指定 JOBS。切换上游或原生 ABI 需另用工作树和空构建目录，避免历史 CMakeCache。原 24.05 的 build-usd.sh、native-probe.sh、verify-native.py --captures 及显式 --legacy 只供历史比对。

## 唯一装配流程

1. SDK、宿主、C++ probe 分开 install 至 .lab/u/sdk、host、bin。外层 [assemble.py](../../scripts/unified/package/assemble.py) 按白名单从这些安装、Jammy 提取树、系统 dpkg 清单和业务源码收集运行文件。解释器及标准库按 python3.10-minimal、libpython3.10-minimal 和 libpython3.10-stdlib 收集。运行无需 uv。只发行 DCC、Studio 和 probe，Agent、构建工具及 SDK headers 不在包内。
2. stage/sdk 保留 USD 插件和资源位置，stage/host 存原生宿主、包和 UI 资源。Qt plugins 在 plugins/qt，PySide2、Shiboken、Qt.py 等在 packages，基础动态库在 lib，Python 在 runtimes/python。入口 ./hitchcock probe、./hitchcock dcc、./hitchcock studio TASK 和 ./hitchcock cpp DIR。开发入口 ./hitchcock runtime sdk 仅在仓库可用。
3. 对 ELF 的 NEEDED 递归收集，CMake 只改 staging 副本，保留相对 $ORIGIN。记录原始和重定位后摘要。用 ldd 检查未解析库和外部 SDK，按 dpkg 实际归属生成 deb_depends。动态插件需显式列入，再用真实进程检查。manifest.json 含来源、版本引用、文件哈希、平台、系统库和入口。licenses 及 sdk 下保留版权、许可与 NOTICE。系统基础库随主机提供，GPU 驱动不随包分发。
4. [外层 CMake](../../scripts/unified/package/CMakeLists.txt) 只安装这份 stage，CPack 由同一 install 规则生成 TGZ 和 DEB，目标 /opt/hitchcock-test。包外保存 SHA256SUMS、metadata.txt、contents.txt。relocate.sh 使用 env -i、独立 HOME 和 HITCHCOCK_DATA，按清单验证后分别运行开发 staging、TGZ、DEB。安装目录不写任务，默认数据路径为 ~/.local/share/Hitchcock。临时解包不执行维护脚本。
5. 此路径只验证本机内测。动态库扫描无法覆盖全部延迟 dlopen、字体、驱动和数据文件。尚需干净机测试、系统安装及卸载、源代码提供义务和 Qt/LGPL 等许可审查、签名及更新回滚演练。无商业再分发结论。

## 平台扩展

CI 按 OS、架构、Python SOABI、Qt major、GPU 后端分矩阵，分别缓存锁哈希，先 CPU 探针再真实 GPU 交互。Windows 需独立 MSVC/CRT 锁、DLL 目录、Qt plugins、NSIS 或 WiX。macOS 需 Frameworks、@rpath、.app/.dmg、签名公证和图形后端验证。两者均未执行。
