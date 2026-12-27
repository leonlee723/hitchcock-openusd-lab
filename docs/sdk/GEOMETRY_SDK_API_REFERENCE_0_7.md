# Geometry SDK 0.7.0 · Linux 本机候选

## 调用

在候选源码根执行，使用已核验的 3.12 环境。构建及环境见[重放指南](GEOMETRY_SDK_TESTING_GUIDE_0_7.md)。普通计算无需导入 pxr、Qt、bpy 或设备运行时。发行包的独立部署未验证。

```sh
PYTHONPATH="$PWD/src:$PWD/.lab/h/runtime" OPENBLAS_NUM_THREADS=1 .venv/bin/python -B - <<'PY'
from hitchcock import world
from hitchcock.geometry.provider import Context, invoke
from hitchcock.geometry.kernels import SpatialQuery
ctx = Context("fixture7")
def run(op, **params):
    name = "geometry." + op + "@1"
    assert not world.resolve(name).tool
    return invoke(name, ctx, **params).value
assert len(world.effective(geometry=True)["schema"]["geometry"]) == 22
p = run("outline", width=1., depth=.6, radius=.1)
m = run("loft", profile=p, sections=[[0,0,0,1],[0,0,.2,1]])
m = run("chart", mesh=m, mode="profile", ring=80)
print(m.digest, run("analyze", mesh=m).volume)
q = SpatialQuery(ctx.revision, (m.digest,), [[0,0,1]], [[0,0,-2]])
print(run("trace", meshes=[m], query=q, revision=ctx.revision)["hits"])
PY
```

Context 的调用者指定不可变输入 revision 标识。固定 local.Z.RH.m、秒、米、右手、静态时间 0，seed 707，tolerance 1e-9。算法无随机输入。permission=derive 只允许本机可信 Python 调用，tool=false。Context 不赋予任何 Stage 读取或发布权。GeometryResult 记录 value、method、revision、elapsed 秒、输入参数摘要、identity、digest、provider=ordinary.cpu、version、status=unpublished 和未证明全局自交的警告。摘要排除 maps 及易变计时。方法同名直接 Python 函数仅供内部组合。正式调用按上例经 resolve 和 invoke。所有签名、缺省值、输出摘要、版本和旧 ID 双向映射见[运行时导出](GEOMETRY_CAPABILITY_MIGRATION_0_7.json)。逐项最小示例见 experiments/geometry07/test_values.py 的 test_discovery_and_reproducibility。

## 参数及返回

表内名称统一加 geometry. 前缀和 @1 后缀。输入均为结构化值，无路径、表达式或插件参数。points 为 N×3 有限 float64，整数索引从 0 起算。每个 MeshData 只含一个部件，part 是稳定标识，默认 Visual。faces 顺序和每面角序属于合同。所有 primitive 右手，polygon 默认 none。点和 UV 数组冻结。摘要包括点、面长、索引、st、baked 和 part。

|名称|输入与前置条件|输出和限制|
|---|---|---|
|meshdata|points, faces, part, st=(UV,indices) 或空, baked|MeshData，检查拓扑和已有 UV。拒绝重合、孤点、反向闭壳、非流形、非凸面|
|curvedata|points, closed, width 米|单条线性 CurveData，闭环不重复首点，lengths 累计弧长，tangents 为单位割线或相邻方向平分线|
|frame|points, axis Y/Z, mpu 1/.01, inverse, normal|SI Z 转 Stage，Y 用 (x,z,-y)，法向仅旋转，inverse 反变换|
|normal_transform|normals, 3×3 matrix|正行列式、条件数小于 1e5，逆转置并归一化，拒绝镜像|
|analyze|MeshData|TopologyReport，edges 对应原面和有向端点，adjacency 为面邻接，components、boundary、extent、area、volume、flat 及 smooth(mesh)。triangles 的 source 与 corners 为原面和该面局部角。开口体积 None|
|outline|width,depth,radius|XY 逆时针 profile。0 返回矩形四点，正半径小于最小边一半，80 点|
|bezier|单段 4×3 controls, samples 2–4096|含两端的离散 CurveData，t=i/samples。历史右端开区间取前 samples 项|
|loft|凸 profile, sections 行为 cx,cy,z,正等比尺度，caps,part|MeshData，z 递增。可不封盖。固定点序，不支持任意扭转或多轮廓拓扑变换|
|revolve|递增 z 与半径二列，segments 3–256,part|完整 Z 旋转，允许最后一个半径为零，唯一极点|
|frames|CurveData|每点一组行向量 U,V,T。最小旋转运输，反向拒绝，闭合接缝不保证零扭转|
|sweep|开曲线 path,radius,segments 3–128,part|封闭圆管，节长大于两倍半径，转角至多 90°，非相邻段包围球相交则拒绝|
|padded|width,depth,thickness,radius,edge,crown,part|全四边面壳体，edge 小于半厚及角半径，顶部额外隆起不超过厚度 1/4|
|field|kind,x,y,zones,asym,width,reach|ease 在 [0,1] 平滑饱和。pressure 累加最多 64 个 cx,cy,rx,ry,weight 高斯区，可能超过 1。ridge 输出两行有符号值和包络|
|deform|mesh,每点 mask 0–1,direction,amplitude|方向归一化，位移上限 0.25 m。边差分须小于边长 80%，拒绝翻面，保留 st 和点序|
|seam|mesh,隐式闭合 loop 顶点序列,pitch|边、面、CurveData、局部标架、等弧针迹采样和实际针距。针数取周长除针距最近整数，保留折角原路径，每针采 0.10/0.45/0.80|
|refine|四边 mesh,level,loops|线性前缀保点，faceSource、每级 midpoints、paths 和 mesh。缺边拒绝|
|chart|mesh, mode planar/profile,ring,angle 弧度|XY 包围盒归一化或按首环弧长与高度展开，端盖独立，底面翻轴保持正面积。绕中心旋转可超出单位方形，各片允许重叠|
|uv_metrics|有 st 的 mesh|三角 UV 面积之和、最大奇异值比和 UV 值数减点数。镜像或零面积拒绝|
|igl|mesh|libigl 边界环和逐三角面法向，原面编号，进程映射|
|far|四边 mesh,level,creases 每项为相邻顶点 a,b 及 sharpness (0,10]|Far Catmull-Clark edgeOnly，返回 baked MeshData。按 Far 层序，不承诺保旧点。禁止已有 st、重复 bake 或重复 crease|
|trace|1–16 个同一 frame 且 part 唯一的 meshes，SpatialQuery，revision|每批重建 RTC。query 绑定有序 hashes、revision、origins、directions、near/far 米，面向固定静态时间。命中返回 part、原面、三角及局部角、距离、重心、法向和遮挡，miss 为 None。方向自动归一，含起点时允许零。精确边上接受相邻面|
|proxy|单闭壳 mesh, kind box/sphere|ProxyData，中心、箱体全边长或球半径、源摘要、包含率、相对体积。保守外包，不提供真实接触、质量或材料|

## 资源与错误

每次 65,536 点、100,000 三角、256 角每面、128 个连通分量、2 级细分、单批 10,000 射线。生成截面组合另限 50,000 点。坐标绝对值至多 1000，厘米读回对应 10 m。使用数值数组及有界结构，原生输入和输出各小于 32 MiB，子进程地址空间 2 GiB。64 MiB 是原生两向数据预算，Python 容器实际内存另计。Context 最长 30 秒，入口和交付前协作检查 cancel 与时间，单次原生进程超时 30 秒，不能抢占正在执行的 Python 内核。测试外层另设 timeout。无通用自交证明，非平面四边面仅在两三角方向一致时接受。没有闭合扫掠、任意蒙皮、拓扑时变或通用读取外部 USD 的权限。

错误包括 ValueError 的 BAD_FACE、OFF_MESH、UNSUPPORTED_REFINEMENT、NATIVE_IDENTITY、RESOURCE_LIMIT 等，参数绑定错误 TypeError，原生超时 TimeoutExpired。World 拒绝以 Failure.code 或协议错误返回。失败不产生发布权。Stage 层只允许原 managed 合成任务，64 KiB wire、单操作、40 层及单层 256 KiB 不变。

## 两个受管写入口

create_profile_mesh@1 在授权父 Xform 下接收 target、size=[局部宽,深,高]、center=父空间 Stage 轴的米值和 radius。边长 0.05–3 m，角半径至少 .005 m，严格小于较小横截面半边减 .001 m。生成 Xform/Visual、displayState、160 点 82 面、uniform 法向和带缝 faceVarying st。deform_mesh@1 使用 target、source=当前 Visual 的 hitchcock:geometry SHA、delta 米。上环 80–159 加高，底部不动，单步绝对值 1e-5–.25，累计绝对值不超过 .25 和初高的 60%。重生成已登记 recipe 验证旧几何，仅覆盖点、法向、extent 和 provenance。仅支持该原生合成 profile，拒绝目标已有其它属性、非标准变换和外来绑定。

两者只经 Session.review → 人工确认 → Session.confirm → receipt。见 experiments/geometry07/session.py 的可重放测试审批。取消不发送 confirm，结果未知先按 gesture 核对历史，禁止自动重发。UI 选择同一对象后使用 Loft 和 Lift top，输入单位为米。复杂变形没有逐帧预览。新写操作不直接作为独立 wire 请求，不修改 world.inspect 等既有五个 capability ID。

正式研发运行时和复验命令见 [0.7 Runtime Guide](GEOMETRY_SDK_RUNTIME_GUIDE_0_7.md)。
