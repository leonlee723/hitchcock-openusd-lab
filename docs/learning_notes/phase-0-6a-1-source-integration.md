# 0.6A.1 · 如何确认运行中的模拟器来自本地源码

## 入口与最小实验

先核对上游 v1.6.0 的 pyproject、CMakeLists、quadrants/python/export_lang.cpp、python/quadrants/lang 与 tests/python/test_ndarray.py，以及 v1.7.0 的 pyproject、genesis/engine/scene.py、simulator.py 和 tests/rigid/test_dynamics.py。实验执行以指定版本的本机探针为准。

在通过 guard 预检的进程中，`from quadrants._lib import core` 得到绑定模块。读取 `core.__file__`、`core.get_commit_hash()`，再将真实路径和 /proc/self/maps 对照。原始 Git 仓库作为 subtree 丢失自己的 tag 语境，所以构建使用固定树导出、独立提交和项目专用 SCM 版本变量。上游版本、原生导出提交和 artifact SHA 是三个不同的值。定制进程再执行 `core.hitchcock_build_marker()`，其余版本不应暴露该函数。

`scene.sim.cur_step_global` 由全局 substep 与 substeps 计算，scene.step() 推进一次，两个盒子不应算两步。在 240 Hz 下运行两秒，`scene.hitchcock_step_count()` 应在 reset 前得到 480。480 Hz 下应得到 960。旧适配器继续导出状态，守卫只在重置前取一次诊断值。外部的 revision、稳定路径、批准和 I/O 不应进入 solver。

```bash
# 独立 job 已执行 prepare，任务名必须未被使用
"$p" -B "$x/launch.py" "$R" "$w" SOURCE_CUSTOM example-q cuda qtest
"$p" -B "$x/launch.py" "$R" "$w" SOURCE_CUSTOM example-g cpu sim A 240 run
```

上游测试按函数体执行，明确跳过会拉取其他依赖的全局 conftest 和参数装饰器。两处 raises 使用 unittest.assertRaisesRegex 检查真实错误类型与消息。独立测试不能折算成整套 pytest。CPU/CUDA 点集用独立 double oracle、显式同步、固定 seed，首次小输入同时包含 dispatcher/JIT 开销，单独记录分配和回读。进程退出时的 JIT 缓存可由后续进程读取，文件计数或变快不足以证明每个 kernel 命中。

## 失败、修复与边界

- 上游下载与构建。GitHub API 受限后用 Git tag 和过滤 clone。第一次批量取对象失败，改用 noop negotiation 并验证对象名。预编译 LLVM 大包未完成，改用已验证版本的 Jammy 包。Q0 的 CMake 探测超时，改用真实 data/bin；Q0b 缺 SPIRV-Tools 的 examples 子目录与 glslang；Q0c 找不到系统 libz3.so。补齐构建源码并在隔离 SDK 内修正路径，保留所有初始日志。Q0d 在 594/596 时外层进程 143，确认残留编译退出、tree 与工作副本一致后以相同配置续建。Q1 全量独立重建。
- 运行依赖。初次 venv 目录名与环境文件同名，改为 envs。colorama 的缓存含双标签，取 Python 3 支持的标签并核对 RECORD。ldd 提示本地 .so 需要 Z3，单独提供同摘要的 libz3.so.4。核对实际进程映射，绝不改全局动态库搜索配置。
- 校验脚本。只取 gitlink 的依赖仓库没有本地分支 HEAD，按锁定对象和索引 tree 复核。GUI 复用路径先找到旧 identity.py，改成本期独有模块名，原测试不变。审批冲突第一次落点可自动合并，随后调整同一位置并验证停止和两次人工检查。仅注释与演练文档可留在临时分支。
- 相机。正对平面的垂直视场 40°、深度 2.5 m，像素尺度取 45/tan(20°)。独立检查投影矩形、中心与偏轴光轴 Z。深度前景和 ID 分割边缘并非逐点一致，严格对齐另记 FAIL。保留原始数组和首次检查代码，未修改冻结的相机或原始门槛。
- 启动、编译、求解分开量。预跑与编译或磁盘复制重叠，不能当作正式性能读数。正式比较清空各自的实验缓存，保留预跑缓存目录，不清空操作系统或用户缓存。

运行命令、锁与隔离前提见 [实验手册](../../experiments/physical06a1/README.md)。本期只为候选后端准备证据，未启用产品依赖或 C-API。

按 CODING_LAB 分类，工具链、依赖和模块来源错误归 E02，路径、补丁冲突落点与 Numba 写入范围归 E12，严格缓冲区边缘差异归 E09。系统未提供的外层进程终止原因不猜测。Numba 在 jit_render.py 使用 cache=True，默认在可写源码旁建 __pycache__。指定 NUMBA_CACHE_DIR 并限定 NUMBA_CACHE_LOCATOR_CLASSES=UserProvidedCacheLocator，避免默认 locator 回退。旧索引已被替换的事实继续登记，复测只证明修复后的运行。CPU/CUDA 与镜头短测不足以判定一般工程精度或商业适用性。
