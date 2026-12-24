# 约定

保留历史 capability_id 和 interface_version。兼容修复升 patch，新增升 minor，不兼容升 major，0.x minor 也需评审。工具线协议版本字符串 1 与 SDK 0.1.0 分开。Smoke 右手 Z-up，米、24 fps/tcps，线性 RGB，Mesh 点为局部 float3，面角索引从零开始，weight 为 constant float，平移为 double3。无随机采样。显示 sRGB 不改变场景颜色。

调用方仅授权 .lab/dcc 下的本机测试任务，workspace 为 1–80 个 ASCII 字母数字、点、下划线或连字符，首位字母数字，保留 publish。没有任意文件路径、代码、导入、外部命令或模型参数。单帧 65536 字节、每层小于 16 KiB、每次一个对象、每轴 ±10 m、15 秒。只允许合作式单写者，信任父目录和本机账户，进程分离不提供安全沙箱或多用户鉴权。CLI 输入到 EOF，每次一个 JSON。stderr 记录故障，stdout 仅 JSON。失败后检查 revision，网络或进程超时后先读回再决定是否重试。
