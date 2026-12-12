---
name: code-style-consistency-rules
description: '判断本次改动有没有跟着项目现有写法走，并作为 6-review 的风格判据 Owner 产出 STYLE: PASS 或 STYLE: FIX_REQUIRED。触发于新增代码文件、用户以文字或截图指出某写法不对、修改既有实现风格，或补充同目录新函数新测试时。不生成编码前风格契约（code-generation-style-rules），不控制改动范围与结构清晰度（code-quality-rules），也不主动发起全仓格式化。'
---

# 代码风格一致性规则

只在判断“这次改动有没有跟着项目现有写法走”时使用这个 skill。
如果当前争议是范围控制、结构可读性、注释内容或包结构，请交给对应的小 skill。

## 代码风格一致性职责与适用场景
### `6-review` 风格回归入口

`6-review` 只能在真实测试完成后执行一次，记录到项目的 `doc/6-review/`。它只产出 `STYLE: PASS` 或 `STYLE: FIX_REQUIRED`，检查范围固定为：

- 格式、换行、UTF-8、尾随空白和项目既有格式化口径；
- 命名、局部写法、日志、注释、可读性和 `PROJECT_STYLE.md` 约定；
- 文件目录位置、依赖方向、测试资产归位和已有公共工具复用；
- 代码与测试是否出现局部风格跳变、临时文件或路径漂移。

`6-review` 不判断业务逻辑是否正确、不重新验需求覆盖、不替代真实功能测试、不作发布放行或最终验收结论。具体字段、证据和负向边界见 `references/style-regression-contract.md`。

`6-review` 的检查步骤不手写：先按变更路径运行 `scripts/static_owner_router.py`（或调用 `route_review_pipeline()`），由**已加载的来源映射**推导出有序步骤，再逐步检查并逐项写证据；步骤口径、判定与证据格式见 `references/style-review-pipeline.md`。来源映射校验失败时必须先修复映射，不得跳过步骤直接给结论。

共享静态 Owner 路由由本 Skill 的 `scripts/static_owner_router.py` 唯一拥有。`6-review` 仅从该路由筛选格式、命名、注释、日志、可读性、目录归位、依赖方向与公共复用相关 Owner；持续代码质量监督可以复用完整静态 Owner 集合，但不得复制路由常量、条件或来源映射。来源映射必须经 `load_owner_source_map()` 加载并通过一致性断言（禁止重复 Owner、禁止 v1 对象形态、Owner 集合必须与 `OWNER_NAMES` 完全一致、声明路径必须存在、**Owner 目录下的规则 Markdown 必须全部登记**），流水线不得引用未登记 Owner，也不得让任何已登记 Owner 失去检查落点。覆盖率断言是「规则文件存在但无检查落点」的唯一防线，漏登记时应在同一轮补登记，不得绕过流水线。共享接口、覆盖率口径与豁免名单见 `references/static-owner-routing-contract.md`。

- 保持同一项目、同一目录、同一模块下的写法一致。
- 基于 `code-generation-style-rules` 产出的本轮代码风格契约做一致性检查；若契约缺失，应先回到编码前风格入口补齐。
- 避免在局部改动中带入个人偏好的风格跳变。
- 跟随项目已有的缩进、空行、组织方式和常见表达习惯。
- 降低团队在审查和维护时的认知切换成本。
- 即使在做代码简化，也不引入外部模板式“优雅写法”或与项目现状割裂的表达。

## Go 专属风格约定

> 触发条件：本轮改动涉及 Go 代码，且需要核对路由注册、局部变量声明、函数签名、多参数调用排版或 Go 编码细节时，按本节定位后再读细则。

- Go 路由统一单行注册、参数保留 gofmt 空格、路由说明注释放调用上一行、连续注册用代码块包裹。
- 函数内局部变量禁止 `var (...)` 分组，逐行声明并对齐行尾注释；包级历史写法不动。
- 函数签名默认单行参数；参数过多时改用 `XxxParams` 结构体，不转成多行参数列表。
- 多参数调用与格式化日志优先单行，必须换行时按「函数名一行、参数下一行」两段式收口。
- Go 常量枚举禁用 `iota`；`strings.TrimSpace` 只在明确需要归一化时使用。

本节细则（五节全文与正反例代码块）见 references/go-coding-rules.md 的「Go 专属风格约定」段，按需读取。
## 用户风格反馈捕获与学习

只在用户以文字或截图指出“某写法不对 / 这个风格不对 / 不能这么写 / 这样写不行”时使用本节；本 skill 是全局用户风格反例库的唯一 owner。

- 触发信号：文字信号包含“不能这么写、这个风格不对、这个写法不对、这样写不行、别这样写、以后不要这么写”等语义；截图信号由 `image-redbox-focus-rules` 聚焦红框后路由到本节，读图理解沿用模型原生多模态能力，本节不做 OCR。
- 处理流程按 `references/style-feedback-workflow.md` 执行：定位被否定写法 → 提取正例（用户未给出则追问，不凭空生成）→ 生成 `语言|场景|反例签名` 去重键 → 组装 candidate 回显 → 用户确认后写入 `references/user-style-feedback-library.md` 的 active 条目 → 去重合并。
- 生效时机：candidate 只在当轮回显不落盘，仅 active 落盘并跨项目、跨会话永久生效（确认后生效）。
- 去重：命中同一去重键只更新出现次数与确认时间，不新增正文条目。
- 作用域边界：全局通用偏好写入本库；项目专属一次性约定仍走 `PROJECT_STYLE.md` 与 `project-style-rules`。
- 收口联动：本次写入若改动本 skill 的 `description` 或 `##` 标题，收口前重跑 `python skill-dictionary/generate_dictionary.py`，并走 `code-change-finalization-gate-rules` 的收口检查。

## 代码风格一致性触发信号
- 新增代码文件。
- 用户以文字或截图指出某写法不对、风格不对、不能这么写、这样写不行。
- 修改已有文件中的实现风格。
- 补充同目录下的新函数、新方法或新测试。
- 调整局部写法时需要判断是否与项目现有风格冲突。

## 代码风格一致性前置检查
1. 若本轮涉及代码生成、修改或重构，先确认 `code-generation-style-rules` 已形成本轮代码风格契约。
2. 再观察当前目录和相邻文件的既有写法。
3. 识别本项目已经稳定存在的风格约定。
4. 区分“项目既有风格”与“个人理想风格”。
5. 在当前必要改动范围内跟随已有写法和本轮契约，而不是强推新风格。

## 代码风格一致性执行流程
1. 先读取 `references/style-baseline.md`，明确风格一致性的基本原则。
2. 如果需要判断应该跟随哪个局部风格，再读取 `references/local-convention-detection.md`。
3. 如果需要判断某种写法是不是风格跳变，再读取 `references/consistency-examples.md`。
4. Go 代码改动还需读取 `references/go-coding-rules.md`，确认是否命中团队显式编码约定。
5. 优先跟随当前模块、当前目录、当前语言在仓库内的既有写法。
6. 如果仓库内存在明显冲突风格，暂停并确认应跟随哪一侧，而不是现场自定标准。

## 代码风格一致性职责边界
- 只负责风格一致性，不替代 `code-generation-style-rules` 生成编码前风格契约，也不替代 `code-quality-rules` 控制改动范围。
- 不替代 `code-quality-rules` 处理结构清晰度。
- 不替代注释类 skill 决定注释语言、颗粒度和写法。
- 不主动发起全仓统一格式化或大面积风格清理。
- 不把共享路由结果直接视为业务缺陷、需求覆盖、测试充分性或发布放行结论；这些判断仍由真实测试和对应业务流程负责。

## 代码风格一致性暂停条件
- 同一项目存在两套明显冲突的既有风格，无法判断该跟随哪一套。
- 为了保持一致必须扩大到大范围无关改动。
- 用户明确要求引入新风格，但仓库中没有对应先例。
- 当前目录的历史风格本身质量很差，继续跟随会明显降低可维护性。

## 代码风格一致性通过标准
- 通过：当前改动与项目现有写法一致，没有引入新的局部风格跳变。
- 驳回：把个人偏好、外部模板风格或新的局部规则带进现有项目，导致同层代码出现明显割裂感。

## 代码风格一致性归档要求
- 每次真实测试后的 `6-review` 都必须归档到活动 `doc/6-review/`，不得以“常规跟随现有风格且无争议”为由跳过。
- 归档内容至少包含 `STYLE: PASS` 或 `STYLE: FIX_REQUIRED`、检查范围、来源对象、跟随依据、发现位置和处理结论。
- 历史 `doc/6-审查/` 仅供读取，不得作为本轮归档目标或改写。

## 代码风格一致性参考文件
- 默认先读 `references/style-baseline.md`。
- 只有在判断应跟随哪个局部风格时，再读 `references/local-convention-detection.md`。
- 只有在对照正反例时，再读 `references/consistency-examples.md`。
- Go 代码改动默认补读 `references/go-coding-rules.md`。
- 处理用户风格反馈（文字或截图否定某写法）时，先读 `references/style-feedback-workflow.md` 走捕获学习流程。
- 执行真实测试后的 `6-review`，先读 `references/style-review-pipeline.md` 明确本轮的步骤、判定与证据格式。
- 需要改动共享路由、来源映射或 Owner 集合时，先读 `references/static-owner-routing-contract.md`。
- 需要追溯本 skill 的规则变更来源与裁决依据时，读 `references/source-notes.md`；同一轮改动必须同步追加一条记录。
- 组装或写入一条反例条目时，读 `references/style-case-template.md` 对齐字段与去重键。
- 写码前需要规避用户已确认反例时，加载 `references/user-style-feedback-library.md` 的 active 条目。
