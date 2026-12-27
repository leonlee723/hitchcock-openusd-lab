# 从几何操作到原生入口

以本次 Cube 为最小可重放变更。先读[合同](WORLD_SDK_API_REFERENCE_0_6B_1.md)、[入口盘点](OPENDCC_COMMAND_MIGRATION_MATRIX_0_6B_1.json)和[权限](../architecture/OPENDCC_MANAGED_WORLD_POLICY_0_6B_1.md)。

1. 在 src/hitchcock/world.py 的 MANAGED、effective 和校验处跟踪 create_box@1。先写版本、单位、身份、角色、资源、错误与拒绝测试。目录升级保留旧目录摘要和未知项，禁止自动暴露工具。
2. 从 dcc/managed.py 的 derive 追到 box、verify 以及 world_store.py 的发布逻辑。以约束内的参数计算几何，检查组成结果和来源。界面只给参数。独立用 verify.py 读两套项目验证尺寸、位置、可见性及历史。新增算法沿用这一发布点，先证明 direct 客户端可用。
3. 在 experiments/world06b1/gui/bridge.py 检查原 QAction 的定位和连接替换，映射选中父级到 target。保留原生动作和显示方式，阻止旧槽自行写入。将异步提案交给 Session，审核期间冻结并复核上下文。[命令路径](../architecture/OPENDCC_WORLD_COMMAND_BRIDGE_0_6B_1.md)给出进程边界。
4. 高频拖动仅在[匿名预览](../architecture/OPENDCC_STAGE_SYNC_AND_PREVIEW_0_6B_1.md)更新。用同一 SDK 校验释放值。确认后按[历史规则](../architecture/WORLD_NATIVE_UNDO_REDO_0_6B_1.md)登记一项。测试取消、过期、竞争、重复确认和外部更新。
5. 按[复验路径](../../experiments/world06b1/README.md)运行真实入口与 direct 镜像，再生成两张清单。动态菜单或插件未盘点时默认禁用。未来 Agent 只获得额外审核后的窄语义操作，不能执行任意 Python、C++ 或点击脚本。

0.7 可按规模引入 libigl、OSD 或 Embree 并独立验证数值。0.8 先解决 sRGB 与颜色参考，再验证 MaterialX 真实图、PBR、灯光及相机。区分科学材料和视觉材质，未知数据保留，优先标准 USD。0.9a/b 扩展项目权限、Git、压缩及持久历史。0.9c 验证通用渲染、深度和运动模糊。0.9d–f 验证物理、传感器及控制。Phase 1 沙发与 Phase 2 Harness 另行实施。外部资产仍需审批。
