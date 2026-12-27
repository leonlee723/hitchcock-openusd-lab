# 0.7 实验笔记 · 从参数到可审查的 USD

按顺序阅读了 0.4 geometry.cpp 的 Far/IGL 约束、0.5 kernel 对照、SDK 里的 topologyDescriptor.h、primvarRefiner.h、rtcore API、UsdGeom mesh/basisCurves/primvar 以及实际 usdrecord 和 0.6R.1 host。最终以已锁 Python 3.12.16 与动态库下的最小探针为证据。见 [API 示例](../sdk/GEOMETRY_SDK_API_REFERENCE_0_7.md) 和[测试指南](../sdk/GEOMETRY_SDK_TESTING_GUIDE_0_7.md)。

- profile 的首点决定纵缝。四段圆弧各有九个采样点，直线各保留十一个内点。凸轮廓投影需检查每条有向边的全部顶点半平面。最初选择最大面积耳留下共线末端，shapes1 报 ZERO_EAR（E04）。改为取最小的有效正面积耳，避免吃掉对侧所有转折。shapes2 和 final-reference 保留 80 个点。开放网格不会获得体积。
- 旧几何项目作者和相对路径可以核验，未找到可靠提交或独立再分发许可。本轮只在旧环境读取和调用旧函数，依据点序、弧采样站、调和网格迭代和解析场合同独立实现，不向候选导入旧包。四边面 refine 每级保持原点前缀，Far 的均匀插值不满足这一条件。USD 对应 edgeOnly，默认 edgeAndCorner 会改变角点行为。禁止给已烘焙结果再次设 catmullClark。
- 首次 history 复核将旧校验器的绝对根传成相对路径（E12），修正根后 history2 和 history-after 都通过。build1 误选系统 CMake 3.22（E02），改为已锁 3.31.10。native1 的文件身份检查拒绝 SDK 自带的 TBB SONAME 链接（E12）。只允许该链接在根内解引用，逐文件核 SHA 和 maps。native3 另为 RTC 共用顶点缓冲留出尾端读取空间，最终链接移除工作树绝对 RPATH。
- py1 的射线起点落在上方物体底角，平行于两个包围盒上界。开启 RTC robust 后 py4 返回 t=0，原测试忽略了起点表面（E05）。保留起点零距离断言并明确 near=1e-5 检验第二个表面，py5 仍漏检上界（E11）。将受影响批次作精确半周旋转后两项均通过。没有扰动方向或扩大容差。py6、py7、py8 和 final-values 包含回归。小随机样例另解 3×3 线性系统验证重心和距离。一般浮点掠射仍有边界歧义。
- phys1 的基础层可写，旧 closure 防护正确拒绝（E12）。创建后置只读，再由原 adapter 组合和独立重开。unknown 与 synthetic-test 两组均保留，显式 2 kg 和均质惯量不外推到沙发。负测畸形层直接被保护路径拒绝。
- window01 的原生事件入口没有 __file__（E12）。终止该次自己的测试窗口，改为用经核验的 Context 获取实验目录。window02 和最终 screenY/Z 经正式 Qt 事件与 native switch 检查。固定相机投影用完整理想外包盒，圆角边缘导致约 4.28 像素差异，保留原 5 像素门槛。
- assets1 的 Storm 默认精度显示原始笼，Cycles hostRefine 显示光滑表面（E09）。记录默认帧并显式设置 recorder.SetComplexity(1.2)，保持几何相同，比较控制笼与二级 bake 的投影。assets2 还将小样包边位置向外调 6 mm 避免埋入壳面。320×180 下不能从单像素推断独立缝线质量。IoU 只作当前小样描述，未宣称全场景几何等价。

所有首次退出码、stderr、后续复测和原图留在本机实验目录。用户主工作树未参与源码写入。未测试大场景、多用户锁、自动裁缝或生产渲染质量。
