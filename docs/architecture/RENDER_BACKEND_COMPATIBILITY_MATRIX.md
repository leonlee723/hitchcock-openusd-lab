# 0.6R 渲染兼容性

范围为 Linux x86_64 / sm86 单机。状态针对指定条件下的能力。证据名对应 [请求追踪](../../reports/phase-0-6r/trace.json)、[数值](../../reports/phase-0-6r/analysis.json)、[补测](../../reports/phase-0-6r/metrics.json) 和 [视觉样张](../../reports/phase-0-6r/renders/features.png)。

|能力|结论|依据及限制|
|---|---|---|
|独立 Hydra CPU|PASS|base、repeat 8 samples，实际 HdCyclesPlugin，RGB 均值 0.04750，重复差 0。原远光设置 direct 太暗|
|CUDA|PARTIAL|gpu1 冷 JIT 超时，预编译后 gpu2、3、4 PASS。CPU 与 CUDA 的 base RGB 平均绝对差 2.58e-7，primId 差 0|
|OptiX|BLOCKED|严格配置缺 SDK。请求实际返回 CPU，宿主拒绝|
|Storm / OpenDCC|PASS|同源灯光层、两组四帧，正式窗口具备时间线和视口响应。进程内 Cycles NOT_RUN|
|三角形、四边形、双面、法线、UV|PARTIAL|base 的地面与箱体、planes、tilt 可见。UV 仅写入，未以纹理采样验证。平滑法线影响硬边|
|原生 Sphere / Cube|FAIL|base 缺球，instances 缺两个 Cube。Storm 同一输入可见。无隐式几何替换|
|Subdivision|PARTIAL|默认 subdiv 与 base 逐像素相同。complexity 1.3 下 cage / rounded 的 ID 差 2672 像素。后者有 crease，未单独量化 crease|
|BasisCurves|PARTIAL|curves 解出 Strands 37 像素，未见完整两条，线宽和毛发未达结论|
|PointInstancer|PARTIAL|instmesh 有两个 Mesh 实例，左返回 -1，右混合 -1/0，源 ID 42/54 不可直接恢复|
|PreviewSurface / UsdLux|PASS 限定|dim 与 base 的均值比约 1/3，area 增加球灯后 0.18916。rough 与 metal 高光变化，未验证复杂 normal graph|
|MaterialX / 程序噪声|BLOCKED 于 Cycles|正式 SDK 无 mtlx，三次 candidate 均在组合失败时退出。MX ON 独立 Storm 候选通过，红与 flat 的控制差 15.67/255|
|焦距和光圈|PASS 限定|near / far 的左、右靶水平平均剖面最大梯度分别 0.623/0.033 和 0.035/0.553，f/2，焦平面 10/14 m|
|时间、变形、运动模糊|PARTIAL|moving 与 points1 有真实变化。blur 开快门与 base 差 0，运动模糊 FAIL|
|Beauty、Depth、Normal、Prim ID|PASS 限定|10/14 m 正面深度内部误差 0。tilt 旋转物体和相机后世界法线误差 2.17e-5 以内。DecodeIntersection 解出路径。instanceId 另计|
|Albedo、运动向量、Cryptomatte|NOT_RUN|无实测 pass，不能从现有结果合成认证|
|真实刚体、Exec bake、Quadrants Mesh|PASS 限定|两组四帧、定制版第 8 帧、S0/S2、q-exec 与 ordinary。只覆盖标准 USD 消费|
|变形|PARTIAL|cloth 和 softstiffdrag 各 25 样本验证、3 帧渲染。后者 0→12 深度变 0.01683 m，轮廓像素相同，当前镜头过小|
|感知|PARTIAL|静态严格默认 FAIL。动态内部 ID PASS，动态深度超限 FAIL|
|资源调度|PARTIAL|独占 GPU、CPU Worker 和 GUI 有实测，同时跑两种 GPU 内核未授权，NOT_RUN|
|发布与跨平台|BLOCKED / NOT_RUN|依赖 NOTICE、工具包再分发及平台验证未完成。Windows、macOS ARM/Intel、Linux ARM、Metal/HIP/oneAPI 均未测|

## 构建和分发边界

[构建锁](../../experiments/render06r/locks/build.json) 与 [CMake 实参](../../reports/phase-0-6r/build/CMakeCache.txt) 对应本次 ELF。OpenUSD 26.11.1 源 96c1989，SDK 构建 usd-v26.11.1-ec284aa60e6c60ce，Clang 14、libstdc++ CXX11 ABI 1、pxrInternal_v0_26_11__pxrReserved__、多 DSO、内部 Boost.Python、CPython 3.12.16。host 及 Hydra 映射同一 SDK 的 TBB 2021.12 与 OpenSubdiv 3.6.1。没有混入依赖仓库的 TBB 或 Python 3.13。Studio 另有 Qt 6.8.3、PySide6、GL 4.6 和旧 OIIO 组合。无 Qt 的 CPU host 与 GUI 不共享地址空间。Vulkan 没有实测。

|来源|选项和路径|许可核查范围|
|---|---|---|
|Cycles 原版及 third_party|cycles/src 和 third_party，commit 见锁，C++20、native only，主 LICENSE 为 Apache-2.0|保留原声明，cuew 等另审，native CPU 指令集不能直接分发|
|正式 SDK|.lab/h/sdk，PXR_ROOT 只读，OpenExec/MX OFF|保留 SDK 自带 LICENSE、NOTICE 与每个依赖的条款|
|官方 lib-linux_x64 稀疏库|libs/ 下 OpenImageIO 3.1.16、OCIO 2.5、OpenEXR 3.4.10、Imath 3.2.2、OpenJPH 0.25.2、fmt 12.1、pugixml 1.10、zstd 1.5.7|精确 LFS 摘要在 locks/libs.sha256。预编译库静态链接的传递依赖及 NOTICE 未全部核准，不打包|
|系统与工具链|GCC 12.3、Clang 14、epoxy、OpenGL、zlib、驱动 libcuda.so.580.196.07 与本机 CUDA Toolkit 12.8.1 分离|不分发驱动。CUDA、OptiX SDK 和 cubin 授权须单独核对，未接受新协议|
|可选|OSL、NanoVDB、OpenVDB、Alembic、Embree、OIDN、OptiX、HIP、oneAPI 关闭|不据此评估性能上限。BUILDING 的 OptiX 7.3 与 src/CMakeLists 实际 find_package(OptiX 8.0.0) 有差异|

平台目录和选项只表明上游提供相应构建路径。各平台仍须重新验证编译器、架构、驱动、插件搜索、许可证和图形上下文。
