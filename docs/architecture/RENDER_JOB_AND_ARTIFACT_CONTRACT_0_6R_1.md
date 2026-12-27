# RenderJob / Artifact · 0.6R.1 增量

调用方固定 SDK、host、插件、内核、采样、场景层闭包及 receipt，按工作目录和任务名隔离。使用组合后类型、光源有效值和 authored 标记预检，排除 guide/proxy 和 PhysicsScene。白名单之外的着色节点、端口或缺失纹理必须显式拒绝。EXACT_NATIVE 仅说明测试未触发已知结构障碍。EXPLICIT_ADAPTER 还包含依赖外层覆盖或多文件输入的测试，应查阅 mapping 和实际层，不自动等同于三角化。UNSUPPORTED 仅可记录 DIAGNOSTIC_ONLY，所有请求 publish=false。未知功能在产品入口保持 UNVERIFIED。

独立进程排队、准备、执行、取消或超时，成功时以临时文件原子发布 complete.json。检查进程组回收、输出大小、finite、请求闭包、设备、通道格式。完成回执只说明缓冲区满足读取要求。另按光照意图、投影和色彩 oracle 判断能力。DARK 需结合预期判别。不能把原生丢失的对象、实例 ID 缺失或材质退化当作验收成功。

原始数据按小端行连续存储，左下为原点，分析时翻转到左上。Beauty 为 float32 RGBA，保留大于 1 的线性值，alpha 不参与亮度。未启用 OCIO，曝光 0，预览按 clip(RGB,0,1)^(1/2.2) 乘 255 后截断。该图仅供查看。depth 为 float32 相机轴向距离（本组每单位 1 米），normal 为 float32 世界 XYZ，primId 和 instanceId 为 int32。用解码表和前景 mask 排除背景，禁止以背景 depth 判物距。相机主用 45/27 水平焦距孔径比，垂直孔径 15.1875，成像比例 16:9。焦距与片门取 USD 的十分之一场景单位，focusDistance 和 clippingRange 用场景单位。场景 24 fps，刚体每 timeCode 10 个 240 Hz step。实例选择、跨渲染器精确深度、运动向量和 Cryptomatte 未获支持承诺。
