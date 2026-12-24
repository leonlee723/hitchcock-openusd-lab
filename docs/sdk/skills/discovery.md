# 草案 · 查找能力

先按 [示例](../API_REFERENCE.md)用 capability.list 过滤域和后端，再用 describe 读取签名、测试、单位、版本与限制。只把历史结果用于选择移植对象。遇到 closed、null 版本或缺测试时，返回缺口和对应 Gap，不加载旧模块。仅在批准的工作目录组合已有 SDK。最后用 runtime.check 确认 dcc-worker 和 USD 版本，失败时停止写入。
