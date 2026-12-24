# 第一批创作能力的来源与取舍

## 查一项历史需求

从[迁移矩阵](OPENUSD_MIGRATION_MATRIX.md)或[登记表](CAPABILITY_REGISTRY.yaml)找到 ID。以 `geo.mesh.refine` 为例，在[关联索引](COMPUTE_EVIDENCE.json)查到 seam，再看下表。原测试要求保留旧顶点和缝线索引，Catmark 会移动角点，不能直接替换。这个区别影响缝线定位，也解释了为何细分探针成功仍需保留原算法。

- 登记表按 ID 提供 name、domain、description、case、phase、module、entry、source、interface_version、inputs、outputs、constraints、dependencies、tests、limitations 和原 verification。索引只记录追加证据。line 和 test_lines 是对应源码、测试列表顺序的行号。source_files 为相对 Blender Lab 的 SHA-256。gaps 对应原 gap_index 中的需求号。空数组表示未关联，未凭空补号。
- `source_replay` 指本次在原 Python 环境实际跑过的测试。只检查符号不算运行。component 指[报告](../../reports/PHASE_0_4_REPORT.md)中的 Gate，PARTIAL 仅表示相关的 USD 子操作已跑过。所有历史接口与 OpenUSD 的完整等价性均为 NOT_RUN。源项目 portable 可优先适配数值逻辑，blender 需重做适配，recipe 保留案例参数和验收，research/gap 只保留需求。
- 版本、许可证文件与 ABI 以[原生证据](../../reports/phase-0-4/native.json)和[学习记录](../learning_notes/phase-0-4-compute.md)为准。旧仓没有可验证提交，代码跨仓拷入前另核来源和授权。本期未复制其实现。下表列出阶段建议和**尚需**通过的检验。

## 由需求决定后端

|decision|优先级与阶段|首选来源、备选及理由|剩余风险和验收|
|---|---|---|---|
|assembly|P0 0.9 → 1|提取 sofa.py 的尺寸联动和部件键，用 UsdGeom.Xform 和相对引用组织。分组命令仅供交互|座数改变后缝宽、包围盒、脚底与独立 override 均可回读，非法尺寸拒绝|
|form|P0 0.7，交互曲线 P1|geometry.py 的 outline、bezier、loft、revolve、padded 先适配。扫掠需独立标架，UsdGeom.BasisCurves 只描述曲线|凹截面、端盖、自交和环接缝，核尺寸、镜像、绕序和正体积|
|seam|P0 0.7|保留 refine_quads 和 stitches 的路径映射，曲线转折处再评估平行移动标架。计算后可写 BasisCurves|边属于原网格、路径连续，重新采样后针距与左右朝向一致，绑定不得漂移|
|field|P0 0.7|fields.py 的 ease、pressure_map、ridge 先作普通函数，再在局部坐标变形。交互 sculpt 延后|固定边界、幅值、坐标和衰减，核未选点不动及无翻面。格架变形需另测|
|mesh|P0 0.5 → 0.7|USD 读写，IGL 做边界和法线，Embree 做射线。validation.compare 保留数值对照，UI 可用 TopologyCache|多环、非流形、混合多边形、面角 UV、负缩放和单位转换，逐项校验回读和原面映射|
|subdiv|P0 0.7|OSD Far 可离线生成确定点序，需要轻资产时保留控制笼与标准 crease|两种路径分开测边界、半锐折痕、面角插值及不同渲染器，防二次细分|
|uv|P1 0.7 → 0.8|material.py 的 rotate、project 和 upholstery.py 面板逻辑优先，写 PrimvarsAPI，UV Editor 仅备选 UI|接缝拆点、单位、方向、拉伸、面积和 texel 密度，比较网格重排前后|
|shade|P0 0.8|UsdShade 绑定和 PreviewSurface 基础，MaterialX 用独立图路径。保留各自 render context|材质子集、相对依赖、错误节点、图参数与真实像素都需复测|
|cloth|P0 0.8 → 1|保留 validate_fabric 与织线参数，分解 yarn、weave 和木纹为可验证图。Preview 只作基础对照|毫米周期、经纬方向、反射、细绒、凹凸和轮廓位移分别评估。禁止用噪声替代编织验收|
|wear|P0 0.8 → 1|aging.py、history.py 的状态与分布先作数值场，图消费遮罩，纤维几何交 0.7|seed 重放，接触区、日晒、污渍边界和遮罩范围，近景看重复和尺度|
|damage|P1 1|damage.py 保留事件和参数。断线、松纤维、内层露出用独立几何与局部图，禁用原 bpy 写入|只改变指定缝段，检查交叉、露底和局部绑定，损伤前后有近景对照|
|asset|P0 0.6 → 0.9|复用只读 history 与闭包摘要，设计生成层发布。原 ingestion 和 provenance 仅作需求|版本冲突、失效引用、来源、迁移、回退和导演层保留。当前 v2 不接大层|
|shot|P2 0.9 后|提取 production.py 的链接和锁定意图，用 Sdf 层和引用组织|跨镜版本冻结、更新和依赖环检查，尚无事务实现|
|set|P1 0.9|用 Camera、DistantLight 和 PointInstancer 等标准描述，布局和树形生长需另外的采样算法|视锥、曝光、实例掩码、碰撞和照明可复现，环境无外部资产|
|review|P1 0.9 → 1|独立 Storm 诊断图与数值摘要，保留 critic.py 的评审需求，时域另测|固定相机、颜色管理和样本区域，分解、线框、跨帧漂移与人工近景审核|
|render|P2 渲染专项|原 cycles.py 仅作需求。Storm 预览和离线渲染分进程记录，GPU 失败不得自动降级|核设备、采样、版本、序列缺帧、失败退出及不同委托的可比边界|
|motion|P2 专项|UsdSkel、时间采样和体积描述可另审，布料、刚体及粒子仍需独立求解器|关节和权重、穿透、缓存确定性、时间码和跨帧稳定性。未引入求解依赖|

## 新候选与运行条件

以下短名只用于审计。精确路径以仓库根为起点。OpenDCC 取 `third_party/opendcc/src`，core 对应 `lib/opendcc/app/core`，包名 P 对应 `packages/opendcc.usd_editor.P/lib/opendcc/usd_editor/P`，实际相对路径见源码与 CMake。编译单元数量来自真实 compile_commands，开关与安装目录交叉核验。未开放的编辑包沿用冻结构建的裁剪范围，没有重新打开整组 UI 依赖。未发现可独立使用的同名 Python BVH/拓扑包装，本次直接链接已导出的 C++ 接口。

|审计 ID|源码与输入 → 输出|实测与决策|
|---|---|---|
|DCC.Topology|core/topology_cache.cpp，get_topology(Prim) → face_starts 和 edge_map|C42 PASS，已编入，重复命中与反向查边。Qt 动态依赖，工作台 P0，独立 Worker 首选 IGL|
|DCC.Query|core/mesh_bvh.cpp，MeshBvh::cast_ray → 点和法向|C46 PASS，原生进程无 QApplication，仍加载 Qt、USD、Embree。交互拾取可用，批量射线首选独立 RTC|
|DCC.Adjacent|core/half_edge_cache.cpp 的 get_half_edge、point_cloud_bvh.cpp 的 get_nearest_point/get_points_in_radius、selection_list.cpp|各编入一次，NOT_RUN。P1 邻接、最近点与选择转换候选，仍需核时间采样、失效与 Session|
|DCC.Command|common_cmds/create_mesh.cpp、assign_material.cpp，cmds.create_mesh、assign_material → 当前层和 Undo|22 单元，已安装。C42 PASS 的参数见 GUI 探针。必须有 Application 当前 Stage 和 Undo，上层 UI 使用，headless 用 UsdGeom 和 UsdShade|
|DCC.Scene|common_cmds/{create_prim,create_material,group_prim}.cpp，cmd_syntax、execute；common_tools/viewport_select_tool_context.cpp|命令构建，工具 17 单元。具体三个创建/分组命令 NOT_RUN，原 smoke 拾取已测。P1，核父路径、编辑目标、选择和 Undo|
|DCC.Brush|sculpt_tool/sculpt_functions.cpp 的 sculpt、sculpt_strategies.cpp、mesh_manipulation_data.cpp 的 update_geometry/update_extent|OFF，0 单元，NOT_RUN。P1 可研究点数组内核，策略绑定 Undo 和交互，局部变形先用 field|
|DCC.Curve|bezier_tool/bezier_curve.cpp、bezier_tool_context.cpp，手柄 → 曲线|OFF，NOT_RUN。P1 交互，参数曲线先用原 bezier 数值采样|
|DCC.UV|uv_editor/uv_tool.cpp、uv_editor_gl_widget.cpp，UVEditorGLWidget → 变换命令|OFF，NOT_RUN。P1，面板投影不依赖 GL 编辑器|
|DCC.Paint|paint_primvar_tool/{paint_primvar_tool_context,mesh_manipulation_data}.cpp 的 draw_in_mesh、falloff_function；texture_paint/texture_painter.cpp 的 exec_paint 与 igl::boundary_loop|均 OFF，NOT_RUN。P1，Viewport 和纹理绘制延后。通用边界走 IGL，衰减写 primvar 另测|
|DCC.Instance|point_instancer_tool/tool_context.cpp，PointInstancerToolContext::compute_scale|OFF，NOT_RUN。P1，用 PointInstancer 表达结果，布点与缩放独立验证|
|DCC.Graph|material_editor/model.cpp 的 MaterialGraphModel::from_usd_path 和 shader_node.cpp|NODE_EDITOR OFF，NOT_RUN。P2，仅图编辑器，生成用 MX|
|DCC.Later|packages/CMakeLists.txt 与 CMakeCache 中 DCC_BUILD_ANIM_ENGINE、EXPRESSIONS_ENGINE、HYDRA_OP|主开关 OFF，NOT_RUN。子项 ON 不等同引擎可用。P2 再查绑定与求值|
|USD.IO|.lab/src/usd/pxr/usd 下 sdf/layer.cpp、usdGeom/{mesh,pointBased,primvarsAPI,xformable}.cpp、usdShade/materialBindingAPI.cpp。Stage → 有类型数组、变换和绑定|C49 PASS，P0。Python pxr 和原 SDK 可脱离 GUI。Gf 变换和 Vt 数组不承担拓扑修复|
|IGL|.lab/studio-deps/src/igl/include/igl/{boundary_loop,per_face_normals}.h。Eigen 三角矩阵 → 环和单位向量|C44 PASS，P0。CPU，无 Qt。P1 另测修复、曲率和重采样，本次均 NOT_RUN|
|OSD|.lab/src/osd/opensubdiv/far/{topologyDescriptor,primvarRefiner}.h。控制点和面 → 指定级点和面|C45 PASS，P0，CPU。无 limit surface 或 face-varying 验收|
|RTC|.lab/h/embree/include/embree3/rtcore_scene.h。rtcIntersect1 → hit 与 tfar|C46 PASS，P0。依赖统一 TBB，重建与更新成本另测|
|MX|.lab/compute04/materialx-1.39.5/source 下 MaterialXCore/Document.h 和 MaterialXFormat/XmlIo.h。节点 → .mtlx|C47 PASS，P0。真实 USD 与 GPU 消费分别看 C48b、C48c。无自动材质转换|

## 旧沙发验收起点

历史 `benchmarks/aged-sofa/reports/PHASE_1_REPORT.md` 的 14 Mesh、34,984 顶点、34,684 面为参考规模。三座宽深高 2.200 × 0.900 × 0.850 m，座冠 0.450 m、扶手顶 0.650 m、两道净缝各 9 mm。Z-up 参考应按右手系转为 Y-up，例如 (x,z,−y)。0.7 先验闭合、镜像、正体积、软包四边面和后倾 10°，0.8 以织线参数验证材质，再叠加磨损。0.9 核稳定部件路径、复现和回退。Phase 1 用相同视角核轮廓、包边和细节，保留人工验收。参考面数不作为拓扑等价的充分条件。
