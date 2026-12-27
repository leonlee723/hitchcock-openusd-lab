# Cycles 源码集成与更新 · 0.6R.1

本地研究分支从 `baseline/pre-0.6R.1` 建立。原版导入为 0b7cc9c，过滤器和外层构建单独提交。未修改 Cycles 上游算法。主项目的 OpenDCC、Genesis、Quadrants 和三个 Agent subtree 保留原管理方式。Cycles 的独立登记见 [来源锁](../../reports/phase-0-6r-1/source-lock.json)、[逐路径映射](../../reports/phase-0-6r-1/filter-manifest.json)、[许可清单](../../reports/phase-0-6r-1/dependency-license-inventory.json)。

## 复核与更新

1. 从 [上游](https://projects.blender.org/blender/cycles) 和 [镜像](https://github.com/blender/cycles) 独立核对目标 SHA 与 tree。本次离线读取 0.6R 的锁定对象和此前双源日志。未抓取新版本，也不保证被排除的所有 blob 都在本机。过滤器检查 commit 原始内容和每个纳入的 blob，拒绝 gitlink、链接、NUL 与 LFS 指针。用临时索引构树，固定过滤者和时间，保留文件模式。上游的 lib/linux_x64 仅记录 gitlink，13 件使用的库分别验证真实指针和内容。
2. 在候选仓库运行 `python -B experiments/render06r1/source/filter.py "$OLD/cycles" "$NEW/filter.json"`，使用 managed Python 和新的输出路径。返回的 commit 应为 f0c7505。与现有锁比较。经批准后首次导入使用 `git subtree add --prefix third_party/cycles "$filtered" --squash`。已有导入不重复 add。
3. 更新前在新 worktree 按新来源另建锁候选，比较原始树、许可、依赖、删改和子模块，再经用户审查。新筛选提交应以上一筛选提交为 parent，可在独立分支用 `git commit-tree "$newTree" -p "$oldFiltered" -m "$provenance"` 记录。执行 `git subtree merge --prefix=third_party/cycles --squash "$newFiltered"`。仅更新一个前缀。出现冲突检查三方和补丁队列，未审查则 `git merge --abort`。回退已合并版本用独立 revert 主线提交，核对源码树、锁、补丁与构建清单，然后从空目录重建，运行相同矩阵。
4. [演练日志](../../reports/phase-0-6r-1/update-rollback/drill.log)来自实际独立工作树。邻版采用模拟上游文档差异，含无冲突更新、同位置冲突、拒绝、format-patch 重放和整体树回退。演练本身只重验树、锁与构建脚本语法，正式构建使用恢复到同一源码树的候选。没有实际升级上游。

## 许可与边界

Cycles 主 LICENSE 为 Apache-2.0。保留 AUTHORS、src/doc/license、cuew、hipew 与 atomic、mikktspace、sky、libc_compat 的逐文件声明。见锁定 [OptiX 协议](https://github.com/NVIDIA/optix-dev/blob/v9.0.0/LICENSE.txt) 和 [附加声明](https://github.com/NVIDIA/optix-dev/blob/v9.0.0/license_info.txt)。用户亲自确认接受本机研究条款后才取得 9.0.0 头文件。SDK 不入库。CUDA Toolkit 12.8 与系统驱动单独管理。lib-linux_x64 缓存的静态归档与动态库不随源码分发。完整传递 NOTICE、静态链接和目标平台条款仍需逐项审核，禁止据此直接打包发布。
