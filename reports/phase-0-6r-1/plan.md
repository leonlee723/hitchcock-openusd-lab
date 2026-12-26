# C01 实施计划
以远端复核的 baseline/pre-0.6R.1 创建 integration/phase-0.6r.1-cycles-source。仅本地提交，待审。保护根见 protect.sh 和旧 inventory.sh，六项历史例外保持历史锁。
- C02 仅从 7c48cb71 的 Git objects 读取 AUTHORS BUILDING.md CMakeLists.txt GNUmakefile LICENSE README.md make.bat src third_party tools，1010 项 9738219 bytes。排除其他路径，二进制、LFS 指针或嵌套仓库即拒绝。受控更新冲突回滚。外层适配优先，禁止更换 USD 或算法。
- C03 本目录 candidate/third_party/cycles 到独立 first 和 second 的 build/install，预估总新增 25–50 GiB。复用锁定 SDK、13 件库与 CUDA12.8，OptiX 9.0 需用户自行接受条款。限 4 路，80 GiB/20 GiB/8 GiB，留 40 GiB。只可清理本次临时文件，保留日志。
- C04–06 直接与显式适配分开，MX 独立。CPU、CUDA、获许可的 OptiX 串行，base、复杂与真实 Genesis，冷一次暖三次。线性 RGB MAE 1e-4，内部 ID 差 0、深度 1e-4m，复杂与动态另列 RGB MAE .03，投影 1px。相同采样，不切后端。
- C07–09 验证 USD 交接、sensor、最小同卡 buffer 同步与生命周期，禁止裸指针跨进程。单卡排队拒绝回收测试，禁重负载并行。C10–11 按附件 §13 逐项验收、回归保护与 ADR。P0 缺项不进入 0.6B。
