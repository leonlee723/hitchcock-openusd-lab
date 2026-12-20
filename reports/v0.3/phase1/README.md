# Phase 1 · 本地受管运行时

2026-12-20 · Linux x86_64，glibc 2.35，开发基线 42acb2b。主线 Phase 1 **PASS**，Phase 3 提前验证部分 **PARTIAL**。旧 Phase 00 仍为 PARTIAL，Cycles、OpenExec 本轮 NOT_RUN。未执行渲染、真实模型推理或自主编码任务。

## 验收记录

| ID | 实测与证据 |
|---|---|
| P1-01 | [补入 Tools 前的受限 PATH 新环境安装](bootstrap.log)通过。启动器在 PATH 无 Python 和 uv 时可取得并校验 uv。解释器和依赖分步下载，复测时复用缓存，并预装已核验的 LiteLLM wheel。未验证从空缓存一次联网成功。 |
| P1-02、04 | 同一受管 3.12.12 下建立 core、openhands 两套 venv，各自独立锁、单独同步和检查，安装分发包分别为 48、178 个。 |
| P1-03、07、08 | [复核日志](check.log)记录 py312、py313、core、openhands 的实际执行路径与前缀。两套 CPython 分别为 3.12.12 和 3.13.13，后者仅验证解释器。 |
| P1-05 | 非法配置、缺失工具和解释器被拒绝。遮蔽 watchdog 元数据后 doctor 返回 1，退出临时挂载后恢复正常。见[诊断记录](diagnostics.log)。 |
| P1-06 | 缓存就绪后受限 PATH 离线 bootstrap 连续运行两次，标准输出逐字节相同，两次同步均无需更改。 |

[初版构建摘要](build.log)含版本、哈希、安装与单测结果。日志中仓库绝对路径替换为 `<repo>`。受管解释器初装用时 6 分 22 秒。离线复核约 20 秒。旧根项目与 T01 冻结清单未改，两个校验清单通过。

## SDK 范围与验证

[源码清单及重建命令](../../../third_party/README.md)记录三个发布源码包和上游提交。逐文件检查通过，Strands 408 个文件、OpenHands SDK 347 个文件、Tools 125 个文件均与归档相符，另补上游根 MIT LICENSE。未克隆整仓。按用户要求补入 openhands-tools 1.73.1。初版仅 SDK 实装 131 包，现增加 47 包。[增量构建与锁哈希](tools.log)记录本次变更。uv.lock 还列出 165 个 Darwin 条件下的 pyobjc 系列包，Linux 未安装。上游 SDK 自带模块与必需的传递依赖仍然保留。

- Strands 1.70.0 在 core 从本地源码导入，父 Agent 通过 as_tool 调用子 Agent 并收回工具结果。
- OpenHands SDK 1.73.1 在 openhands 从本地源码导入。Conversation 加载同版本本地 Tools，调用 FileEditorTool 创建并修改临时脚本，TerminalTool 以 subprocess 运行脚本，输出 tool-ok、退出码 0，最终状态 finished。
- [断网测试](../../../experiments/runtime/sdk_smoke.py)使用固定模型回复，检查两套包互不可见，未安装 strands-harness、openhands-workspace 或 Agent Server。测试用 bwrap 仅做断网和故障注入。尚未验证真实模型决策、跨环境委派或 Worker。Phase 3 继续复核构建与升级流程。

## 复现

```bash
./hitchcock bootstrap
bash experiments/runtime/check.sh
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider
sha256sum --quiet -c benchmarks/domain_coding/T01/freeze/{manifest,runtime}.sha256
```

前两条使用受管环境，后两条在原开发基线上复核。单测 49 项通过。首次下载 PyPI 超时，另一次并发同步等待锁超时。空环境离线重建遇到 LiteLLM 缓存缺失，重试直连仍慢，停止该下载后用清华镜像的同哈希文件完成新环境复测。增补 Tools 时直连速度较慢，48 个新增或变更的 wheel 经镜像下载并使用锁中 SHA-256 校验，随后完成离线锁定同步。详情见[学习笔记及恢复命令](../../../docs/learning_notes/v03-phase1.md)。仅支持本次实测平台。环境原地同步，尚未实现原子升级与回退。
