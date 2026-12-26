# 0.6A 学习记录 · 2026-12-26

## 查阅与锁定

官方快照及失败请求记录在 .lab/physical06a/src，文件摘要见 local-files.json，refs 是 commit 清单。部署使用 wheel，未把源码仓库当成实际二进制构建证明。以下上游根许可均为 Apache 2.0，原文为各链接根目录的 LICENSE（Newton、Warp 用 LICENSE.md）。CUDA、cuDNN、PyTorch、Madrona、USD 和打包依赖的通知、再分发及商业条件仍须单独核查。

- [Genesis World 1.7.0](https://github.com/Genesis-Embodied-AI/genesis-world/tree/1b0fa6340ec76f0b711b880cb9fc2cf4925807a6) 的 pyproject 要求 Python ≥3.12、<3.15，锁 Quadrants 1.6.0。Torch 单独安装。engine/scene.py、vis/camera.py 与 options/renderers.py 给出 build、step 和相机合同。README 提及的 Nyx 是另一个仓库，本轮没有安装。Rigid、PBD、FEM 的控制量和材料不互换。
- [Quadrants 1.6.0](https://github.com/Genesis-Embodied-AI/quadrants/tree/fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc) 的 README 明列移除 C-API、AOT。test_ndarray.py 和实际 @qd.kernel 验证二维 f32 ndarray。init 禁止 fallback，先 from_numpy，再执行、sync、to_numpy。进程内 Torch tensor 接口没有跨进程所有权保证。不能套用早期 Taichi 的原生嵌入方案。
- [Newton 1.9.0](https://github.com/newton-physics/newton/tree/56dd2bfd51de05685693de631222687bfb5676ea) 要求 Python ≥3.11、warp-lang ≥1.19.0。test_import_usd.py、_src/sim/builder.py、solvers/xpbd 和 basic 示例是实际探针依据。add_usd 后检查 shape_flags，视觉与碰撞须区分。关节由 add_link、add_joint_revolute、add_articulation、eval_fk 建立。直接给出超限目标未按预想运动，改为显式限幅后用额外力矩检验约束。
- [Warp 1.20.1](https://github.com/NVIDIA/warp/tree/74026ae841bef9dd2d33328078cd34da60c8ec2a) README、test_array.py 和 build_lib.py。普通 Windows/Linux wheel 采用 13.4，要求 R580+ 与 sm75+。本轮另取 GitHub release 的 +cu12 轮子。wp.launch 后需 synchronize_device。JIT 磁盘缓存不保存输入对应的求值结果。
- [OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD/tree/96c1989167d2aaab5bd34627f32a321a6b79866b) 正式 SDK 的 UsdPhysics、UsdSemantics 与 UsdValidation 由 pxr 探针核实。UsdGeom.StageHasAuthoredUpAxis 调用失败，改用 Stage.HasAuthoredMetadata。数值读取还必须同时检查 HasAuthoredValueOpinion 和属性栈，避免把默认值当作证据。
- [Cycles](https://github.com/blender/cycles/tree/7c48cb71e997a022595910549ab6c5a8bb6c0e8d) 的 BUILDING.md、src/cmake 和 Hydra CMake。USD 仓库路线要求 USD ≥25.11，缺 OSL、NanoVDB。C++20，预编译库的 GCC 检查至少 11.2，OIIO、TBB 必需。MaterialX 查找取决于 USD_OVERRIDE_MATERIALX 等条件。NVIDIA 路线列 CUDA ≥11、OptiX SDK ≥7.3。仍需逐项验证 pxr 命名空间、libstdc++、TBB、MaterialX、插件发现、实际 AOV 和设备。版本号满足下限不能证明可装载。

## 最小实测与失败归因

```python
# Newton 的 state、other 为两个独立 model.state()
state.clear_forces()
pipe.collide(state, contacts)
solver.step(state, other, control, contacts, 1 / 240)
state, other = other, state
xyz = state.body_q.numpy()[:, :3].copy()
```

交换缓冲区后再读取，异步设备取数可能等待。自由落体 z 应接近 1.8−4.905t²。外力用 body_f 或 Genesis link.apply_external_force，每步重新施加。Genesis 返回 wxyz，Newton 为 xyzw。USD 角速度用度，写入前转单位。小角度的 float 实部可能舍入为 1，原始 Gf 变换丢旋转。改用归一化 Quatd 与新的 op 顺序后通过原方向向量判据。

布料 240 Hz 初试越过有限性或范围门槛。改 960 Hz、每四步记录，XPBD 8 次，软体 relaxation 0.15。体积网格初始参数下卸载有过冲，额外粘性力 −5v N 仍不能单独满足恢复要求。提高刚度后仅获得趋势证据。未测材料精度、工业鲁棒性或同条件跨引擎等价。见 advanced.py 和各失败日志。
