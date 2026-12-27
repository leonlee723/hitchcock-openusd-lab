# 0.7 复现笔记

从原 CMakeLists、kernel.cpp 的 stderr maps、SDK validate、worker.sh、boot.py 和 provider 的调用点核实合同。最小例子为在已准备的树上运行 bash scripts/geometry/probe.sh，开放正方形应产生一圈四个索引和 +Z 法线，带 crease 立方体的 Far 应从 8/6 到 26/24 和 98/96，两条向下射线一中一失。探针同时保存 ELF 动态节、ldd 和真实 maps。只有 ELF 已核对时才执行 ldd。离线复现见 [指南](../sdk/GEOMETRY_SDK_RUNTIME_GUIDE_0_7.md)。

## 首次失败记录

1. E12 清单计数按引用数推断独立文件数会重复计算。以 raw 路径去重，68 个引用涉及 52 份日志，逐项核 SHA 与退出码。首次保护外层收到 SIGTERM，后台清单和第二次完整链分别核对一致。
2. E11 新探针初版误用了精确浮点比较。基准和新 RTC 都返回 0.999999940395 m。按已登记射线误差 1e-5 m 验证，真实命中点、法线、miss 仍由原套件校验。首次失败发生在编译完成后的探测，复验不重锁。
3. E12 初次全量脚本将 solver 作为脚本名和 mkdir 目标。输出改到 genesis，保留失败目录 hard，以 hard2 从头重跑。未修改求解器输入或渲染阈值。
