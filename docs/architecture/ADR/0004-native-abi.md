# 0004 Linux 原生运行时按兼容组更换

固定两棵上游源码。以 oneTBB 2021.12 的 CMake target 和 SONAME 12 为唯一任务运行库，保留 Embree 功能并从源码重建。旧版 Jammy Embree 需要 SONAME 2，禁止改名、软链或通过预加载替代。Qt、PySide、Shiboken 同为 6.8.3，Studio、Worker 和 pxr 绑定采用 CPython 3.12.16。Python 和 C++ 各自核验 SDK 配置与路径，Agent 进程不加载这些库。

Release 使用 Clang 14 的 -O2，并为包含 Python 绑定的构建关闭严格别名优化。更改编译器、标准库、部署平台或 Qt 插件后须重跑最小复现、实际插件与完整编辑用例。按整套前缀回退。验证基于本机 ELF 和进程映射，对其他机器没有保证。

Storm 是本次交互视口。允许默认 legacy delegate 接入 Scene Index，必须从实际拾取确认 terminal 类型。未验证原生 Hydra 2、RTX、Cycles、OpenExec。独立渲染器保留进程边界，不能用于填补视口回归失败。
