# 能力地图

[历史登记表的迁移视图](CAPABILITY_REGISTRY.yaml)由 [生成器](../../scripts/opendcc/catalog.py)读取本地 Blender 登记表和 Gap 索引生成，使用 JSON 兼容的 YAML。原 module、entry、source、tests、docs、agent、openusd、verification 都相对源项目。不得将历史 agent.readiness 用作当前授权。当前以顶层 exposure、readiness、open_for_agent 和 usd_verification 为准。全部只可查，未开放执行。

[逐项迁移矩阵](OPENUSD_MIGRATION_MATRIX.md)覆盖 97 个不同 ID，61 个 Gap 主题双向核对。portable 39，Blender 28，案例 11，研究 12，缺口 7。研究和缺口保留 null 版本，案例为 internal。迁移建议按源后端、是否为案例及能力类别产生。39 项优先复用，21 项 USD 适配，6 项考察 OpenDCC，5 项独立计算，26 项延后。候选仅表示调查顺序。Smoke 网格没有通过任何历史接口的等价性测试。

```bash
.lab/p1/envs/core/bin/python scripts/opendcc/catalog.py ../hitchcock-blender-lab --check
```

去掉 --check 可在确认源哈希后刷新两份生成物。原项目的生成器和权威清单均不改写。

## OpenUSD 专项 0.4 的实测证据

用迁移矩阵第一列的 ID 查询[逐项证据](COMPUTE_EVIDENCE.json)的 `evidence`，再按 `decision` 查[来源选择与验收条件](COMPUTE_DECISIONS.md)。ID、接口、用途、输入输出、依赖和历史验证仍取自原登记表。组件探针与历史接口等价性分开记录。原项目没有可确认的 HEAD，复查时先运行上面的 catalog，再执行以下只读检查。

```bash
.lab/p1/envs/core/bin/python -B experiments/compute04/audit.py --check
```

[验收记录](../../reports/PHASE_0_4_REPORT.md)列出实测范围和失败。所有建议都不改变 Agent 权限。
