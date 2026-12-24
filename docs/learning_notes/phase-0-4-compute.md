# 从 USD 网格到独立计算，再回到 Storm

环境为本机 Ubuntu 22.04 x86_64。复现步骤在[实验目录](../../experiments/compute04/README.md)，结果与限制在[报告](../../reports/PHASE_0_4_REPORT.md)。以下路径均相对仓库根。优先读固定版本的实现和测试，最后以当前构建的实际行为确定调用方式。

## 历史代码提供哪些可验证的输入

在同级 Blender Lab 的 `src/hitchcock_blender_lab/dcc` 中，geometry、fields 和 material 的数值部分有不用 bpy 的入口。对照 `tests/test_sdk.py` 的六个函数，原虚拟环境下含参数化共 9 例通过。举例说，outline 生成 80 点的环，两圈放样得到 160 点、82 面，12 段回转得到 24 点、14 面。四控制点曲线在中点得到 (0.5,0.75)。refine_quads 两级保持原角点并产生 16 面，路径可定位 40 针。pressure_map 峰值为 1，90° 纹理旋转把 (1,0) 转成 (0,−1)。迁移要保留有向约定，不能仅比较形状。

`aging.py`、`damage.py`、`upholstery.py` 的参数、遮罩和路径处理可以与 `blender/` 的对象创建、材质节点及 Cycles 适配分别审查。Phase 3 的织线和 Phase 4.1 的破缝需要纹理尺度和边界关联，单一噪声图无法证明这些能力。[索引](../sdk/COMPUTE_EVIDENCE.json)按内容核对定义和测试位置，未运行项不提升历史状态。

## OpenDCC 与 pxr

读 `third_party/opendcc/src/lib/opendcc/app/core/{topology_cache,mesh_bvh}.cpp`。由内存 UsdGeomMesh 构造四边面，`cache.get_topology(m.GetPrim())` 再用 (1,0) 找反向边。四条边，重复查询得到相同缓存对象。射线由 (0.25,0,2) 朝 −Z 发射。MeshBvh 返回 hit 的 Z 约 1.19e−7，法向 +Z，X=3 时 miss。这一进程没有创建图形应用，仍加载 175 个不同 .so 路径。只有 6 个 .so 路径的几何进程更适合纯数值工作。路径计数包括动态加载器。

读 `opendcc.usd_editor.common_cmds` 包的 create_mesh.cpp 和 assign_material.cpp。WorkBench 的 `cmds.create_mesh("Grid","plane",u_segments=3,v_segments=2,...)` 生成 (3+1)(2+1) 个点，6 个四边面。assign_material 由当前 Session 写入匿名层，Undo 后无绑定，Redo 恢复。E03 初次直接比较 Python schema 对象失败，应检查 ComputeBoundMaterial 返回对象的有效性和 GetPath。编辑命令有隐式目标，不能在普通计算进程代替显式 writer。

读 `.lab/src/usd/pxr/usd/usdGeom/{wrapPointBased,mesh,primvarsAPI}.cpp` 和 usdShade/materialBindingAPI.cpp。E02 初次把时间传入 ComputeExtent，绑定实际接收点数组。用 `UsdGeom.PointBased.ComputeExtent(points)` 核对已有 extent，用 `mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default())` 明确坐标。Mesh.ValidateTopology 只解决部分索引问题，仍需验 finite、零面积、绕序、插值和连接。读取 R1 前先校验 Gateway 返回的闭包，读取后将每一层禁写。由 GetUsedLayers 检查实际组合。

## libigl、Eigen、OpenSubdiv

读 `.lab/studio-deps/src/igl/tests/include/igl/{boundary_loop,per_face_normals}.cpp`，对照 include/igl 下同名实现、parallel_for.h 和 default_num_threads.cpp。boundary_loop 取所有环的重载，避免只得到最长环。Eigen::MatrixXd 是 N×3 double，MatrixXi 是 2F×3 int。Vt、Eigen 的底层排列和寿命各自独立。按行显式复制，面 (a,b,c,d) 映射到 (a,b,c)、(a,c,d)。法向为归一化叉积，模长误差 <1e−7，退化时库可返回零向量，所以先拒绝。此拆法只验证规则凸四边形。孔洞、多环、非流形、任意 n-gon 和切线空间均待测。

读 `.lab/src/osd/tutorials/far/tutorial_1_1` 和 opensubdiv/far/{topologyDescriptor,primvarRefiner}.h。Far 描述器引用点面计数、索引和折痕数组，调用期间要保持存储有效。建立 Catmark、EDGE_ONLY refiner，RefineUniform 指定级别，每一级先分配新点，再 Interpolate，新面用 GetFaceVertices 读取。一级开面 9 点 4 面，角点按 (6P+L+R)/8 得到 (−0.75,−0.375,0)。立方体 26 点 24 面，底圈四条边 sharpness=10 使底角 Z 从平滑的 −5/9 变为 −1。

E05 六级网格的首点和包围盒极值不在同一顶点。一级边中点不动，从第二级起半宽依次缩小 1/16、1/64 等，六级半宽为 0.916748046875。面积比约 0.678，和同机位蓝色样本比例相符。此处产物为离散面而非极限曲面，写 none 防重复细分。若保留可编辑控制笼，应另测 USD catmullClark 及 creaseIndices、creaseLengths、creaseSharpness，由渲染器求值。现有例子不证明面角 primvar 已被插值。

## Embree 和并发

读 `scripts/unified/probe/stress.cpp` 及 `.lab/h/embree/include/embree3/rtcore_scene.h`。共享 FLOAT3 顶点和 UINT3 索引在 RTCScene 释放前必须有效，尾部保留额外可读空间。建立几何与场景后 rtcIntersect1 更新 tfar。48×48 网格的 4,608 个三角形上每轮 48 条射线应全部命中，距离 2，误差 <1e−6。实际 240 轮。MeshBvh 在不同小样本上核相同数学平面，不能据此比较吞吐。

PXR_WORK_THREAD_LIMIT 不是 libigl 的线程开关。IGL_NUM_THREADS 由默认线程函数缓存，所以按进程隔离对照。每 0.5 ms 抽样 /proc 的线程数只是观察下界。相同几何九次散列一致，不证明所有平台浮点可逐字节重放。

## MaterialX 与真实消费

OpenUSD `.lab/src/usd/build_scripts/build_usd.py` 选 1.39.5。读 `.lab/compute04/materialx-1.39.5/python/MaterialXTest/main.py`、libraries/stdlib/stdlib_defs.mtlx、libraries/bxdf/standard_surface.mtlx 及 MaterialXCore 和 MaterialXFormat。通过 loadLibraries 载入定义，setDataLibrary 保留短文档，writeToXmlFile 后用新文档 readFromXmlFile 并重复 validate。无自定义 namespace。float noise3d 作为 mix 的浮点系数，fg/bg 均 color3，再连接 standard_surface.base_color 和 surfacematerial.surfaceshader。把 base_color 指向 Missing 必须得到 Invalid port connection。此处只测文档和类型。

USD 侧对照 usdMtlx/{overview.dox,reader.cpp,utils.cpp,CMakeLists.txt}、testenv/testUsdMtlx{FileFormat,Discovery,Parser}.py、GraphlessNodes.usda、usdShade/wrapInput.cpp 和 pxr/imaging/hdSt 的 CMakeLists.txt、testenv/testHdStMaterialXShaderGen.cpp。Sdf 文件格式、Sdr 定义发现、相对引用、输出绑定和着色器生成各有独立失败点。沿 `outputs:mtlx:surface` 查源，GetValueProducingAttributes 可穿过图接口。Material schema 自带通用输出声明，检查有无通用连接比检查属性存在更准确。原生 USD 的 E09 负对照实际未发现格式和节点。

Storm 用 usdrecord 的 GL 上下文与 UsdAppUtils.FrameRecorder。锁定相机、面、光、绿色 displayColor、840×480、sRGB 和 HdStormRendererPlugin。取内部 26×10 网格分析主色和标准差。只有渲染器真实响应红蓝变化，且红色噪声与仅幅度为 0 的对照有可测差异，才支持本例图消费的结论。PreviewSurface 单独作对照。结果见 C48。

## 来源与维护

- 归档、实际使用的头文件和许可摘要见[原生清单](../../reports/phase-0-4/native.json)。libigl v2.5.0 从 studio-sources.lock 的 codeload 包取得，所用头按 MPL 2.0，保留文件声明。未使用 copyleft、restricted 或 GPL 可选模块。Eigen 3.4.0 来自 studio-jammy.sha256 中 Ubuntu 3.4.0-2ubuntu2，Eigen3::Eigen、EIGEN_MPL2_ONLY。检查 Debian copyright 中各子目录例外。两者为头文件，升级要复编消费方并重查 Ninja 实际依赖。
- OpenSubdiv v3_6_1 来自 scripts/sources.sh 和 environments/sources.sha256，保留 Modified Apache 2.0 LICENSE.txt 和 NOTICE.txt。使用原 SDK 的 libosdCPU.so。Embree v3.13.5 由 scripts/unified/prepare.sh 从 RenderKit/embree 取，归档在 runtimes/qt6.sha256，Apache 2.0，保留 third-party-programs*.txt。核统一 oneTBB 2021.12.0 的 LICENSE.txt 和接口 12120。不能误用 Jammy 候选包 3.12.2。
- MaterialX 的 PyPI sdist 与 cp312 manylinux wheel 单独锁 hash，wheel 仅在独立进程载入 PyMaterialXCore 和 Format，C++ 从 sdist 编出共享库。检查两份 Apache 2.0 LICENSE 和 THIRD-PARTY.md。区分 pybind11 的 BSD 条款、PugiXML、Glad、TinyObjLoader、Cgltf、StbImage 等各自声明与可选示例资源。未用外部示例素材。RenderGlsl 构建需 X11 Xt，使用校验过的 libxt-dev 1.2.1-1 本地头和现有系统运行库，见 xt/usr/share/doc/libxt-dev/copyright。候选不随发行包分发。
- 更新时先确认锁定源码对应版本、选项、许可证、第三方通知和上游修复，再用独立目录复建，核实际映射、标准库、负例、几何、图像和兼容性。开发机检查不代表商业授权，正式分发前单独审核 Qt、驱动、wheel、修改源提供义务及所有再分发条款。本期未接受商业条款。
