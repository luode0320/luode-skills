---
name: implementation-planning-rules
description: '把已收敛的需求或 Bug 转成编码前实施方案：文件落点、模块职责、阶段步骤、验证步骤、阻断项与实施周期。触发于 Plan Mode、来源对象边界已稳定但涉及多文件多模块多接口，或用户明确要求先写开发计划与任务清单时。Plan Mode 下是唯一计划 Owner；不负责需求信息补全（requirement-intake-rules）与需求切片（requirement-splitting-rules）。'
---

# 实施规划规则

只在来源对象（需求或 Bug）已经基本讲清、边界和目标可执行、当前准备进入编码，但实现路径仍然复杂，需要先把完成条件、异常边界、测试映射和执行步骤拆成清晰实施方案时使用这个 skill。
如果当前问题还是需求信息不全、边界不清或任务还没拆出当前优先闭环，请先转交相邻需求域 skill；但若用户本轮明确在索要计划，也必须先给出“受限计划 / 阻断计划”收口，不能表现成计划规则没有触发。

## Skill 作用与适用场景

> 触发条件：把已确认的需求或 Bug 转成编码前规划时读这一节。
- Plan Mode 下本 skill 是唯一计划 Owner，前置缺口 handoff 给相邻 skill。
- 规划阶段默认只读：只许读仓库、定依赖、拆任务、写文档，禁止边计划边试做。
- 开写前计划须经 `references/plan-readiness-gate.md` 判为 `READY`，否则先补齐。
- 拆到最小闭环任务，逐个完成「实现 → 真实测试 → 6-review 回归」，单任务约 5 个文件以内。
- 真实测试独立成章；`build`、`lint` 与人工阅读不算。
- `RULE-PMW-001`：Plan Mode 决策提问进入 `WAITING_DECISION` 后，`request_user_input` 调用必须完全省略 `autoResolutionMs` 字段；该状态没有次数或时间上限，宿主返回空结果不构成取消、授权或完成。
- `RULE-PMW-001` 的上限约束：重发次数没有上限，等待时长没有上限，不得以宿主空答案次数达到某个阈值为由结束任务。
- `RULE-PMW-002`：`request_user_input` 返回 `answers:{}`、缺少答案、缺少预期问题 ID 或宿主隐式超时时，空答案后的下一动作只能是重新调用同一选择框；重发保持原问题 ID、选项、推荐标记和冻结文案，始终只保留一个活动选择框。
- `RULE-PMW-003`：永久等待或重发循环期间禁止任何冻结集合内的可见输出，也不得自动采用推荐项、创建 Goal、恢复任务投影或触发自动升级。
- `RULE-PMW-004`：只有用户完成全部选择、明确授权或明确要求停止，或工具明确不可恢复且无法再次调用时，才允许离开等待状态；工具故障仍须保持决策未决并报告宿主阻断。

本节细则见 references/skill-scope-and-applicability.md，按需读取。

## 自动触发信号

- 当前上下文处于 `Plan Mode`。
- 来源对象、边界和完成条件已基本稳定，但任务仍涉及多个文件、多个模块、多个接口、多个步骤或多个验证点。
- `requirement-splitting-rules` 已拆出当前优先子项，但编码前还需要继续细化实施顺序和文件落点。
- 新项目开始、项目初期或大项目规划阶段已经出现多份需求文档、多份实施总览、多个实施周期，执行前需要先确定总执行顺序。
- 用户要求“实施顺序总表”“全量顺序实施方案”“需求与实施计划全量顺序实施方案”“新项目实施总顺序”“项目第一期/第二期整体排序”等跨需求执行索引。
- 用户明确要求先写开发计划、实施方案、落地步骤、任务清单或编码前执行方案。
- 用户明确提出计划型问题，例如"这件事怎么做""这个需求怎么落地""先给我一个计划""先出方案和步骤""这个怎么改最合适"。
- 计划型问题但来源对象仍是模糊大目标（未达到条件闸门收敛，如"怎么实现 XX 大目标"）时，先按 `references/goal-breakdown-seed.md` 倒推法轻量拆解（3 层动作 + 首个最小可行步），再回流正式计划链路。
- 用户明确表示“按建议执行 / 按方案执行 / 就按刚才那个建议做 / 按你说的做”，但当前只有聊天建议或方案结论，还没有正式实施计划。
- 用户要求“补充实施文档 / 补充需求、实施文档 / 完善需求与实施文档”，且目标是已有实施总览或实施周期文档。
- 当前实现路径存在多个合理技术方案，需要先比较后收口。
- 不先写计划就容易造成改动范围失控、顺序颠倒、验证遗漏或多人协作断层。
- 当前环境提供了专用计划输出协议（如 `<proposed_plan>`），但仓库仍要求计划正文遵守项目内 skill 模板，而不是退化成通用简版计划。
- 非 Plan Mode 下，任务预计触达 2-5 个文件、包含条件分支或多方案选择、或影响面不完全确定的中等改动（含非 Bug 域的一般性修复与小型调整），即使未达到“多文件 / 多模块 / 多接口”重量级门槛，也应命中本 skill 的 `minimum-plan-grading` 路由；来自 Bug 域的修复固定交给 `bug-fix-proposal-rules` 分级，不在此路由重复处理。

## 条件路由：plan-mode-and-cycle-contracts

本路由统一承接 Plan Mode、建议采纳后的正式计划闸门、全量顺序实施方案、实施总览、实施周期和最小任务闭环。它不改变本 skill 的自动触发条件，只把执行细则从入口文件拆到 reference。

命中后先读取 [plan-mode-and-cycle-contracts](references/plan-mode-and-cycle-contracts.md)，该文件承接本 owner 的阶段流程、边界、暂停条件、通过标准和归档契约；本入口只负责自动触发、主路由和职责裁决。

## 条件路由：minimum-plan-grading

本路由承接“非 Plan Mode 下按改动量分级的最小计划义务”，解决“计划规则只在 Plan Mode 或重量级多模块任务里生效，普通中等改动缺少显式计划环节”的缺口；它不改变本 skill 在 Plan Mode 下的既有流程，只在非 Plan Mode 场景新增一层轻量分级，且不接管 Bug 域已有的分级义务。

命中后先读取 [minimum-plan-grading](references/minimum-plan-grading.md)，该文件承接三级分级标准、“中等”分级最小计划的必填字段、Plan Mode 与非 Plan Mode 的执行边界差异，以及与 `bug-fix-proposal-rules` 的边界说明；本入口只负责自动触发和路由裁决。

## references 读取规则

- 默认先读 `references/plan-entry-checklist.md`。
- 方案收敛后、正式计划放行或进入写码前，必须读 `references/plan-readiness-gate.md`，并用 `scripts/check_plan_readiness.py <计划文档> [--tier full|lite] [--explain]` 跑出 `READY(0) / NEEDS_REFINEMENT(1) / BLOCKED(2)` 三态；非 READY 不得进入写码。
- 只要计划涉及 API 接口测试（有 method + path 的 HTTP 接口）或前端页面改动面，必须读 `../test-strategy-rules/SKILL.md` 的「文档阶段测试要求预埋（强制）」节，把本轮适用的层（本地 test/ 单元测试 + 完善 apifox 接口用例 + 前端页面自动化点击测试）按顺序写进真实测试安排章节。
- 只要计划要交给新会话执行，或计划包含跨项目代码引用，必须先读 `references/cross-session-plan-execution-contract.md`。
- 只要需要引用其他项目但只知道项目名、不知道项目路径，必须先读 `references/sibling-project-discovery.md` 按发现顺序定位，再回到 `EXT-*` 契约登记。
- 在决定实施总览/实施周期文档的根目录、命名模板和同文档更新策略时，先读 `../artifact-storage-rules/references/path-map.yaml` 与 `../artifact-storage-rules/references/update-policy.md`。
- 只有在 输出或更新结构化实施文档 时，再读 `references/plan-structure-template.md`。
- 只要实施文档需要交给普通模型继续执行，或用户要求“极致详细 / 极致完整 / 完善实施文档”，必须同时读取 `references/implementation-overview-template.md`、`references/implementation-cycle-template.md`、`references/minimum-task-execution-contract.md` 和 `references/visualization-standard.md`。
- 只有在 判断或输出新项目 / 多来源对象 / 多实施文档的总执行顺序 时，再读 `references/full-sequence-master-plan.md`。
- 只要当前处于 Plan Mode、最终回复使用 `<proposed_plan>`、或输出正式计划 / 受限计划 / 阻断计划，必须在最终输出前读 `references/plan-output-gate.md`。
- 只要当前处于 Plan Mode、需要识别实现层不确定决策点、或在最终计划输出前，必须读 `references/plan-question-coverage.md`。
- 只有在 判断任务颗粒度、依赖顺序和最小闭环 时，再读 `references/task-granularity-and-order.md`。
- 只有在 做计划自审 时，再读 `references/plan-review-checklist.md`。
- 需要对照「实施周期拆成多个最小任务并逐个闭环」的完整示例时读 `references/examples/minimum-task-closure-example.md`。
- 方案收敛后、正式计划放行前，必须读 `references/plan-devils-advocate-review.md` 做反方批判。
- 只有在 判断与相邻 skill 的边界或对照正反例 时，再读 `references/plan-boundaries-and-examples.md`。
- 只有在 维护本 skill 来源或后续继续吸收外部种子 时，再读 `references/source-notes.md`。
- 只要当前处于非 Plan Mode，且任务够不上重量级触发条件、又不属于 Bug 域既有管线时，必须读 `references/minimum-plan-grading.md` 判定改动量分级并确定是否需要先给出最小计划。

- 吸收外部规则精华与官方市场裁决：`references/workbuddy-absorption-map.md`

- 实施前代码库探索与批准闸门：`references/pre-implementation-code-exploration.md`
- 最小任务内测试驱动实现节奏（红→绿→重构，吸收自外部 tdd skill）：`references/tdd-workflow.md`
- 最小任务/阶段执行期的任务状态标记（五态）、阶段检查点、偏差标注、按工作单元语义回滚与任务规模量化（吸收自外部 conductor）：`references/task-execution-protocol.md`
- 来源对象仍为模糊大目标、尚未达到条件闸门收敛时，先读 `references/goal-breakdown-seed.md` 做轻量拆解（吸收自外部 dw-goal-breakdown skill）再回流正式流程。

## 公共呈现契约

- 【实施规划】Markdown 排版归属统一遵循 `../artifact-storage-rules/references/lifecycle-doc-contract.md` 第三节；本 skill 只负责本领域语义、流程、字段、验收、测试、停止与回滚边界，不复制排版规则。
