# 0001 · Phase 0 七项集成决定

1. **源码**。为保护进行中的 Phase 4、5，OpenDCC 作为完整 squash 子树留在 integration/opendcc-phase0。其 [锁](../../../upstream.lock.yaml)独立于三个裁剪 Python 子树，保留所有上游声明，无补丁。合并前复验工作区与许可。
2. **构建**。上游使用 CMAKE_SOURCE_DIR 和安装包装器。独立 CMake 根和前缀，禁用 Arnold、Cycles proxy、模拟和动画引擎。显式传真实 USD_LIBRARY_DIR 和 Python3_ROOT_DIR，未绕开依赖检查。锁未闭合。
3. **ABI 和传输**。只跨进程传 JSON 与层引用。CLI 发起的一次调用只对应一个 Worker，超时结束子进程。单写者使用目录 flock、旧版本比较和同目录原子替换。GUI 不写此层。UndoStack 只管宿主命令，未来以提交前后的内容哈希和保存的层快照构造反向操作，未实现跨进程 Undo。
4. **SDK 和 GUI**。面板通过 QProcess 异步调用同一 CLI，只读和显式重载。主线程访问 Qt/Session。SDK 可独立使用。专用 Z-up 测试与 Blender 输入对齐，接入原 Y-up 世界时在资产引用根绕 X 转 -90°，验证方向、法线和尺寸，禁止隐式全局切换。
5. **Film IR 和 Scene IR**。项目清单拥有资产版本、场景依赖、序列、镜头剪辑、发布哈希及审批。USD 拥有坐标、几何、绑定、相机、灯光和时间采样。未来 benchmarks/01-aged-sofa 下 project.yaml 引用 assets/sofa/{recipe,geo.usdc,looks.usda,asset.usda}、scenes、shots，work 与 artifacts/reports 分离。发布需审批和只读哈希。本期不建沙发文件。
6. **Agent**。副导演用 Strands Agents as Tools，经 AgentRegistry.authorize、CodingAgentAdapter.invoke 和 Invocation 委派。task_id 是作业标识，request_id 区分一次尝试，Service 指定 worker/environment，timeout_ms、on_event、取消和结构化 Failure 沿用现有协议。仅按任务授予工作目录、工具和 ArtifactRef。DCC 入口供本地测试客户端，未授予真实模型或注入 Skills，SDK 细粒度函数不自动注册。
7. **渲染**。未来 RenderJob 必含 stage_ref 与哈希、timecode/frame 和 fps、camera、resolution、delegate、color_config、AOV 请求、预算和取消标识。RenderArtifacts 返回状态、时间、日志及每通道的路径、哈希、格式、色域、空间和单位。Beauty、Depth、Normal、Object ID 及未来 Motion Vector 逐项报告 unavailable 或 verified。本期仅验证 Storm sRGB PNG。HGR 不做模型训练或后端承诺。
