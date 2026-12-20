# P3-07 · 筛选上游 Git 目录与三方合并

本地 Git 2.34.1 的 git-subtree 实现在 find_latest_squash 中读取 git-subtree-dir、git-subtree-split，new_squash_commit 将前一个压缩提交作为新压缩提交的父节点。因而可以先构造只含所需目录的独立提交，再交给 subtree add 或 merge。没有把上游整个历史接到 Hitchcock 上。

每个版本记录三类对象。原始 commit 供核验标签，tree 标识选定路径、内容和执行位，split 是该树的派生根提交。脚本固定作者、时间与消息，使相同筛选树能得到相同 split。主仓库中的 squash 提交保存 tree 和 split 文本，派生提交本身可能不随常规克隆传递。verify 读取 squash 树重建它并比对 ID。本次在没有本地 refs/hitchcock 的独立仓库中实测了这一点。

## 最小实验

```bash
python3 scripts/subtrees.py verify
python3 -m pytest -q -s tests/test_subtrees.py
```

测试用临时 Git 仓库和本地 file 协议演练一组 OpenHands 同版本双包。升级时本地定制行保留且新增上游文件进入工作树，恢复旧锁可反向合并。双方修改同一行时，Git 标记冲突。先演练 abort，再重试并保留合并父节点，继续未完成的包。禁止将这些测试提交推到真实上游。

## 复现差异

E12，Git 检出时保留文件的可执行属性，未完整保留 sdist 中的 Unix 写权限。首次迁移构建的 OpenHands 两个 wheel 各有 7 和 11 个资源条目的模式从 0644 变为 0664，内容逐项一致。统一修改整个临时目录的 umask 又改变了两个许可条目的模式。最终只对临时副本中的 openhands/ 文件移除组及其他用户写位。四个 wheel 均复现 P3-05 的哈希，源码目录未被修改。这是同一主机的验证，没有证明跨平台构建完全相同。
