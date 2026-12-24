# 同一 USD 版本为什么还会加载失败

## 从安装到行为

查阅锁定的 OpenUSD BUILDING.md、cmake/defaults/options.cmake、pxr/imaging/hd/{rendererPluginRegistry.h,rendererCreateArgsSchema.h,renderIndex.cpp}，以及 OpenDCC 的 viewport_widget.cpp、viewport_hydra_engine.cpp 和 tests/test_utils 下的 viewport_utils.py、tool_utils.py。CMake 安装后由外层 [CPack](https://cmake.org/cmake/help/latest/module/CPack.html) 统一封装。

最小探针为 `bash scripts/unified/worker.sh probe`。Usd.GetVersion 只返回 API 三元组。Plug.Registry().GetPluginWithName("hdStorm").path 可以确认发现路径，不能证明实际绘制。进一步运行 `bash scripts/unified/slice.sh headless`，比较 UsdGeom.Xformable.ComputeLocalToWorldTransform 和绑定材质，再运行完整 slice 对照真实 GL 上下文、末端 scene index 及拾取。重复执行会创建不同任务，禁止复用已有导演层。

- E02。编译用 3.4.4 的头，运行用 3.6.1 的库，导入 UsdImagingGL 才报符号缺失。用 ninja -t deps 找到错误包含，用 nm -D 查看版本命名空间。Clang 会把与 -isystem 重复的 CPATH 目录当作系统目录，不能仅靠 CPATH 的文本顺序。更换环境变量后 Ninja 可能不重编旧对象，需在独立前缀重建或让已定位的对象失效。
- E02。Qt 的 emit 宏碰撞 TBB 方法，MOC、普通编译和 Shiboken 解析需要分别处理。C++ 选项不自动传播到 Shiboken，故在三个入口头中也提前包含 profiling.h。旧 Python file_digest 依赖、clang lambda 捕获和渲染器签名分别处理，见[迁移表](../architecture/OPENDCC_USD_26_11_MIGRATION.md)。
- E08。初次截图只有红色 displayColor。上游默认关闭 Enable Scene Materials。通过已有 Qt action 切换后，相同像素从 (255,108,108) 变成 (120,198,238)，与绑定的蓝色 Preview Surface 一致。选中时另有高亮，应在选择之前采样。
- E12。负例用硬链接复制 libtbb.so.12 时保留了链接本身，先触发越界保护。改为复制内容，保证实际测试缺失 Storm 元数据。打包迭代还发现绝对 RUNPATH、插件包局部库路径、BLAS alternatives、CUDA 目录中的 OpenCL 以及重复建目录问题。用 CMake 只改副本，按实际路径定位包归属，显式携带 Jammy ICD loader，最后重验每个 ELF。

[现场记录](../../reports/phase-0-1/failures.log)和[完整操作报告](../../PHASE_0_1_REPORT.md)。本轮使用本地自动化，无模型 token 或外部推理指标。

E05 补充。首轮 DEB 在 2466×1207 视口使用 45 像素固定偏移，点中了自由移动区域，得到约 −0.008 m 的 Z 分量。单轴断言在保存前终止。改为按物理视口高度的 12% 确定握点，仍拖动 80 像素，仍要求 Y、Z 严格为零。相同大小视口下的[再次运行](../../reports/phase-0-1/studio/adaptive.jsonl)通过了撤销、重做、存盘及重载。其他 DPI 仍需实测。
