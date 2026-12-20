---
name: code-change-finalization-gate-rules
description: '用户要求审核某个提交、审核当前改动的代码、代码审查或 code review 时触发显式审核。边界：只按本轮改动类型做收口核验与阻断判定，不代替业务实现、功能测试或需求验收；也不判断业务正确性与发布放行。'
---

# 代码变更最终收口闸门

按用户意图进入显式代码审核，或在交付改动前核对收口条件。两条入口共用 OCR 语言规则。

## 显式代码审核

用户要求审核提交、当前改动、指定文件 / 目录或代码片段时，按 [显式代码审核工作流](references/requested-review.md) 实际运行 `scripts/review.sh` 并逐文件按规则审查。保留采集时的 `[ocr-snapshot]`，最终回复前把快照及 `[ocr-files]` 中每个文件的规则、条款、核对事实和结论交给 `review.sh verify`，取得工具输出 `[ocr-evidence-ok]`；快照变化时重新审查。无问题的文件同样必填。单独审核保持目标代码和 Git 状态只读。

## 检查清单（按本轮改动类型取用）

代码或测试有改动时逐项执行：

1. **OCR 代码审查**：按 [OCR 工作流](references/ocr-review/review-workflow.md) 加载规则并行级审查，逐文件证据通过 `review.sh verify` 后完成该项检查。Critical 未修复即阻断，High/Medium 在最终回复提示。
2. **注释链**：消费 `code-conventions-rules` 补齐闸门分区的结论与证据，含位置颗粒度分区的适用性判断。字段、编号、清单细则不在本入口重复定义。本轮有 Python 改动时执行 `python code-conventions-rules/scripts/check_function_header.py --root . --diff-only`，`HEADER: FAIL` 与注释结论冲突时以脚本实测为准。
3. **测试落点**：新增测试文件是否全部落在根 `test/` 的镜像路径且命名一致（Python `*_test.py`、Go ASCII 外部黑盒包）；测试证据与结论默认留在会话回复，不写进 `test/`；历史 `doc/5-tests/` 只读保留。细则由 `testing-rules` 与 `test-strategy-rules` 的 test-asset-governance 定义。
4. **生产代码测试污染**：本轮改动生产代码时执行 `python test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only`。FAIL 且未在 `.test-pollution-allowlist` 登记豁免即阻断；判据见 `test-strategy-rules/references/production-test-pollution.md`。
5. **真实运行验证**：核心接口、页面、导出、查询、提交或任务入口是否真实跑过。只有静态证据时必须显式降级为「仅静态验证」并给出人工验证交接，不得宣称功能可用。改动触达接口可见行为时，按 `test-strategy-rules` 的接口证据要求核验，本地脚本结果不能顶替。移动 App 改动必须核对目标平台模拟器的真实运行证据，构建与静态检查不能顶替。
6. **风格回归**：真实测试完成后执行 `code-style-consistency-rules` 的风格回归，消费 `STYLE` 结论；不执行或结果为需要修复即阻断。
7. **测试资产清理**：本轮产生临时测试数据时按 test-asset-lifecycle 清理，`__pycache__` 一并清理；未产生则写 `N/A + 无临时数据产生`。

7.1 **未提交改动内的废弃资产清理**：以当前工作树方案为准，核对本次未提交改动中因方案调整而废弃的代码、测试、文档、注释是否已清理：不再使用的旧实现、旧入口、旧配置键、只覆盖废弃行为的旧测试、过时注释与文档段落、死链接均须删除；用「不再维护 X」「已删除 Y」「已废弃」等墓碑说明替代删除同样按未清理残留处理（判据见 `code-conventions-rules`「删除即干净，不留历史说明」）；仍承载历史证据的权威文档不改写事实，只在活动文档标「已废弃」并指向替代物。无关的历史存量死代码不在此列。未清理按阻断处理，全部无残留写 `CLEANUP: N/A + 无废弃资产`。判据归 `code-conventions-rules`，本项只核验。
8. **`internal/router` 风格**：改动包含 `internal/router` 时检查：无 `.GET(`/`.PUT(`/`.PATCH(`/`.DELETE(`、无 `:id` / `{id}` 路径参数、无 `registerPostRoutes` 或 route 列表驱动注册、路由 path 未经本地常量引用（允许全局根前缀常量）。任一不满足先回改。
9. **用户手改保护**：与旧上下文冲突时先重读当前文件再改，确认最终 diff 未回退用户内容。
10. **硬编码与常量复用**：`python code-conventions-rules/scripts/check_hardcode_constants.py --root . --diff-only`。重复业务字面量或 map 硬编码解析为违规；脚本只判定含中文的业务字面量，纯英文业务枚举需人工复核后补记证据。
11. **单元测试真实运行**：本轮新增或修改业务代码、测试程序时，在收口结论写明跑了哪些测试文件与真实结果（命令、通过/失败/跳过数）。可运行根 `test/run_python_tests.py` 或改动镜像目录对应的测试文件；单测被跑挂且未说明原因与修复计划的，阻断收口。仅有静态检查或「测试文件存在」不算已验证。
12. **测试用例表更新与影响面核对**：本轮改动涉及既有功能或用户要求交付/更新用例表时，收口结论必须给出用例表路径（无既有用例表时写 `N/A + 无既有用例表`）、影响面条目数或「影响面：无 + 检索依据」。判据与表格契约见 `testing-rules` 的「手工测试用例交付」；缺少影响面结论且无检索依据的，阻断收口。
13. **业务函数结构**：改动包含业务函数时，按 `code-conventions-rules` 的「可读性与结构清晰度」与 `package-structure-rules/references/structure-general.md` 的「代码分解与目录内聚规则（强制）」人工核验：函数是否单一职责、是否命中 `package-structure-rules/references/structure-general.md` 的单文件与函数行数阈值、参数与返回值数量是否超限、是否需要结构体收敛、是否出现只有转发或改名的浅封装。核验结论与依据必须写明，不得据「静态检查没报错」推断合规；命中阈值超标时要求按 `// exemption: <理由>` 留痕并说明理由。代码规则的聚合入口是 `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only`，任一子门禁违规即阻断；该聚合器当前含 HEADER / HARDCODE / PLACEMENT 三个阻断级子门禁与 TEST-COMPANION 提示级子门禁（只提示不阻断），函数结构（本项）、测试污染（`test-strategy-rules/scripts/scan_test_pollution.py`）与风格回归（`code-style-consistency-rules/scripts/static_owner_router.py`）不在其内，须分别独立执行并在收口结论给出结论与证据。

本轮无代码改动、但命中多个 skill 时：

1. 对本轮实际命中的 skill（不臆造未命中项）核对当前阶段必需动作是否真实完成：已执行 / 可执行但未执行 / 当前阶段不适用三类。
2. 出现非预期工具、命令、API、模型、浏览器或安装器失败时，核验 `knowledge-flow` 执行失败案例笔记的分类、恢复与同输入复验证据。
3. 存在 goal/plan/task 等显式状态机制时，确认收口动作已真实执行，只写完成文案不算结束运行时状态。
4. 本轮改动触及契约面（签名 / 形态 / 路径 / 配置键 / 枚举 / 输出格式）时，扫描该契约的消费方并核对；本轮产生的临时脚本、临时文件和后台任务必须清理并回读确认。

## 阻断判定

阻断级：OCR 逐文件证据未通过校验或 Critical 未修复；移动 App 缺少本轮构建的模拟器通过证据；测试资产适用但专职 Owner 未执行或缺证据；污染扫描未跑、FAIL 未豁免或豁免理由不成立；测试文件未按镜像与命名规则落位；`code-conventions-rules` 的注释链缺结论或结果需修复；未跑风格回归或结果需修复；单元测试被跑挂且未说明原因与修复计划，或新增/修改业务代码却未给出单测文件清单与真实运行结果；改动涉及既有功能却未给出用例表影响面条目且无「影响面：无 + 检索依据」说明；核心运行路径无真实验证且未降级交接；只有 build / lint / 静态搜索却宣称功能可用；用户手改被回退；临时数据未清理；本次未提交改动内因方案调整而废弃的代码、测试、文档、注释仍残留。

非阻断级：缺口不影响当前结论正确性，且不属于当前阶段必需项。作为事实交给最终总结 owner 决定是否展示。

## 边界

- 只做收口检查，不代替业务实现、功能测试或需求验收。
- 不复制注释字段、测试目录清单、污染判据等各 Owner 的细则。
- 不拥有最终输出模板、后续内容或阻断渲染权。
- 当前阶段不适用项不得误报为未执行缺口。

## scripts 清单与调用契约
> 触发条件：需要查本 skill 的脚本清单、调用契约或命令用法时读这一节。
- `scripts/review.sh` 是唯一对外入口，其余脚本由它调度。
- `scripts/description_audit.py` 可独立运行，与 OCR 链路互不依赖。
- OCR 链路由 `load_review_rules.py` 加载规则、`check_review_evidence.py` 复核证据，通过时输出 `[ocr-evidence-ok]`。
- 快照由 `review_snapshot.py` 编排，与受审版本不一致时重新生成。

细则（含完整清单、调用契约与命令示例）见 references/script-inventory.md，按需读取。

## references

- OCR 审查工作流：`references/ocr-review/review-workflow.md`；路径映射：`references/ocr-review/rule-path-map.md`；语言规则：`references/ocr-review/rule_docs/{语言}.md`。规则源自 <https://github.com/alibaba/open-code-review> 的翻译版吸收。
- 收口前横切自查（本轮产物是否有计划外残留、交付物是否不干净不同步）：`references/delivery-residue-self-check.md`。
- 最终条件区块统一按 `delivery-rules` 的交付总结规则组织。
