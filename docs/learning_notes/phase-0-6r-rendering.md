# 0.6R 学习记录

[实际探针](../../experiments/render06r/host.cpp) 采用 SDK 的 usdImagingGL/engine.h 中 UsdImagingGLEngine。以 HdDriver、明确的 HdCyclesPlugin 和关闭 GPU 图形呈现的标志建引擎。计算设备由独立 CYCLES_DEVICE 指定。根据 src/hydra/render_delegate.cpp，设备列表为空会自动选 CPU。所以先 GetCurrentRendererId、GetRendererSetting(cycles:device) 再请求缓冲，不能凭环境变量判断。SetRendererAovs 后 Render 至 IsConverged，Resolve、Map、拷贝、Unmap。DecodeIntersection 将 primId 映射为当前路径。原始输出驱动见 output_driver.cpp 与 session.cpp，descriptor 不等于可用语义。

简例在已构建的新目录用 `"$w/envs/SOURCE_PRISTINE/bin/python" -B experiments/render06r/worker.py "$w" demo fixtures2/planes.usda 0 CPU 320 180`。预期主机 rc=0，两块正面板的中心与偏轴深度保持 10/14 m。转动相机和板后，法线接近世界 (0.5,0,0.866)。实例需单独校验。

- E02 / E11 构建探针先后发现 Ninja 搜索路径、OIIO 配置和 C++20 兼容问题。读 FindUSDPixar.cmake 和 retainedDataSource.h 后只对 Hydra 目标替换编译器。首次 host 漏链 libusd_python，修复后保持候选独立。具体项目分类以阶段报告中的失败归类表为准。
- src/hydra/light.cpp 按 π sin²(angle/2) 计算远光面积，默认 0.53°、未归一化时很暗。用独立 layer 设置 inputs:normalize，未对 PNG 事后补光。焦平面探针在 f/2 前后互换时梯度同步换位。
- mesh.cpp 要求 refineLevel。默认 complexity 1.0 的细分与原笼一致，显式 1.3 才出现差异。Cube 原型和 Mesh 原型必须分别测。
- Genesis 的 vis/camera.py 用图高计算焦距。ext/pyrender/renderer.py 的普通色深走 MSAA resolve，SEG 走另一条路径。显式测试开关使默认的 147 个边缘差异降为 0。该结果只适用于当前静态场景，动态斜面深度仍有误差。
