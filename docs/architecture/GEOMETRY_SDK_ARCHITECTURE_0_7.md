# 0.7 · Geometry SDK 架构与边界

[初始 ADR](../decisions/phase07-geometry-sdk.md) 和 [预登记计划](../../reports/phase-0-7/test-plan.json) 先于实现冻结。保留 0.6B.1 本机单用户、明确合成授权和 LIMITED 的边界。UI 是程序化调用的另一种输入端。

## 数据流

1. world.effective(geometry=True) 的 geometry 视图与 resolve 使用 provider.functions 的确切函数白名单，CapabilitySpec 从函数签名导出。World v3 validate 另外要求五个 world.* ID。旧 catalog v1 与缺口编号原样读取，没有把历史记录变成已验证 provider。Context 是可信本机值合同，revision 由调用者标识，Stage 权限不来自这个值。
2. model 负责有限数组和稳定 ID，shapes 构造有序截面，topology 建立有向边及三角视图，edit 计算位移、索引属性和保守外包，kernels 负责 native 输入和进程身份。模型无 Qt 和 pxr 依赖。GIL、进程和现有项目隔离均不构成安全沙箱。
3. libigl 的 boundary_loop 与 per_face_normals 只接收预验证三角数据，矩阵由 Eigen 3.4.0 建立。OSD 使用 Far::TopologyDescriptor、Catmark、VTX_BOUNDARY_EDGE_ONLY 和 PrimvarRefiner，每级按 Far 输出序。无 UV 细分、无通用绑定迁移。线性 refine 单独按无向边字典序补点，再按面序补中心，每个角展开一个四边面。
4. 单次 RTC 将同一局部 frame 下的对象拼成三角视图，按源三角区间还原部件与原面。每批重建，不缓存。对沿上界的轴平行射线分组做行列式 +1 的符号旋转，同时变换几何和射线，法线逆变换。RTC intersect 和 occlusion 同范围交叉核对。没有 nearest-point、CCD 或全局相交证明。
5. dcc/profile 仅在两个新增操作延迟加载已锁 NumPy，检查树摘要、版本和来源。geometry/usd 写入调用方的新匿名层或未发布测试 Stage。历史 SDK 的入口、ABI 与二进制保持原样。几何 Python、CMake、C++ 和 native lock 均参与 world.identity 的源码摘要。新 grant 仅在本轮合成目录签发。libosdCPU、libembree3、TBB 与子进程 ELF 在调用前核摘要，执行后核实际映射。
6. 交互与 direct 均通过 Session、gateway、WorldProject。derive 绑定批准父路径、目标、版本、closure、源 MeshData 摘要和操作。verify 用源层重新求解，逐项读回新层和 composed 值。UI 不计算点或私自保存 Stage。提交前核身份、审批范围和预期版本，发布沿用同一 CAS。恢复指向已批准的原始层文件集合。确认丢失后用手势 ID 核 receipt，重试同步不重发写请求。
7. 已批准的 managed fixture 与独立中型研究场景分离。后者没有发布权。对同一个只读 USD 分别运行 Storm 与已冻结 HdCyclesPlugin CPU；旧白名单、preflight 和历史缓存未追加样本。新派生场景有独立 preflight、文件摘要、命令、实际映射和 AOV。Support 的 MeshData 摘要在渲染输入、保守 box 和旧物理验证器读回之间保持一致。静态碰撞要求显式 CollisionAPI、proxy purpose 和不可见设置。未知质量保持 unknown。

## 扩展成本

纯计算数据只驻留内存。分离进程避免 ABI 混装，但序列化、重复验证和每次启动的成本显著。把参数和摘要放入项目审批，避免大数组跨 UI 传输。后续若启用持久 worker、细分属性转移或任意项目读写，须另验缓存失效、重启、信任路径和编辑归属。上游 subtree 与旧 SDK 均未改动。OpenDCC 插件取舍见[复用矩阵](../sdk/OPENDCC_GEOMETRY_REUSE_MATRIX_0_7.json)。

后续材料层应使用稳定对象路径、geometry 摘要、local frame、插值和显式 st 索引。不要假设 st 唯一、无重叠或每顶点一个值。烘焙件禁止再次细分。渲染色彩空间、深度标定和物理材料来源需要独立验证。
