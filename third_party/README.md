# 第三方源码管理

## 物理后端 · Phase 0.6A.1

合并提交 `30663d4` 已将两个筛选后的 Subtree 和独立诊断补丁纳入 `integration/opendcc-phase0`。源码由 Git 管理，构建环境、LLVM、wheel 和实验缓存继续保存在本机。

| 目录 | 上游版本 | 诊断补丁 | 锁与筛选记录 |
|---|---|---|---|
| [quadrants](quadrants/) | v1.6.0 | 50d198e | [quadrants.json](../experiments/physical06a1/locks/quadrants.json) |
| [genesis-world](genesis-world/) | v1.7.0 | c2fb93f | [genesis-world.json](../experiments/physical06a1/locks/genesis-world.json) |

从仓库根运行以下命令，校验当前两棵定制树。需要完整的本地 Git 历史。原生依赖按 gitlink 与筛选树另验。

```bash
.lab/p1/envs/core/bin/python -B experiments/physical06a1/verify_source.py "$PWD" custom
```

更新前按[重放手册](../experiments/physical06a1/README.md)审查路径、许可和本地补丁，在隔离工作树演练。参见[阶段报告](../reports/PHASE_0_6A_1_REPORT.md)与[补丁目录](../experiments/physical06a1/PATCH_CATALOG.md)。下方的 Python SDK 脚本只管理原有三个 Agent SDK 目录。

## Python SDK 的 Git Subtree 管理

三个目录均由 `git subtree --squash` 管理。日常定制直接在 Hitchcock 仓库中提交。脚本只从上游读取，不配置主仓库远端，也不向上游推送。版本依据见 [upstreams.json](upstreams.json)，迁移证据见 [P3-07](../reports/v0.3/phase3/subtrees.md)。

## 初始基线与发布包对照

| 目录 | 上游版本 | 源码包 SHA-256 |
|---|---|---|
| strands-agents | [harness-sdk / strands-py 1.70.0](https://github.com/strands-agents/harness-sdk/tree/28fad81faac0d841153f224f3c7b8700755ff982/strands-py) | afa50b443a4d39f012c068b061fb47fa5c7a4f48bd63450c4fc11c4090c487cb |
| openhands-sdk | [software-agent-sdk / openhands-sdk 1.73.1](https://github.com/OpenHands/software-agent-sdk/tree/4193e0421bc7cc2de24375888e46ff2985fbf751/openhands-sdk) | 4045870c4844755bab70e345a06337d895fa0b02612fe904af754cb75812537e |
| openhands-tools | [software-agent-sdk / openhands-tools 1.73.1](https://github.com/OpenHands/software-agent-sdk/tree/4193e0421bc7cc2de24375888e46ff2985fbf751/openhands-tools) | 2d79a83f0937df4d2f5619e9c71567ddae4f46531888918f91c2e91dba6f5758 |

- Strands 保留 src/strands、hatch_build.py、pyproject.toml、构建所需 README、Apache-2.0 LICENSE 和 NOTICE。sdist 自带 model_info.json，无需仓库其他语言的共享目录。构建版本由环境配置传入。
- OpenHands 分别保留 openhands/sdk、openhands/tools 及各自的 pyproject.toml，与固定上游提交的根 MIT LICENSE（SHA-256 为 14a9b631c658eee682c6c2973525fbdf808c3457176bc47513052c559cc5ce86）。在同一环境中加载文件编辑器和终端。Tools 的默认依赖包括 browser-use 和 tom-swe，未启动浏览器。不引入 openhands-workspace、Agent Server 或 Web 应用。
- 目录内 SDK 自身的工具接口、模型适配器和模板保留原样。未开启可选 extras。仅有 SDK 和 Tools 默认依赖进入各自独立环境，构建工具由 uv 隔离。模板、模型说明等包内数据不含模型权重。

## 复核基线

在仓库根目录用 Python 3.10+、Git 和 git-subtree 执行。无需安装 SDK。verify 核验锁与 HEAD 中最新 squash 记录的关系，并报告已提交的本地差异。用 git status 另查未提交修改。全新克隆可离线恢复上一版派生提交。保留完整的 Hitchcock 合并历史，避免浅克隆、压平合并或对 Subtree 提交做变基。

```bash
python3 scripts/subtrees.py verify
git status --short -- third_party
```

[scripts/subtrees.py](../scripts/subtrees.py) 在临时 Git 仓库中获取对应标签，校验完整提交号，只取选定的文件对象。Strands 映射 strands-py 的运行目录与构建文件，并将 shared/model-info.json 映射到 src/strands/models/model_info.json。OpenHands 的两个包取各自运行目录和 pyproject.toml，去掉目录内的 AGENTS.md 与 README.md，保留提示模板与根 LICENSE。新增文件、构建输入和许可变更需人工复查。

## 升级

从包含本地定制提交的干净分支开始。先保存升级前的提交号，再在更新分支操作。下例用初始版本展示参数。升级时替换版本与经复核的上游完整 Git 提交号。OpenHands 的 SDK 和 Tools 使用同一标签。

```bash
git switch -c update/sdk
git rev-parse HEAD
python3 scripts/subtrees.py pin strands 1.70.0 28fad81faac0d841153f224f3c7b8700755ff982
python3 scripts/subtrees.py pin openhands 1.73.1 4193e0421bc7cc2de24375888e46ff2985fbf751
git diff -- third_party/upstreams.json
```

pin 只更新版本锁及本地 Git 对象。可用 `git diff <旧split> <新split>` 比较两个筛选结果。若是全新克隆，先运行 verify 恢复旧 split。锁无变化时跳过提交。确认变化后运行以下命令，可为 sync 指定 strands 或 openhands。

```bash
git add third_party/upstreams.json
git commit -m "Pin reviewed SDK updates"
python3 scripts/subtrees.py sync
python3 scripts/subtrees.py verify
```

sync 在首次导入时调用 subtree add，后续调用 subtree merge，均带 --squash。每个目录单独产生合并提交。若目标树已存在则直接复用，缺少时按锁取回并核对。不要直接把上游仓库根目录 pull 到这些前缀。Git 自动合并无冲突改动。本地定制后的 verify 可能显示 local changes，这是相对于上游树的差异。

升级后复核 integrations 中的依赖声明、Strands 动态版本、构建脚本和版本断言，按需重建两份 uv.lock。重跑 P3-05 构建、离线 SDK 探针和全量测试。验收后用保留合并父节点的方式将更新分支合入主分支。

## 冲突与回退

- 遇到冲突先运行 `git status`，手动处理冲突文件后执行 `git add <已解决文件>` 和 `git commit --no-edit`，再运行 `python3 scripts/subtrees.py sync` 继续未完成的目录。
- 放弃当前合并可用 `git merge --abort`。它只撤销当次合并，已完成的目录及版本锁仍保留。若更新分支尚未合入，可直接切回原分支。
- 回退已合入的版本时，在干净回退分支恢复原锁，再执行下面的操作。将 PRE_UPDATE 设置为升级前保存的提交号。历史版本和后来的定制重叠时仍可能产生冲突。配套依赖锁与构建版本也要逐项回退及验证。

```bash
git restore --source="${PRE_UPDATE:?Set PRE_UPDATE first}" -- third_party/upstreams.json
git add third_party/upstreams.json
git commit -m "Restore previous SDK pins"
python3 scripts/subtrees.py sync
python3 scripts/subtrees.py verify
```
