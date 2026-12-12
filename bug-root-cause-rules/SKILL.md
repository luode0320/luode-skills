---
name: bug-root-cause-rules
description: 当开始分析代码、追调用链、看现有日志、查 trace、结合上下游行为定位 Bug 根因时触发。负责通过静态证据收敛根因、统一记录到 Bug 主文档并区分实现问题与设计问题；不要用它代替运行时调试或修复方案制定 skill。
---

# Bug 根因定位规则

只在通过静态证据定位 Bug 时使用这个 skill。
如果仅靠代码、日志、trace 和调用链已经无法继续收敛，应退出并转入 `bug-intake-rules` 的 `runtime-diagnostics` 条件路由。

## 定位职责与适用场景

- 通过代码、日志、trace、调用链和上下游行为静态收敛根因。
- 将静态定位路径、证据链和根因结论统一沉淀到当前 Bug 主文档。
- 区分实现问题、状态问题、依赖问题和设计问题。
- 给出根因结论或明确承认证据不足。
- 避免在证据不足时强行下结论。

## 静态定位触发信号

- Bug 入口信息已经基本清楚，准备进入代码分析。
- 已拿到日志、报错、trace、调用链或关键上下游线索。
- 需要判断异常是在哪一层、哪个分支、哪次状态转换中产生。
- 需要在不进入运行时调试的前提下先尝试静态定位。
- 需要把静态定位过程和结论继续记录到同一份 Bug 主文档中。

## 定位前置检查

1. 先锁定异常现象对应的代码入口和业务链路。
2. 根因证据写入前，按 `../bug-intake-rules/references/bug-lifecycle-common-contract.md` 的公共前置动作确认当前 Bug 的主文档落点。
3. 再梳理日志、trace、调用链与关键状态路径；需要从日志文件取证据（定位文件、过滤、按 request-id 反查）时，统一按 `log-analysis-rules` 的读取与取证步骤执行，不在本 skill 重复定义读日志步骤。
4. 找出最可能的异常点、错误分支或错误状态转换。
5. 判断当前证据是否足以形成根因结论；若证据不足（缺代码线索、日志或数据印证），先回流 `bug-intake-rules` 的 `discovery-and-gap` 条件路由主动侦察取证，再回到静态定位。

## 静态定位流程

1. 默认先读 `references/static-analysis-path.md`，按静态定位路径逐步收敛。
2. 根因记录的主文档路径与同 Bug 复用策略，按 `../bug-intake-rules/references/bug-lifecycle-common-contract.md` 的公共前置动作执行。
3. 在开始多候选假设比较前，先读 `references/symptom-rootcause-map.md` 按五类症状（返回错误 / 数据不对 / 性能退化 / 没反应 / 偶发问题）分类并映射根因方向、按「先外部→配置→数据→代码」顺序缩小范围、按「直接 / 间接 / 系统」三层追问根因；再读 `references/root-cause-catalog.md` 扫一遍常见根因类别候选池（含第三方库 / runtime / 数据损坏边界场景），再读 `references/hypothesis-ranking.md`，按「3-5 个排序假设 + 可证伪预测 + 给用户看」纪律展开；若要判断根因结论是否成立，再读 `references/root-cause-evidence.md`。
4. 如果需要判断是否已经到达静态定位极限，再读 `references/when-to-stop-static-analysis.md`。
5. 输出根因结论、证据链或“证据不足需升级运行时诊断”的结论。
6. 将本轮静态定位路径、关键证据和结论写回当前 Bug 主文档。
7. 未形成稳定证据前，不把猜测当根因。
8. 根因指向架构缺陷、需要重构或重新设计才能从源头消除时，立即主动提示用户「需要重构 / 重新设计」，说明证据与影响范围，禁止为了少改代码而转为打补丁或双轨兼容（修复方案落点见 `bug-fix-proposal-rules`）。

## 定位职责边界

- 只负责静态根因定位，不代替 `bug-intake-rules` 的 `runtime-diagnostics` 条件路由做运行时诊断。
- 不代替 `bug-intake-rules` 补基础现象描述。
- 不代替 `bug-fix-proposal-rules` 输出修复方案。
- 不把“看到可疑代码”直接当成“已经证实的根因”。

## 定位暂停条件

- 关键日志、trace 或调用链证据缺失。
- 多个根因假设都成立，静态证据无法排除。
- 当前链路太长，静态分析已经无法继续有效收敛。
- 继续静态分析只会重复阅读代码，无法带来新的证据。
- 当前 Bug 还没有建立统一的 Bug 主文档，导致根因记录可能再次分散。

## 定位通过标准

- 通过：能够给出清晰根因结论和对应证据链，或明确说明静态证据不足并建议升级运行时诊断；相关记录统一落在当前 Bug 主文档下。
- 驳回：只有主观怀疑，没有证据链；在证据不足时硬性下结论；或根因记录没有继续沉淀到当前 Bug 主文档。

## 定位记录归档

> 【根因定位】归档形状（同一主文档、追加而不重写、落盘才算完成、收口前联动 `artifact-delivery-gate-rules`）统一遵循 `../artifact-storage-rules/references/lifecycle-doc-contract.md` 第四节；家族公共前置与归档动作见 `../bug-intake-rules/references/bug-lifecycle-common-contract.md`。

- 将静态定位路径、关键证据、根因结论或证据不足结论统一记录到 `artifact-storage-rules` 约定的当前 Bug 主文档中。
- 在现有 Bug 主文档末尾追加 `## 根因定位` 一节，不改写前序阶段已产出的 H1 开场段与既有附录；八字段开场与附录归位按白话文档契约执行，本阶段只写新增内容。
- 当前 Bug 主文档至少写明问题现象、分析入口、关键链路、证据点和当前判断；仅当静态定位尚未闭环、需转运行时诊断或需进入修复方案时，补写必要后续动作。
- 如果已确认需要升级到运行时诊断，应明确记录为什么静态定位无法继续收敛，并继续沿用同一份 Bug 主文档。

## 定位参考文件

- 默认先读 `references/static-analysis-path.md`。
- 在生成多候选根因假设前，先按 `references/symptom-rootcause-map.md` 做症状分类与根因方向映射，再扫 `references/root-cause-catalog.md` 的常见根因类别清单，再读 `references/hypothesis-ranking.md` 做排序或可证伪判断。
- 只有在评估根因证据是否成立时，再读 `references/root-cause-evidence.md`。
- 只有在判断是否该停止静态分析时，再读 `references/when-to-stop-static-analysis.md`。
- 回写根因记录前，按 `../artifact-storage-rules/references/lifecycle-doc-contract.md` 第一节组织正文与附录：正文先解释已知结论和用户影响，调用链、日志、文件位置和证据进入附录。
- 若根因判断依赖第三方响应或专项环境，按同一契约第二节接入门禁。

## 公共呈现与门禁契约

- 【根因定位】正文与附录分工、审查与验收门禁接入条件、Markdown 排版归属，统一遵循 `../artifact-storage-rules/references/lifecycle-doc-contract.md`；本 skill 只负责本阶段语义与字段。
