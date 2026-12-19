# ASSET_AUTHORING.md — 程序化资产生成规范

> Hitchcock v0.3 · 2026-12-20

## 1. 原则
程序优先、可重建、可验证、非破坏性。LLM 生成算法和参数，而非直接输出巨型顶点、法线、蒙皮或 Blend Shape 数组。原生 USDA 与 pxr 都是学习目标；复杂资产优先 Asset Program。外部模型、贴图、骨骼、动作、权重和声音依 AGENTS.md 审批。v0.3 首个端到端资产为参数化木质书桌。后续人物按独立的风格化标准验收。

## 2. 工作流与交付
| 步骤 | 产物 | 检查 |
|---|---|---|
| Brief | BRIEF.md | 用途、风格、尺寸、动作、限制 |
| Plan | PLAN.md | 部件、Prim 树、坐标、几何、约束、测试 |
| Program | generator.py、parameters.json | 可重复执行、参数化、确定性 |
| Author | asset.usda / geometry.usdc | Schema、引用、defaultPrim、单位 |
| Validate | tests/、validation.json | 几何、空间、绑定、时间、局部编辑 |
| Visualize | evidence/ | 多角度、关键帧、必要时视频 |
| Refine | 修正代码及记录 | 失败分类、回归、参数重建 |
| Approve | 验收记录 | 导演确认、版本及未解决问题 |

简单立方体等练习允许在一个脚本及实验笔记完成 Brief/Plan；复杂资产必须明确保存计划。不能用修改最终网格掩盖生成器缺陷。导演覆盖层独立保存，生成器不得覆盖它。

## 3. Asset Plan 模板
```markdown
# Asset Plan: <id>
- Brief / intended shot / owner:
- Style and quality level:
- Coordinate convention / origin / units:
- Dimensions and valid parameter ranges:
- Part decomposition and stable Prim paths:
- Geometry algorithm per part / topology / normals:
- Transform hierarchy / pivots / joints / constraints:
- Materials and UV strategy:
- Animation or deformation controls:
- Dependencies and external asset approvals:
- Structural / numeric / visual acceptance:
- Known tradeoffs and open questions:
```
例：柜子采用 Body、Shelves、Door、Hinges；门板和把手位于 Door 下；门轴靠近门边，旋转围绕正确局部轴。先测试闭合及 90° 开启、空间间隙和尺寸，再渲染。物理质量、碰撞、关节 Schema 仅在任务需要时加入，不把普通电影道具一律转成仿真资产。

## 4. 目录和生成接口
```text
assets/cabinet_001/
  BRIEF.md
  PLAN.md
  parameters.json
  generator.py
  asset.usda
  geometry.usdc       # 需要时才生成
  tests/
  evidence/
    validation.json
    front.png
    side.png
    perspective.png
```
建议 CLI 接受参数文件、输出路径、随机 seed；禁止依赖当前工作目录和个人绝对路径。记录生成器 commit、参数 hash、依赖及输出 hash。使用临时文件验证后再替换生成层；测试两次构建语义等价（不强制跨平台二进制逐字节一致）。重新生成单资产后验证其他资产的 composed 属性不变。默认 Y-up、米制、稳定 Prim 路径，与 ARCHITECTURE.md 一致。

## 5. 几何与计算策略
基础几何先用 pxr/NumPy；按需求引入 SciPy、trimesh、Manifold、OpenSubdiv、Warp 等。先验证数值算法再优化，USDCraft 作为刚性/关节资产参考或可选 SDK。复杂曲面可研究参数曲面、SDF、RBF、FFD、Laplacian 等；算法的可行性不等于已实现。验证有限数值、索引边界、面计数、法线方向、包围盒、尺度、关节轴心、必要的封闭性及自交；开放曲面不强制封闭。容差在实验前按资产类型冻结。

## 6. 人物路线与质量目标
| 路线 | 输入与目的 |
|---|---|
| Character-A | 从零编写人体/面部生成与形变算法，允许基础数值工具 |
| Character-B | 使用成熟几何与形变库增强，仍从零生成资产 |
| Character-C | 用户批准的基础人物或外部绑定，对照控制效率与质量，不计入纯程序生成成功 |
| 等级 | 验收范围 |
|---|---|
| L0 | 白模与动作占位 |
| L1 | 低复杂度可绑定人物，权重及姿态正确 |
| L2 | 有可辨表情、动作、对白口型的风格化人物；主线最终目标 |
| L3 | 高精度风格化、复合表情与更细致形变；扩展 |
| L4 | 写实面部、皮肤着色与微观细节；扩展 |
| L5 | 电影级近景微表情及艺术审核；长期研究 |

L0→L2 渐进验收；L3–L5 不强制完成。不以 ARKit 参数数量、面数或不明来源统计数字充当质量证据。

## 7. 面部形变与材质分层
先定义中性头部、稳定拓扑、解剖标记和可变形区域；通过数学函数计算局部 offsets，使用 UsdSkel BlendShape 表达。记录 pointIndices、目标命名、绑定和动画权重顺序；检查数组长度、范围及有限性。先微笑、皱眉/思考、眨眼、张嘴；随后测试组合、对称性和局部 corrective shapes。身体、眼睛、表情、语音独立源，显式解决嘴部权重冲突后 bake。不要假定 Layer 会自动对数组做加法。
L4–L5 分开研究宏观几何形变、微观法线/皱纹、SSS 及动态肤色；优先程序化噪声和材质，外部贴图须审批。MaterialX/OpenPBR 连接和渲染器支持要逐项测试，不能用材质效果掩盖错误几何。Audio2Face 或 vchar 仅可选对照，不替代基础模型生成实验。

## 8. 视觉闭环与验收
固定 front/side/perspective 相机和光照；面部增加近景和中性/极端/组合表情帧。几何测试失败先修算法；结构通过后检查构图、比例、穿插、动作、表情及艺术质量。保存实际图像、日志、修复轮次、评审者和评分依据。无法观看时标 PARTIAL，交用户确认。产品按 [ROADMAP.md](ROADMAP.md) 验收，研究对照遵循 CURRICULUM.md 与 EXPERIMENTS.md。

## 9. v0.3 Phase 5 · 书桌验收

- 固定自然语言输入、尺寸参数、单位和误差容限。规格包含桌面、四条腿、至少一个抽屉及木质材质。各部件具备稳定路径，抽屉本期只检查静态结构，不要求交互或关节。
- OpenHands 实际生成程序，记录执行环境和退出码。在新的任务输出目录重复构建。单独修改宽度，核对桌面、腿与抽屉按计划联动。禁止将旧 T01 生成答案作为新任务产出。
- 独立使用 pxr 重新打开最终 Stage，检查 defaultPrim、Y-up、米制、引用解析、Prim 类型和数量、世界尺寸、接地与支撑关系、抽屉位置、有限数值、网格索引以及实际生效的材质绑定和着色连接。对参数化图元按其 Schema 校验尺寸。
- 记录预期、实测、容差和失败路径。保存规格、计划、源码、参数、USD、Artifact 清单、调用与验证报告。可附实际 Storm 预览，不能凭结构校验宣称近景质量通过。无需第三方贴图或专用材质 Agent。

## 10. 后续电影级椅子 · 道具质量等级与局部编辑

等级仅适用于道具。每级包含前级要求，验收针对约定镜头和分辨率。

| 等级 | 需要证明的能力 |
|---|---|
| 道具 L0 | 白模具备约定尺寸、朝向和坐标基准 |
| 道具 L1 | 结构完整，部件与连接关系合理，可重复参数化生成 |
| 道具 L2 | 曲面、法线、倒角、基础材质与绑定正确 |
| 道具 L3 | 中景下木纹方向、皮革形态、接缝及支撑细节可信 |
| 道具 L4 | 目标电影近景下检查边缘高光、微观纹理、粗糙度、磨损分布、穿插及光照响应，符合已确认的风格并获创作者认可 |
| 道具 L5 | 极近特写的扩展要求，按具体镜头另定 |

椅子计划至少区分框架、靠背、坐垫、连接件和材质。固定正、侧、背、透视、细节相机，分别保存中性灯光及目标影视灯光下的实际结果。记录后端、色彩配置与评审意见。Storm 快速预览不能单独证明近景达标，最终渲染优先验证 RTX，其他后端单独报告。

局部编辑示例以座面基准到靠背最高点的垂直距离为背高。锁定基准，目标减少 0.05 m，容差在执行前写入计划。对照约定色样验证坐垫，若材质共享须检查其他绑定对象。比较修改前后的组合值，核对非目标 Prim、相机、灯光及导演层，保留允许变化的连接件清单。结构合格后仍需复核同机位画面。
