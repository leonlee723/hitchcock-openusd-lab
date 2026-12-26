# 0.6A.1 诊断补丁

补丁只用于证明构建链和显式诊断，已随 30663d4 合入 integration/opendcc-phase0。当前目录为 custom，建议用 1816ff6 的两个 pristine tree 作为无补丁对照。独立撤销用新的工作树从该提交导出，或在演练分支按补丁逆序 git revert。切勿把父工程版本号当作上游 tag。

| 记录 | 基线与文件 | 改动与代价 | 停用条件 |
|---|---|---|---|
| Q-DIAG-1 · 50d198e | v1.6.0 · fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc · quadrants/python/export_lang.cpp | nanobind 模块增加无参只读 hitchcock_build_marker()。实际加载的 C++ 函数返回 hitchcock-qd-diagnostic-v1。增加 Python 可见符号，需重编 .so，不改变结构布局、内核与 JIT。 | 上游已有 get_commit_hash，配合 tree 和文件摘要可满足常规诊断。试验后可去掉标记及对应 guard 分支。 |
| G-DIAG-1 · c2fb93f | v1.7.0 · 1b0fa6340ec76f0b711b880cb9fc2cf4925807a6 · genesis/engine/scene.py | 新增 Scene.hitchcock_step_count()，读取 sim.cur_step_global。纯 Python 加法式 API，不新增 ABI 或文件操作。仅 reset 前调用一次，读 480 或 960。 | Adapter 可直接读取原属性，因此不建议保留同义接口。 |

只查 metadata 无法证明改过的绑定被解释器执行，外部 adapter 也无法证明 Genesis 轮子确实收到了源码变更。正因如此选用两个可去除的探针。每次启动先校验版本、工件与实装代码，再核对映射、提交及探针。未打补丁的环境要求探针不存在。正式导出仍归 adapter 处理。两处都不进入求解循环，端到端实测见报告，不能把计时波动解释为补丁开销。没有向上游贡献的计划，提交上游须另获批准。

SYNTHETIC 的两个注释和两份 REHEARSAL.md 只属于 rehearse-drill2，不计入候选补丁。Git diff、patch_sha256 和冲突记录分别在 Git 历史、构建清单与 update-rehearsal 下。
