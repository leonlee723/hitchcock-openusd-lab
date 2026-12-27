# 0.6R.1 独立源码实验

从原工作树根目录执行，X 指向候选 worktree 内的 experiments/render06r1。只读校验不需要 GPU 或网络。

```bash
X="$(pwd)/.lab/phase06r1.shVCGEgq/candidate/experiments/render06r1"
bash "$X/replay.sh" verify
```

完整实验要求相同只读 SDK、旧锁定依赖和物理工件、已有本地 OptiX 9.0 头文件及许可、可用的 NVIDIA 桌面、CUDA 12.8、sm86 和至少 120 GiB 空间。仅在拥有相应授权且没有同卡任务时运行。脚本检查启动空间、设备和摘要，仍需外部监控磁盘、RAM 与 GPU。默认不下载、不访问远端。保留历史目录。

```bash
ALLOW_SERIAL_GPU=yes bash "$X/replay.sh" local-rebuild "$PWD/.lab/phase06r1.shVCGEgq/optix"
```

脚本面向新空目录，重建两次三设备插件及一次独立 MX CPU，运行正式宿主、负测、GUI 和对照分析。历史 CPU/CUDA 对照可在新前缀准备 libs、tmp、home 后省略 build.sh 第二参数，再执行 stage.sh、hardware.py 与 compare.py CPU CUDA。正式 SDK 的 MX discovery 预期 rc 2，引用 .mtlx 的宿主预期 rc 3。负测与不支持的设备不得生成成功回执。异常时先查日志，未验证的输出不能重用。完整打包要求先生成报告，再执行 archive.py 并运行 verify。

现场使用分步命令，含中断恢复，未再从头运行整条 replay.sh。恢复时不重复提交或推送。先检查 Git 和日志、GPU 所有者与实际进程，再对同一已核实构建前缀运行 Ninja 或创建新空目录。第三方更新流程见 [来源文档](../../docs/architecture/CYCLES_SOURCE_INTEGRATION.md)。
