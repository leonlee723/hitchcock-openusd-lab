# Phase 0.3 · 工作层与版本切换

学习目标是区分 Sdf 文件、Stage 的匿名会话层和应用持久会话，验证默认值究竟写到哪里。对应 v26.11.1 本地源码 .lab/src/usd/pxr/usd 下 usd/stage.h、usd/property.h、sdf/wrapLayer.cpp、usd/testenv/testUsdEditTarget.py。宿主还须核对 third_party/opendcc/src/python/opendcc/stage_utils.py 的 open_stage，命中 Find 会 Reload 根层，不能用它保护未保存意见。file_menu.py 的 on_save 另有 Save As，层命令也能 Export。

## 最小探针

在仓库根执行 [probe.py](../../reports/phase-0-3/probe.py)。

```bash
env -i PATH=/usr/bin:/bin \
 LD_LIBRARY_PATH="$PWD/.lab/h/sdk/lib:$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib" \
 PYTHONPATH="$PWD/.lab/h/sdk/lib/python3.12/site-packages" \
 .lab/h/usd-worker/bin/python -B -S reports/phase-0-3/probe.py
```

先在根层写零，在匿名 session 下挂一个本地层，SetEditTarget 切换后写 (1,1,1)。GetPropertyStack 应按强到弱返回工作层和根层。仅禁 Save 可以继续内存编辑，禁止根层 Edit 之后再写抛出 ErrorException，组合值仍为 (1,1,1)。[实测结果](../../reports/phase-0-3/probe.log)中的匿名地址每次不同。权限属于内存对象，不能替代应用校验和文件事务。

## 扩展与失败分类

* 先用两次 author.begin 重开同一个 R0，比较 PID、层文件和 SHA256。用 author.preview 在匿名会话最上方暂挂第二份工作意见。实际发布时重建完整白名单快照，绝不把匿名层保存到 root。新 UUID 路径规避进程内缓存继续引用旧文件。回退 R3 与 R1 内容相同仍应拥有独立的序号和地址。
* E12 负例包括错误 owner、重叠属性、过期 work、脏层刷新、未知依赖。通过完整层字节、实际 stack、错误码和旧层摘要交叉检查。E03 包括错误属性、类型和非有限数。E11 故障注入仅在测试进程替换 Path.replace 为退出 93，在真实候选已生成时中断。新进程仍可重开原版本并重试。
* E02 发行环境探针直接调用旧包内 Python 时缺 libpython，退出 127。沿用隔离 Worker 的显式库路径，应用包使用自身 lib 和 sdk/lib。E12 第二次 GUI 验证运行中修改 shell 文件导致外层读到不完整命令，退出 2；原生 completed 不计作那次通过。固定脚本后 bash -n 和完整重跑通过。保留 [链接探针](../../reports/phase-0-3/link.log)、[失败日志](../../reports/phase-0-3/gui2.log)。
* 重放用 bash scripts/unified/authoring-slice.sh headless 和 bash scripts/unified/authoring-slice.sh gui。前者的压力计量是五轮端到端子进程测试，包含启动和 SDK 身份核验。后者用 50 ms 定时器记录异步请求期间事件进展，未测最坏延迟、显存或长时交互。未使用推理模型，模型 token 与推理配置不适用。
