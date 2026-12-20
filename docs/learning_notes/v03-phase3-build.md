# P3-05 · 从源码到可安装 wheel

可编辑安装会让解释器访问源码目录，可能掩盖漏打包的模板或资源。此次将筛选后的三个上游目录复制到独立构建区，再使用 uv build --wheel。Strands 的 hatch-vcs 需要上游标签上下文，因此只在该次构建注入 1.70.0。其 hatch_build.py 在 sdist 已含 model_info.json 时可直接使用该文件。两个 OpenHands 包共用 openhands 命名空间，分别构建，在同一干净环境安装。

使用 uv export --locked --no-emit-local 导出带哈希的外部依赖，单独排除由本轮构建的 func-timeout。安装后运行 compileall 的 checked-hash 模式，随后通过 bwrap 隐藏 third_party，复用 Phase 1 探针并检查导入路径。固定 SOURCE_DATE_EPOCH 和 PYTHONHASHSEED，再比较两个 run 目录的 SHA256SUMS。[构建命令和证据](../../reports/v0.3/phase3/README.md)。

## 调试记录

- E12，首次分步试跑已生成 wheel，验收脚本尚未就位，未计作运行通过。补齐 check.py 后重跑。
- 环境故障，func-timeout 直连下载超时。改用清华 PyPI 镜像同路径文件，核验 OpenHands 锁中的 SHA-256。仅在 .lab/p3 缓存该 sdist。
- 离线试装中 LiteLLM 未命中 PyPI 缓存。单用 --find-links 仍可能选中索引条目。先按锁中允许的文件名和哈希从本机 wheel 目录进行 --no-index 安装，再根据完整导出清单补齐其余包。没有更改锁或默认索引。
- setuptools 对 func-timeout 的旧许可分类器发出弃用警告。其 METADATA 声明 LGPLv2，setup.py 文件头提到 2.1，LICENSE 文本为第 3 版。保留原文件与警告，产品分发前单独确认。
