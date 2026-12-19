# Phase 00 · 从 CUDA 选择到 Storm 预检

本笔记仅供管理与评测环境。DC-00 生成会话不得读取。固定源码为 [OpenUSD 96c1989](https://github.com/PixarAnimationStudios/OpenUSD/tree/96c1989167d2aaab5bd34627f32a321a6b79866b)，本地 .lab/src/usd。

## 为什么固定 CUDA 12.8

本机安装了两个 Toolkit。驱动版本、编译器、头文件、运行时是不同的证据。按照 [CMake 3.31 的查找规则](https://cmake.org/cmake/help/v3.31/module/FindCUDAToolkit.html)，通过子进程指定 CUDACXX、CUDAToolkit_ROOT、PATH 和库路径，且为 CUDA 12.8 单独保存 CMake 缓存。项目从不重定向系统 CUDA 软链接。已有缓存、第三方自带运行库或硬编码的 RPATH 都需要独立检查。

最小实验见 [probe.cu](../../experiments/phase00/cuda/probe.cu)。编译时断言 CUDART_VERSION，运行时读取 cudaRuntimeGetVersion，GPU 写入平方值，同步拷回主机并校验。实测编译器 12.8.93，头文件和运行时 12080，RTX 3080 Laptop 返回 49。只验证这一路径，不能说明所有 CUDA 13 组合都存在问题。本阶段的 Storm 走 OpenGL，OpenSubdiv 的 CUDA 扩展关闭。

## 从干净环境重现

在仓库根目录执行。首次构建耗时较长。脚本默认使用 10 个并行编译作业，可用 JOBS 调整。首次 oneTBB、OpenSubdiv 和 USD 配置时使用 4 个，确认有余量后 USD 改为 10 个。

```bash
uv sync --locked --python 3.12.12
bash scripts/sources.sh
sha256sum -c environments/sources.sha256
bash environments/core.sh python -m pytest -q tests/test_environment.py
bash environments/core.sh bash scripts/check-cuda.sh
JOBS=4 bash environments/core.sh bash scripts/build.sh tbb osd
JOBS=10 bash environments/core.sh bash scripts/build.sh usd
bash environments/core.sh bash scripts/check-storm.sh
```

构建日志见 .lab/{tbb,osd,usd-initial,usd}.log。首次 USD 配置未发现 Jinja2，跳过 schema 工具，已中断首次编译、锁定 Jinja2/MarkupSafe 并增量重配。CMake 通过前缀找到 OpenSubdiv，移除未使用的 OPENSUBDIV_ROOT_DIR。没有 idiff 的上游图像比较不可作为验证证据。编译参数为 Release、USD C++ -O1，性能不能与默认优化级别混用。

## 预检所用的最小 API

[probe.py](../../experiments/phase00/storm/probe.py) 读取 [smoke.usda](../../experiments/phase00/storm/smoke.usda)。先对照下列源码和对应 testenv，再用脚本确认 Python 绑定。所有结果以运行日志为准。

| 原理与预期 | 对应源码（相对 pxr/） |
|---|---|
| Usd.GetVersion 返回三元组 (0,26,11)。发布标签后缀 .1 要从源提交识别 | usd/usd/wrapVersion.cpp，../cmake/defaults/Version.cmake |
| Stage.Open 按层组合场景，GetCompositionErrors 用于检查组合错误。默认根与路径查询应取得 World 和 Calibration | usd/usd/stage.h、wrapStage.cpp、testenv/testUsdStage.py |
| GetStageUpAxis、GetStageMetersPerUnit 和帧率读取最终场景约定。某些值有回退，检查显式声明需要另验 authored metadata | usd/usdGeom/metrics.h、testenv/testUsdGeomMetrics.py |
| Cube 的 size 属于局部空间，ComputeLocalToWorldTransform 组合祖先变换。矩阵 Transform 原点后应得 (0,0.35,0)。ComputeVisibility 还考虑继承 | usd/usdGeom/cube.h、imageable.h、testenv/testUsdGeomCamera.py，base/gf/matrix4d.h |
| UsdImagingGL.Engine.GetRendererPlugins 枚举插件。输出必须另用 usdrecord 强制 Storm、开启 abortOnError、检查新文件尺寸并实际观看 | usdImaging/usdImagingGL/wrapEngine.cpp、usdAppUtils/rendererArgs.py、bin/usdrecord/usdrecord.py |

固定评测相机使用独立 session layer，沿局部 -Z 观察，画幅比 32/24，默认相机灯，sRGB，640×480。校准几何为单独立方体，不提供书桌实现。usdview 的启动测试不等于交互式功能验收。

## 实测与修复

- [运行日志](../../reports/phase00/storm.log)确认 (0,26,11)、中心 (0,0.35,0) 和 HdStormRendererPlugin。单个 Cube 通过不等比缩放变成长方体，确保正面与侧面宽度可区分。各 usdrecord 进程加载 hdStorm、libGLX_nvidia 和 NVIDIA glcore。GLX 上下文需要现有 X11 显示服务，未测无显示服务器模式。
- [Mesh 探针](../../experiments/phase00/storm/mesh_probe.py)依据 usd/usdGeom/mesh.h 和 testenv/testUsdGeomMesh.py。ValidateTopology 检查面计数和索引，成功仅表示基本拓扑合法。实测 8 点 6 面。再把点变换到世界空间，检查每个有向边与反向边配对、法线、平面、面积和实体接触。GetOrientationAttr 与变换行列式符号共同决定绕序。评测器读取 prim.h、attribute.h、wrapRelationship.cpp 中的 authored 属性与目标，重复生成比较数值容差和路径。测试只用无关物件。
- [E03 日志](../../reports/phase00/storm-e03.log)中 xformOp:rotateXYZ 写成 float，解析器拒绝三元组。改为 float3 后用 usdcat、usdchecker、Stage.Open 及真正出图分层验证。usdchecker 在这次解析异常后仍打印 Success，评分器同时检查诊断文本，回归见 test_checker_diagnostic。此错误归管理端，不计入 DC-00。
- [隔离测试](../../tests/test_dc00_environment.py)在临时目录中用 Usd.Stage.CreateNew 新建空 USDA，见 usd/usd/stage.h 的 CreateNew。路径须可写且避免与已有层冲突。此例只验证文件写出与输入只读，不依赖已有解答。bwrap 独立网络命名空间限制子进程，外层工具仍须单独约束。

## T01 的 Storm 连续帧计时

对照当前源码 pxr/usdImaging/usdImagingGL/wrapEngine.cpp、usdviewq/stageView.py、usdAppUtils/frameRecorder.cpp 和 bin/usdrecord/usdrecord.py。Qt 离屏上下文绑定 640×480 帧缓冲，在同一进程中复用 Stage、Engine 和 GL 资源。通过 UsdGeom.Camera.GetCamera(0) 取得透视相机，更新 Gf.Frustum 位置，SetCameraState 提交视图矩阵与投影矩阵。SetLightingState 让灯光跟随相机，Render 提交，glFinish 等待本上下文 GPU 命令完成，再检查 IsConverged。该时间包含 CPU 提交及 GPU 同步，不含屏幕显示和鼠标链路。

最小运行（在项目根执行，输出目录须已存在）：

```bash
mkdir -p outputs/t01-probe
bash environments/core.sh python experiments/phase00/storm/timing.py reports/phase00/t01/3/default/asset.usda outputs/t01-probe --count 3
```

预期返回 HdStormRendererPlugin 和本机 NVIDIA 设备，并生成位置不同的 view0.png 和 view30.png。已运行并观看两张探针图。独立的 usdrecord 命令另测启动到 PNG 落盘时间，禁止把两条路径的耗时混算。详见 [实测报告](../../reports/phase00/t01/timing/README.md)。
