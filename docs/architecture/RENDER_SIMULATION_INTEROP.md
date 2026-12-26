# 仿真与渲染交接

- OpenUSD 保存可编辑的世界。仿真进程拥有每步状态、动作时限、接触及观察。模型由有版本的投影产生，不能把相同 revision 当作相同 solver。0.6R 仅支持已审核盒体。动态刚体路径为 /World/Props/LightBox、HeavyBox，渲染只取 Visual 和地面，排除 proxy/guide。
- 先在原始 root 校验 handoff、A.review、完整 source closure、session、输出及 receipt，再复制并写 transfer.json。Genesis 三版先锁定 variant→manifest→build→native 及诊断 marker。Newton nt4 与 gs4 独立校验，均为 481×2×13 小端 FP32。step 0–480，dt=1/240，24 fps，取每十步，49 帧。位置与线速度 (x,y,z)→(x,z,−y)，xyzw→归一化 (w,x,z,−y)，角速度转换为度每秒。独立 SDK 重开比对所有样本、质量、边界和属性来源。刚体可见不代表穿透问题已解决。
- dynamic1 独立启动本地原版并附加 Rasterizer。真实步 0、80、240、480 在 step 后采集，采集前后状态相等。新 bake 单独保存，equivalent.json 证明其状态和运动层与已验证旧版一致。允许按内容等价比较对应图像，但不合并运行身份。原始 camera 为 (0,1.2,12)，朝 −Z，Y 向上，转为 (0,−12,1.2)，朝 +Y，Z 向上。焦距与孔径以舞台长度的十分之一为单位，比值决定投影。45、27×15.1875 在方像素 16:9 下对应垂直视角 19.15685°、裁剪 1 至 1e6。320×180 对齐用像素中心，上行起始。960×540 的焦距为 1600 px。遮挡按各帧 primId 实测，地面、轻箱、重箱对应感知 ID 1/2/3。传感 buffer 独立 NPZ，带 run、step 与时间，禁止塞入 USD customData。
- Newton 变形保持三角索引。cloth 和 softstiffdrag 的 241 步各取 25 个时间点。每帧重算 points、extent。未写显式法线，双面。Genesis 软体未测。
- Exec 只生成值。S0/S2 六级细分的实际宽为 1.833496 和 2.750244 m，原控制宽 2/3 m。Quadrants 另从真实 exec 与 ordinary 的四点 48 B 输入读取 XY 平面，验证输出 64 B 的 (-y+0.25,x−0.125,z+0.5,长度)。前三列做 quad，第四列只供校验。旋转导致宽度变化落在屏幕纵向。不能将这块四点 Mesh 与 4225 点 Exec bake 混称一个结果。
- 值缓存绑定请求和依赖代次，JIT 缓存绑定 build、device、job，typed 结果绑定输入与 schema，渲染缓存另绑定场景、相机、时间和 settings。控制循环不依赖 Cycles、模型或 AI 服务。只在受信任的阶段入口声明路径映射，未来自由 USD 项目由适配器提供稳定标识。
