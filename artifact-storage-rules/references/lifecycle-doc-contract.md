# 研发文档生命周期契约

本文件是“一个研发任务从产生文档到收口”这条生命周期链上的唯一契约载体，由 `artifact-storage-rules` 拥有。
它只规定**跨阶段共用的三件事**：正文与附录的分工、审查与验收门禁的接入条件、Markdown 排版规则的归属。
**不放**各阶段自己的语义（写什么现象、怎么收敛根因、怎么比较方案）、目录与命名（`path-map.yaml`）、同一任务复用还是新建（`update-policy.md`）、历史文档如何处置（`lifecycle-policy.md`）。

下游 skill 一律引用本文件，不复制条款。

## 一、正文与附录的分工（白话文档契约）

用户明确要求落盘文档时，正文与附录按同一套分工组织，避免业务读者在读正文时被命令、堆栈、追踪矩阵淹没：

| 位置 | 写什么 | 不写什么 |
|---|---|---|
| 正文 | 结论、影响、范围、完成标准、当前状态、需要用户决策的事 | 命令、原始日志、文件行号、追踪矩阵、长表格 |
| 附录 | 执行证据、命令、原始日志、数据样本、证据链、追踪矩阵 | 与正文重复的结论复述 |

硬性要求：

- 正文必须能被不了解技术细节的业务读者独立读懂；读正文不需要跳转附录。
- 技术执行细节一律下沉附录，不在正文里穿插。
- 自然行文与去 AI 味标准：不写段末重述、不写升华、不用对比框架套路、不用翻译腔与专家腔，细节见 `../delivery-rules/references/plain-language-document-contract.md`。
- 标点按中文口径：全角与半角区分正确、中西文之间按项目口径加空格、不用破折号充当连接。逐字符检查运行 `python delivery-rules/scripts/check_punctuation.py --lang zh <文件>`。

## 二、审查与验收门禁的接入条件

不是每份文档都要过门禁。按资料类型判断：

| 本轮资料包含 | 查阅文件 | 记录什么 |
|---|---|---|
| 历史审查、历史验收、功能验证、浏览器联调、第三方接口验证 | `../delivery-rules/references/review-acceptance-gate-contract.md` | 既有 `review_acceptance_gates` 的适用性、替代验证与受限交接 |
| 真实任务阻断（不可继续且无替代路径） | `../delivery-rules/references/task-blocker-closure-contract.md` | `BLK-*` 阻断收口字段 |
| 用户要求按文档质量机器校验 | `../delivery-rules/references/document-handoff-contract.md` + `document-quality-profiles.yaml` | 运行 `python delivery-rules/scripts/validate_engineering_docs.py`（可选工具） |

边界：

- 新产生的风格回归结论默认留在会话内，不读取 `review_acceptance_gates` 字段；该字段只用于历史资料兼容。
- `limited`、`not_applicable`、普通待补测与 P2/P3 风险**不得**创建 `BLK-*`。
- 文档门禁只判断“该写的写了没有、写在不在对的位置”，不判断业务正确性，不构成发布放行。

## 三、Markdown 排版规则的归属

Markdown 的标题层级、列表、表格、代码围栏、加粗与链接写法，唯一 owner 是 `markdown-document-authoring-rules`。

- 任何 skill 需要写 Markdown 时读 `../markdown-document-authoring-rules/SKILL.md`，不复制排版规则。
- 生命周期链上的 skill 只负责本领域语义、流程、字段、验收、测试、停止与回滚边界。
- 排版规则变化只改 `markdown-document-authoring-rules`，不在下游 skill 逐个同步。

## 四、阶段归档的共用形状

`bug-*` 五个阶段与文档域 skill 的归档动作收敛为同一形状，避免每个阶段各写一套：

1. **默认留会话**：需求、Bug、实施、测试与风格回归的结论默认在会话回复中给出，不要求写入项目 `doc/`。
2. **用户指定落点时用同一份主文档**：用户当轮明确要求落盘时，一个来源对象只有一份主文档，后续阶段追加，不新建平行文档。
3. **追加而不重写**：在末尾追加本阶段小节（如 `## 复现`、`## 根因定位`、`## 修复建议`、`## 修复验证`），不改写前序阶段的 H1 开场段与既有附录。
4. **只写本阶段新增内容**：前序阶段结论以引用方式指向，不复制正文。
5. **真实落盘才算完成落盘**：要求落盘时结论必须真实写入磁盘主文档；只在最终回复里说结论不算落盘完成。

各阶段**写什么字段**（现象、影响范围、复现步骤、证据链、风险等级、验证路径等）仍归各自 skill 拥有，本契约不接管。

## 五、引用方式

下游 skill 在需要上述契约时，用一行引用替代整段拷贝：

```markdown
> 正文与附录分工、审查与验收门禁、Markdown 排版归属，统一遵循
> `../artifact-storage-rules/references/lifecycle-doc-contract.md`；本 skill 只负责本阶段语义与字段。
```

`bug-*` 与文档域 skill 的“执行结果归档要求”保留本阶段字段，归档形状改为引用本文件第四节。

## 六、边界

- **`path-map.yaml`**：管根目录与命名模板。本契约不涉及。
- **`update-policy.md`**：管同一任务复用还是新建。本契约只规定“阶段追加到同一份主文档”，不判断该不该复用。
- **`lifecycle-policy.md`**：管历史文档如何处置。与本契约的“如何归档”是两个维度，互不替代。
- **`delivery-rules`**：负责文档质量机器校验与交付总结口径；本契约只规定接入条件与被读文件的路径。
- **`markdown-document-authoring-rules`**：排版唯一 owner，本契约只声明归属关系。
