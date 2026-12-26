# Simulation Adapter 候选合同

实测实现为 sim.py、genesis_adapter.py、validate.py、pack.py 和 bake.py。仅 Linux 本机可信测试夹具。版本化 schema 不能单独证明数据可信。

| 身份 | 已实现的数据 | 后续要求 PROPOSED |
|---|---|---|
| Revision | A.json 的 revision 为按文件名排序的依赖摘要字典做 SHA-256。另验 review 引用、补丁与原件 | 绑定项目 UUID、资产范围、审批策略、EditTarget 与 CAS 预期版本 |
| Backend | session-v1 的 backend、settings、solver、device、版本和 dt。model 键包含投影、候选和设备 | 加入二进制 Build ID、锁摘要、solver 参数、精度、驱动与 ABI，禁止仅凭同名模型复用 |
| Job | 独占目录、run_id、owner PID、edits.generation 和 typed output | request_id、预算、deadline、取消令牌、事件序号、租约及孤儿回收 |

## 实测 API

- load 查输入和引用，valid 仅接受三体、二种 dt、Z-up SI、2 秒。Genesis 从 Box 与 density 构建，Newton 从 add_body 与锁定惯量建模。observe 返回两行 xyz、xyzw、线速 m/s、角速 rad/s，世界坐标。advance 接受沿 X 的两项牛顿力。reset 只对初始观测做回验。
- 受控动作含目标 ID、frame、unit、revision、step、expires、fx。有效期同一步，绝对值最多 12 N。首 24 步后以真实速度决定停推，异常即中止。无动作组和重跑另建目录。观察有效性取决于有限性、形状、四元数和完整标记。接触是各引擎的计数，不能跨引擎解释为力。
- snapshot-v1 以项目目录名作实验范围，含 session、closure、帧号、秒、整数步、状态和接触计数。nt4 的 481×2×13 小端 FP32 NPY 禁 pickle。0–480 步取间隔 10 的 49 帧。逐行与原 NPY 独立解包比对。烘焙适用 A 的单位父变换，旋转改为双精度 orient:snapshot，保留弱层。形变另存三角索引和 25 组点。
- 引用包含文件名、schema、字节、SHA-256。实验限制 32 MB、单链接、解析路径一致和固定文件名。拒绝错误版本、过期、越界、损坏、错对象。目录只允许可信单写者，未覆盖恶意并发替换。失败用非零退出和日志，无有效 manifest 不消费。live 的 latest 只是临时预览，不能发布。

## 未实现

拟由 Adapter 提供 capabilities、build、reset、step、observe、snapshot、bake、close。预算、设备、过期、校验、取消与进程丢失需类型化错误；未知字段、能力降级和 GPU 不可用显式失败。暂停由 owner 停发步进。完整恢复需要接触缓存、随机状态与求解器内部状态。当前姿态快照不支持恢复。
