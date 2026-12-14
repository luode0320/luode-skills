---
name: artifact-delivery-gate-rules
description: 当需求、实施、Bug、真实测试或 6-review 风格回归任务准备最终收口，且本轮已经产生或应当产生持久化研发文档时自动触发。负责在最终完成前核对文档是否已经真实落盘到 `artifact-storage-rules` 约定的位置，检查主入口文件、必需配套文件和同任务复用关系是否完整；若文档仍停留在最终回复、临时说明或内存结论中，必须阻断收口并先补齐落盘。适用于需求主文档、实施文档、Bug 扁平主文档、测试扁平主文档与 `doc/6-review` 风格回归记录；历史 `doc/6-审查` 与 `doc/7-验收` 仅只读兼容，不代替需求分析、Bug 定位或真实测试本身。
---

# 研发文档落盘闸门规则

只在“本轮任务已经形成应持久化的研发产物，准备最终收口前确认文档是否真的落盘”时使用这个 skill。
如果当前问题还停留在需求内容、Bug 根因、测试步骤或审查结论本身，请先回到对应主域 skill。

## 研发文档落盘职责与适用场景
- 作为需求、实施、Bug、真实测试和 `6-review` 五类活动文档的统一最终落盘闸门。
- 对新项目、项目初期或多来源对象实施规划场景，额外核对 `doc/3-实施/` 下是否已创建或更新“需求与实施计划全量顺序实施方案”，防止只落了局部实施总览却缺项目级执行顺序总表。
- 在最终回复前核对“该写的文档是否真的写到了磁盘”，避免只在消息里说结论、不保留正式产物。
- 统一检查主入口文件、必需配套文件、引用关系和同任务复用关系是否完整。
- 在规则层阻断“目录有约定，但执行时没有真正创建文件”的假完成。
- 为近期上下文预热、历史回溯和后续协作保证有稳定可读的持久化材料。

## 研发文档落盘触发信号
- 需求 / 实施域任务准备结束，且本轮已生成或更新需求主文档或实施文档。
- Bug 域任务准备结束，且本轮已生成或更新 Bug 扁平主文档。
- 测试域任务准备结束，且本轮已生成或更新测试扁平主文档、验证结论或回归结论。
- `6-review` 域任务准备结束，且本轮已执行格式、目录归位、命名、注释、日志、可读性或规则核对。
- 最终回复里准备引用需求、Bug、测试、审查结论，但尚未确认磁盘上是否存在对应正式文件。
- 发现近期 `doc/2-需求/`、`doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/` 或 `doc/6-review/` 长期未新增真实产物，需要在当前轮次阻断“再次只回消息”的收口方式。

## 研发文档落盘前置检查
1. 先判断当前属于需求、实施、验收、Bug、测试还是审查文档落盘检查，可多类并存但必须逐类核对。
2. 先读 `../artifact-storage-rules/references/path-map.yaml` 与 `../artifact-storage-rules/references/update-policy.md`，确认当前文档根目录、主入口文件和同任务复用策略。
3. 再根据任务类型核对必需产物：需求域核对主文档正文中的 Mermaid 图示和 `doc/data/images/` 图片资产引用，实施域核对需求与实施计划全量顺序实施方案（仅新项目 / 多来源对象场景）、实施总览/实施周期文档及周期 / 最小任务闭环记录，Bug 域核对扁平主文档正文中的 Mermaid 流程图与时序图，测试域核对时间戳扁平测试主文档，`6-review` 域核对 `doc/6-review/` 主文档及 `STYLE: PASS/FIX_REQUIRED` 记录。
4. 检查本轮结论是否已经真实写入磁盘文件，而不是只存在于最终回复草稿或中间说明中。
5. 如果发现缺文件、缺正文图示、缺主文档、写错根目录、误建任务子目录或错误复用了历史文档，先阻断收口，再回流对应主域 skill 补齐。

## 极致完整性机器门禁

当本轮产生或修改需求、实施或 `6-review` Markdown 时，人工盘点之外必须运行：

```bash
python artifact-delivery-gate-rules/scripts/validate_engineering_docs.py --profile <requirement|implementation_overview|implementation_cycle|style_regression> --doc <文档路径> --root <仓库根目录>
```

校验器至少检查 UTF-8、YAML front matter、稳定 ID、必填章节、空章节、占位/模糊词、N/A 理由、内部链接、Mermaid 代码块、图形类型数量和追踪矩阵入口。校验器失败时，交付闸门必须驳回；不得用最终回复中的“已检查”替代机器报告。

- 需求文档按 `requirement` profile；实施总览、周期和 `6-review` 风格记录分别按对应 profile。`acceptance`、`review`、`final_acceptance` 仅保留历史文档兼容。
- 机器校验通过后，还必须做 Mermaid 真解析或记录解析器不可用的环境阻断；静态检查只能证明代码块结构，不能宣称语法解析通过。
- 文档之间必须互相链接：需求/规则回指实施完成条件，实施任务回指文件/符号、真实测试和 `6-review` 风格证据。孤立或重复稳定 ID 阻断收口。
- 普通模型执行演练中的 `unresolved_decisions` 必须为零个 P0/P1；演练发现需要自行补决策时，回流需求或实施规划 skill。
- 真实任务阻断必须遵守 `references/task-blocker-closure-contract.md`：当文档 `status: blocked`，或历史审查结论为“阻断”、历史最终验收结论为“不通过/待重验”时，正文必须包含“任务阻断收口”、唯一 `BLK-*` 记录和可验证解决计划；`STYLE: FIX_REQUIRED` 只要求修复后再次回归，不触发该章节。

## 任务规模分级与最小文档集合

- 分级只决定「本轮最小应产出文档集合」，不取代需求、Bug、测试、`6-review` 各域自身的文档义务：对应域一旦触发，仍按该域 profile 产出并通过机器校验。
- 分级取值与 profile 引用见 `references/document-quality-profiles.yaml` 的 `task_grades` 段；`required_profiles` 与 `optional_profiles` 只能引用同文件 `profiles:` 下已存在的 profile 名，新增档位时必须先有对应 profile，不得在分级里凭空造 profile。
- 判定顺序：先按 `signals` 取候选等级，再按 `upgrade_when` 单向升级；命中多个等级时取最高等级，禁止向下降级。
- 最小集合口径：S0 不强制研发文档，结论写在最终回复即可；S1 至少落盘 `delivery`；S2 至少落盘 `implementation_cycle`；S3 至少落盘 `implementation_cycle` 与 `test`。S0/S1 只减少重型文档，不减免 `task_grades.red_lines_unchanged` 列出的 Git 写历史授权、跨项目写入边界、测试污染禁令、凭据脱敏、`local` 连接口径与编译闸门。
- 人工回放方法：取一笔已完成提交，用 `git show --stat` 取改动面判定候选等级，再把本轮实际落盘文档与 `required_profiles` 逐项比对；不一致时在实施或审查记录里写明差异原因，不回改历史文档、不据分级删除既有文档。
- 该映射当前只由本节人工消费，没有自动判定脚本；若后续要机器判定，先补齐消费入口再改分级实现，避免出现无人读取的死配置。

## 研发文档落盘执行流程
1. 默认先读 `../artifact-storage-rules/references/path-map.yaml`。
2. 再读 `../artifact-storage-rules/references/update-policy.md`，确认同一需求 / Bug / 测试轮次 / `6-review` 来源对象应复用还是新建。
3. 如需确认命名模板，再读 `../artifact-storage-rules/references/naming-templates.md`。
4. 按当前任务类型逐项核对磁盘真实产物：
   - 需求域：`doc/2-需求/` 主文档（正文内应包含 Mermaid 流程图与时序图）、统一 `doc/data/images/` 资产引用及 `IMG-*` 清单。
   - 实施域：`doc/3-实施/` 下的实施总览文档，以及按需存在的实施周期文档；若当前属于新项目、项目初期或多来源对象统一排序场景，还必须存在“需求与实施计划全量顺序实施方案”，并记录需求 / 来源对象清单、实施完成条件、实施总览、实施周期、周期内最小任务摘要、跨需求总顺序、依赖、状态和阻断项；实施总览 / 实施周期文档中必须记录周期顺序、第一期 / 第二期 / 第三期等期次定位、当前 / 各周期最小任务清单、周期内最小任务顺序和周期收口条件。若本轮已经进入执行，还必须记录每个最小任务的实现、真实测试、`6-review` 风格回归状态或证据。
   - Bug 域：`doc/4-bugs/YYYY-MM-DD_HHmmss_问题中文简介.md` 扁平主文档（正文内嵌 Mermaid 流程图与时序图，不另建独立图文件，也不建任务子目录）。
   - 测试域：`doc/5-tests/YYYY-MM-DD_HHmmss_<测试任务中文主题>.md` 扁平主文档，日志、报告和证据内联在正文，不得新建 `evidence/`、`artifacts/` 子目录；测试资产落点（根 `test/` ASCII 镜像、`test/release-artifacts/` 机器产物）与接口级 apifox 用例/报告证据（caseId/suiteId 内联，不得只写「已测试」无凭据）按 `test-strategy-rules` 的 test-asset-governance 条件路由与《接口测试执行通道（强制）》核对。`doc/5-tests/基线/` 是唯一豁免的长期数据资产目录。
   - `6-review` 域：`doc/6-review/YYYY-MM-DD_HHmmss_<来源对象标识>_6-review.md`，每次真实测试后的风格回归都必须留档，必要时同步 `doc/6-review/README.md` 索引；历史 `doc/6-审查/`、`doc/7-验收/` 仅只读。
5. 如发现本轮本应落盘却未落盘，直接判定当前任务不可收口，并回流对应主域 skill 补文档。
6. 通过后再允许进入最终回复。

## 研发文档落盘职责边界
- 只负责检查文档是否真实落盘，不代替需求撰写、Bug 分析、测试执行或审查判断。
- 不负责决定文档内容本身是否业务正确；内容正确性由对应主域 skill 负责。
- 不负责替代 `artifact-storage-rules` 定义路径；这里只引用它的中央约定。
- 不允许把“最终回复已说明”当作“文档已归档”的替代证据。

## 研发文档落盘暂停条件
- 当前无法判断本轮是否真的产生了应持久化文档。
- 同一任务历史上已存在多个平行文档，无法直接判断该复用哪一个。
- 测试任务准备写入历史测试文档或历史时间戳目录，但没有同任务标识一致性证据或用户明确许可。
- 当前 `6-review` 记录无法确定来源对象标识，无法生成完整 `YYYY-MM-DD_HHmmss_<来源对象标识>_6-review.md` 文件名。

## 研发文档落盘通过标准
- 通过：本轮需求 / 实施 / Bug / 真实测试 / `6-review` 记录已经真实落盘到中央约定目录；主入口文件、必需配套文件和引用关系完整；实施域产物已记录周期顺序、周期内最小任务顺序和已执行最小任务的实现、真实测试与风格回归状态；新项目 / 多来源对象场景已落盘全量顺序实施方案并能回指需求、实施完成条件、实施总览与实施周期；最终回复中的关键结论可追溯到真实磁盘文件。
- 驳回：本轮本应落盘的文档仍不存在、只在最终回复中口头给出、写到了错误目录、缺失必需主文档 / 正文 Mermaid 图示 / 实施文档 / 测试记录 / `6-review` 主文档，或新项目 / 多来源对象场景缺少需求与实施计划全量顺序实施方案，或实施文档缺少周期顺序、期次定位、周期内最小任务顺序、已执行任务证据，或错误复用了不应继续写入的历史目录。

## 研发文档落盘归档要求
- 本 skill 本身不单独新建额外平行文档；它负责阻断并推动对应主域文档补齐。
- 若发现阻断，应将“缺失哪类文档、缺什么文件、应回流哪个主域 skill”写回当前主域记录或 `6-review` 风格回归记录。
- 实施、真实测试或 `6-review` 产生真实阻断时，当前主域记录还必须写入 `BLK-*` 任务阻断收口，明确阻断阶段、依据、已尝试动作、影响、解决计划和恢复后重入点。
- 若本轮属于 `6-review` 域且 `doc/6-review/README.md` 尚不存在，允许补建为风格回归索引入口，后续持续复用。

## 研发文档落盘参考文件
- 默认先读 `../artifact-storage-rules/references/path-map.yaml`。
- 只有在判断复用策略时，再读 `../artifact-storage-rules/references/update-policy.md`。
- 只有在判断命名模板或索引入口时，再读 `../artifact-storage-rules/references/naming-templates.md`。
- 只要本轮涉及需求、实施、真实测试或 `6-review` 文档质量门禁，必须读取 `references/document-handoff-contract.md` 与 `references/document-quality-profiles.yaml`，并运行 `scripts/validate_engineering_docs.py`。
- 只要本轮产生任何研发文档，还必须读取 `references/plain-language-document-contract.md`，检查正文能独立被普通业务读者理解，执行与追踪细节均已进入附录。正文与附录分工、审查与验收门禁接入条件、Markdown 排版归属的统一契约见 `../artifact-storage-rules/references/lifecycle-doc-contract.md`；本 skill 是门禁执行方，只负责判定逻辑与 `BLK-*` 校验，不复制契约条款。逐字符标点（全角/半角、中西空格、禁破折号）运行 `python artifact-delivery-gate-rules/scripts/check_punctuation.py --lang zh <文件>` 门禁。
- 只要本轮包含历史审查、历史验收、功能验证、浏览器联调或第三方验证资料兼容，还必须读取 `references/review-acceptance-gate-contract.md`，校验既有 `review_acceptance_gates`；新 `6-review` 文档不读取该字段。
- 只要当前文档出现真实任务阻断，还必须读取 `references/task-blocker-closure-contract.md`，并由 `scripts/validate_engineering_docs.py` 校验阻断收口字段。
