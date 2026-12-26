# 物理后端源码集成边界 · 0.6A.1

`integration/opendcc-phase0` 已在 `30663d4` 合入 [Quadrants](../../third_party/quadrants/) 和 [Genesis World](../../third_party/genesis-world/)。当前两棵源码树包含诊断补丁，未定制基线可从 `1816ff6` 导出。合并不会自动安装 wheel 或改变产品默认运行时。第三方目录保留上游布局，自有入口在 experiments/physical06a1。原有 Strands、OpenHands、OpenDCC 注册和版本均不变。

## 从 tag 到进程

1. 两个官方仓库的 v1.6.0、v1.7.0 先核对 commit，再读取无 blob 的路径清单。select_source.py 生成可追溯的 filtered split。JSON 逐项记录 mode、blob、排除原因、原始 tree、选中 tree 和 split。不要把 filtered split 当成上游 commit。
2. 分开 squash 导入。构建只导出指定提交的组件树，用独立 Git 根做 CMake rev-parse；父仓库 describe 不参与。Quadrants 的 setuptools_scm 使用项目专属覆盖，值严格来自上游锁。Genesis 从自身版本文件取值。锁与 tree、patch、实装 dist-info、原生标识一起验证。
3. wheel 产物在版本相同的情况下也分目录保存。普通依赖由独立 uv venv 离线复制；两个核心包使用精确文件和摘要。禁止从 PyPI 重新解析核心包。venv 分开、解释器可共享。CPU/CUDA 分开进程、HOME 和缓存。正式 SDK 不装这些包。
4. 输入来自独立 SDK 阶段、SI 投影及 Exec 求值。先验证源 revision、输入 hash、类型、数量和设备，再计算。状态、接触、观察与诊断保存在 job 内；独立读取者复核数值和来源，按快照生成新层。模拟器不持有 Stage，不向产品进程注入其 USD、Torch、LLVM 或 GUI 库。
5. 失败保留现场，无成功凭证不得消费。用户层保持只读。演练不提供多租户安全、零拷贝、交互实时性或进程崩溃后的锁接管承诺。

## 来源与风险

| 范围 | 锁与限制 |
|---|---|
| 上游核心 | 两个根 LICENSE 均为 Apache-2.0。保留原文件、授权声明、已有 notices 及补丁记录。发布前逐文件复审修改标注和 NOTICE。 |
| 依赖源码 | 10 个 gitlink 按 native.trees 和 quadrants.modules 单独锁定。Eigen 主体 MPL-2.0，另有 BSD 等文件；SPIRV-Tools、DLPack 见 Apache 条款；Khronos headers、volk、VMA、FP16、spdlog、PicoSHA2 分别保留各自 notices。选中目录不等于所有文件都被链接。 |
| 预编译工具 | LLVM 项目 Apache-2.0 with LLVM exceptions 及各 deb copyright、Z3、glslang 多来源 notices 独立保留。实际 LLVM 静态库和 Z3 动态库属于分发复核范围。apt.llvm.org Jammy 的 22.1.8 与官方 wheel 的 22.1.0 不同。 |
| 运行依赖 | 许可提示与 RECORD 摘要见 source-inventory.json 及运行时 ABI 清单。Torch cu128 等已有包仅限这次本机复用。CUDA toolkit、驱动、图形栈、二进制再分发须单独审查。没有代签、全局安装或商业发布。 |
| 素材 | 排除 assets、模型、媒体、字体、权重、示例等路径和未选 gitlinks。保留的 shader、头文件、测试代码等属于源码。只运行程序生成的盒体和标靶，不执行全仓 conftest 的联网下载。某些未测 importer、viewer 或高级模块可能依赖被排除的文件。 |

后续候选应先复用 adapter。定制补丁可拔除，具体动机和移除条件见 [补丁目录](../../experiments/physical06a1/PATCH_CATALOG.md)。维护时先审查新增路径与依赖，再在独立 worktree 进行 subtree merge；不要直接向过滤树合入未筛选仓库。
