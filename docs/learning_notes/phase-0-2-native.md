# 原生绑定与视口回归实验

查阅固定 USD 树的 pxr/base/gf/wrapMath.cpp、pxr/external/boost/python/{args,handle,refcount}.hpp 和安装头 Python 3.12/object.h。默认参数列表使用逗号运算符构造关键字副本，伴随引用计数操作。直接构造两个无默认值的 arg 未复现。把表达式缩减为 `(arg("slope0") = 0.0, arg("slope1") = 0.0)` 后，运行 `bash scripts/unified/keywords.sh` 在相同 -O2 下对比两种别名设置。只供故障诊断，第一项在本机可触发进程崩溃。不能从该对照单独推断是编译器还是上游 C++ 的缺陷。最终用真实 Gf 与宿主复测。

在 Embree 3 的 rtcore_scene.h、rtcore_ray.h 和 USD hd/meshUtil.h 核对 API。先将 48×48 四边形三角化，再把连续数组作为共享缓冲；保留顶点末尾读空间和几何生命周期，提交后发射 48 条射线。tfar 为 float，2 附近一个浮点间隔会使精确比较失败。采用绝对误差小于 1e-6，同时检查命中 ID、设备状态、拓扑与矩阵。运行 `bash scripts/unified/stress.sh 0` 期望 240 次真实并行循环。

视口通过 OpenDCC viewport_view.h 与 Qt OpenGLWidgets 抓取像素。Storm 对直接实例化 gprim 给出警告，改为实例化 Xform 并引用 Mesh 子节点。切换到 session layer 后对相机围绕 Y 旋转、平移和调焦，随后移动中心物体。用 QImage 变化确认新画面，单次耗时含事件调度、绘制与同步读回，不能等同 GPU 时间。独立编辑用例则投影两个物体后选取并拖动手柄，保留坐标和设备像素比。

## 运行时定位

在修正链接顺序前用 GDB 观察到 CPython 的 PyType_GenericAlloc 从 Shiboken 的 PyStaticMethod_New 进入。对照 readelf 的 NEEDED 顺序，将 Python 共享库放到 dcc_base 的直接依赖首位。PySide6 的 DT_RPATH 有 $ORIGIN/Qt/lib，单靠 LD_LIBRARY_PATH 无法保证来源。因此 runtime_modules.py 为开发和打包共用一份模块清单，排除 wheel 的 Qt 副本。查 PySide6/include/QtCore/pyside6_qtcore_python.h 和 shiboken6_generator/include/sbkmodule.h，可见 6.8 用 TypeInitStruct 和 TypeStructs。只更新 6.x 表类型及名字，不强制转换原指针。

压力测试旧二进制每轮八个独立任务。取消 Embree 射线或用磁盘层后，堆分配仍随循环数增加。对专用二进制链接 Ubuntu google-perftools 2.9.1 的 tcmalloc 采样，分配栈集中于 Sdf_IdRegistryImpl::Identify。该工具仅用于定位。pxr/usd/sdf/identity.cpp 的注册表在未达到 64 项回收阈值时保留零引用对象，销毁时只调用 _Forget；零引用不再有后续释放者。参照 identity.h 关于减为零的约定和 UnregisterOrDelete 原有临界区，在销毁的锁内按引用数区分删除和解除关联，保留存活 spec 的延迟释放行为。sdf-identity.cmake 使用 Clang VFS，不改源归档。native-stress 另持有一个 SdfPrimSpecHandle 跨越 layer 生命周期，要求其安全变为 dormant。未验证任意跨线程共享同一可写层，不能从这个测试推断所有 Sdf 身份生命周期都正确。
