# T01 · Storm 计时及样本说明

2026-12-17，主线离屏连续渲染 24 fps 门槛 PASS。显示端到端延迟、Cycles、OpenExec NOT_RUN。RTX 3080 Laptop，NVIDIA OpenGL，OpenUSD v26.11.1，640×480。场景为五个 Cube，沿 X 平移相机 ±0.13 m，周期 120 帧，灯光跟随。三种样本 × 两种尺寸 × 三轮单独进程，每次首帧后预热 30 帧再计 480 帧。缓存未清空。连续渲染测量包含相机更新、提交和 glFinish，无屏幕交换、图片读回或磁盘写入。各进程抽查两帧文件不同，探针两图实际观看确认视角变化。

[汇总](summary.log) · [命令与日志](commands.log) · [探针](probe.log) · [原始数据示例](3-default-1/timing.json)

- 8,640 帧均在 41.67 ms 内，平均 0.953 ms，中位数 0.847 ms，P95 1.458 ms，最大 6.371 ms。18 次循环吞吐中位数 1044.5 fps。
- 从 Python 脚本开始到首帧完成中位数 1070.85 ms，包含导入、Qt、上下文、加载场景和初始化。其中首次绘制中位数 18.83 ms。
- 另对默认尺寸新启动 usdrecord 共 9 次，含 PNG 导出和进程退出，1.01–3.08 s，中位数 1.10 s，导出与原图逐字节一致。未测复杂场景或真实交互延迟。
- 复现命令为 bash environments/core.sh bash scripts/time-t01.sh 和 bash environments/core.sh python scripts/summarize_t01.py。前者会重写本目录的测试结果，建议在副本中复测。

## 揭盲

按用户请求公开映射。A、B、C 为第 3、2、1 次同条件生成。默认书桌 120×60×75 cm，桌板厚 4 cm，桌腿截面 6×6 cm。A 与 C 桌腿中心固定距边 7 cm，B 按宽深各 10% 内缩。三者 displayColor 灰度分别为 0.90、1.00、0.85。用户已看过三组，反馈肉眼未见区别。未收到逐图评分，保留原始评测记录，后续知晓映射的评分应注明已揭盲。
