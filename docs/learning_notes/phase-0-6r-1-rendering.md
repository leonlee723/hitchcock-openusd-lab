# 0.6R.1 实验笔记

## 先问 delegate 接收什么

锁定源码 src/hydra/render_delegate.cpp 的 GetSupportedRprimTypes 和 CreateRprim 支持 mesh，未提供解析 sphere、cube 的对应入口。sphereLight 属于灯光。旧实例丢失要区分 prototype 类型与 instancer 本身。UsdGeom 的 guide 代理不在 render/default 目的内。

在 SDK 26.11.1 的 Python 绑定实测，`GeomUtil.SphereMeshGenerator.GenerateTopology(64,32,True)` 必须提供第三个闭合参数，点列由 `GeneratePoints(64,32,radius)` 生成，法线调用 `GenerateNormals(64,32)`。Cuboid 分别使用三个尺寸、uniform 法线。最初两参数拓扑调用被拒，已按绑定实测修正。用新层 subLayer 原场景，Mesh.Define 仅改变同一路径的强意见，保留绑定、变换和实例关系。仅接受尺寸恒定的样本。复现见 experiments/render06r1/adapter.py。相机从 (0,0,12) 观察，像平面焦距 320×45/27 像素。逐像素中心射线与解析球相交，近根用于验证中心 depth。不能仅按非黑像素计数。

## 灯光与材质

src/hydra/light.cpp 为非零小角度 DistantLight 计算投影立体角 π sin²(angle/2)。normalize 为真时强度除以该因子。默认 0.53° 对应约 6.72×10⁻⁵。保持几何、采样和曝光，分别变更 normalize、强度与曝光，并加入无光对照。原 motion 的光照不改，lit 明确 opt-in。球灯单独比较加倍强度。

src/hydra/material.cpp 可映射 UsdUVTexture。新测试按固定相机投影到 4×4 色格中心，另测水平翻转和 raw/sRGB 元数据。MaterialX 的 resolver、终端与节点翻译分别取证。组合成功不能保证颜色控制有效。正式 SDK 无此文件格式时会在 host 的 GetCompositionErrors 处退出。

## 失败处理

初始配置缺 Xt，改用已有 compute04/xt 头文件和系统 libXt.so.6。源码构建第一次受会话中断影响，Ninja 继续已有空目录的剩余目标。调度器退出后不能仅凭文件存在认定任务完成。第二次通过受控 job 名和完整回执复测。未更换项目 SDK，也不回写旧 worker 环境。复现与原始日志索引见阶段报告。
