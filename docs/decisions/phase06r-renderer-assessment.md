# ADR 0.6R · Limited，待用户决定

建议将原版 Cycles Hydra 7c48cb71 与当前 26.11.1 SDK 的独立 Worker 作为唯一 DCC 路径追踪候选。CPU 只作为明确请求的基础路线，CUDA 先做每种 GPU 架构的离线编译和验证。保留 Storm 编辑预览与 Genesis 原生观察。没有足够理由增加 OVRTX。本机证据见[能力表](../architecture/RENDER_BACKEND_COMPATIBILITY_MATRIX.md)。

**采用边界**。只接受已核验的 Mesh、PreviewSurface、单位、相机、时间和灯光配置。原始远光在 Cycles 中过暗，需显式 renderer 层。原生几何、运动模糊、完整材质、分割和动态深度均有缺口。禁止将未验证的设备、pass 或烘焙转换标成原生支持。GUI 内嵌和发布暂缓，避免把 OIIO、OCIO、Qt、Python 及 ABI 风险带到编辑器。

**物理路线**。保留本地原版 Genesis + Quadrants 为 Limited 首选。定制版兼容同一代表帧，两项诊断补丁继续单列，生产是否常驻取决于诊断收益与升级成本。Newton 作为有独立轨迹和变形证据的备选。历史 240 Hz 的 Genesis 穿透约 19.92 mm、Newton 约 4.79 mm，渲染成功不改变该比较。工程碰撞精度、关节、软体、授权和跨平台需补验。小数据优先普通求值，批量收益明确后再考虑 GPU 驻留或 SceneIndex。当前不得宣称零拷贝。

**进入下一阶段前**。需用户确认是否按上述范围保留单一渲染和求解候选，或暂缓。另可批准一次独立源码整合，按提交筛选根构建文件、src、third_party、必要工具及许可证，排除示例、网站和 LFS 二进制。记录上游树、筛选树、依赖 pin、编译器和 ELF。新隔离分支 squash 导入 third_party/cycles，编译适配放仓库外层，补丁独立提交，验证更新冲突与回退、重建、设备拒绝和本轮图像矩阵。未获许可前不改变现有上游注册。商业分发还需完整 NOTICE、CUDA 及平台评审。
