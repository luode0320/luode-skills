# bug-intake-rules References 索引

本文件是 bug-intake-rules 全部 19 个 references 的可导航索引。SKILL.md 的主流程是路由入口，本表补充到每个 reference 的定位方式。

> 使用原则：先按 SKILL.md 确定阶段与职责边界，再在本表定位具体 reference；严禁凭本表描述或记忆拼参数，必须进入对应 reference 读取完整规范。

## bug-discovery 组（1）

| 文件 | 说明 |
|---|---|
| [bug-discovery-output-template.md](bug-discovery-output-template.md) | Bug 侦察输出模板 |

## bug-lifecycle 组（1）

| 文件 | 说明 |
|---|---|
| [bug-lifecycle-common-contract.md](bug-lifecycle-common-contract.md) | Bug 生命周期公共契约 |

## discovery-and-gap-bug-discovery-rules-bug 组（1）

| 文件 | 说明 |
|---|---|
| [discovery-and-gap-bug-discovery-rules-bug-domain-routing.md](discovery-and-gap-bug-discovery-rules-bug-domain-routing.md) | Bug 域路由与让路判断 |

## discovery-and-gap-bug-discovery-rules 组（1）

| 文件 | 说明 |
|---|---|
| [discovery-and-gap-bug-discovery-rules-discovery-checklist.md](discovery-and-gap-bug-discovery-rules-discovery-checklist.md) | Bug 主动侦察清单 |

## discovery-and-gap-bug-discovery-rules-evidence-and 组（1）

| 文件 | 说明 |
|---|---|
| [discovery-and-gap-bug-discovery-rules-evidence-and-db-readonly.md](discovery-and-gap-bug-discovery-rules-evidence-and-db-readonly.md) | 证据分级、截图取证与连库只读约束 |

## discovery-and-gap-bug-gap-rules 组（2）

| 文件 | 说明 |
|---|---|
| [discovery-and-gap-bug-gap-rules-blocking-signals.md](discovery-and-gap-bug-gap-rules-blocking-signals.md) | 阻断信号 |
| [discovery-and-gap-bug-gap-rules-gap-checklist.md](discovery-and-gap-bug-gap-rules-gap-checklist.md) | Bug 缺口检查清单 |

## runtime-diagnostics-bug-assertion-diagnostic-rules-assertion 组（1）

| 文件 | 说明 |
|---|---|
| [runtime-diagnostics-bug-assertion-diagnostic-rules-assertion-entry-conditions.md](runtime-diagnostics-bug-assertion-diagnostic-rules-assertion-entry-conditions.md) | 断言诊断进入条件  - 已有明确假设，例如顺序错乱、状态污染、不变量破坏。 - 普通日志不足以快速定位发生区间。 - 断言可以在不扩大风险的前提下帮助快速失败。 - 失败结果能够提供额外上下文，而不是只制造崩溃。 - 当前 Bug 已建立统一的 `doc/4-bugs/` 主文档，用于保存断言记录、日志记录和最终清理结论。 |

## runtime-diagnostics-bug-assertion-diagnostic-rules 组（1）

| 文件 | 说明 |
|---|---|
| [runtime-diagnostics-bug-assertion-diagnostic-rules-assertion-placement.md](runtime-diagnostics-bug-assertion-diagnostic-rules-assertion-placement.md) | 断言放置原则  - 放在状态刚进入关键区间前后，便于收缩发生范围。 - 断言内容要围绕不变量，不要重复已有正式校验。 - 失败时最好带上最小必要上下文，便于回溯。 - 同一链路避免堆叠过多断言，防止噪音和副作用。 - 当前 Bug 的断言记录统一归档到项目根目录 `doc/4-bugs/` 下对应的 Bug 主文档中，命名格式参考 `artifact-storage-rules` 的时间戳模板，使用 `yyyy-MM-DD_HHmmss_问题中文简介.md`。 - 诊断断言属于调试改动，问题定位或修改完成后默认删除。 - 如果后续需要正式保护逻辑，应删除当前诊断断言，再按正式校验规则重写，不直接保留当前断言。 |

## runtime-diagnostics-bug-debug-log-rules-debug 组（2）

| 文件 | 说明 |
|---|---|
| [runtime-diagnostics-bug-debug-log-rules-debug-log-cleanup.md](runtime-diagnostics-bug-debug-log-rules-debug-log-cleanup.md) | 调试日志回收要求 |
| [runtime-diagnostics-bug-debug-log-rules-debug-log-placement.md](runtime-diagnostics-bug-debug-log-rules-debug-log-placement.md) | 调试日志落点  - 优先打在分支决策点、状态变化点、上下游边界和异常抛出处。 - 一条日志至少要回答一个明确问题。 - 避免同一层同时打重复日志。 - 输出字段优先选择能区分假设的最小集合。 - **每条临时调试日志必须带唯一前缀标签**（如 `[DEBUG-a4f2]`，随机短标识），定位完成后的清理变成一次 `grep '[DEBUG-...]'` 即可回收；无标签的调试日志容易混入正式日志而存活。 - 临时调试日志也必须通过项目 `utils/log/` 封装输出，禁止 `fmt.Println`、`println`、`console.log`。 - 当前 Bug 的日志记录统一归档到项目根目录 `doc/4-bugs/` 下对应的 Bug 主文档中，命名格式参考 `artifact-storage-rules` 的时间戳模板，使用 `yyyy-MM-DD_HHmmss_问题中文简介.md`。 |

## runtime-diagnostics-bug-runtime-debug-rules-runtime 组（2）

| 文件 | 说明 |
|---|---|
| [runtime-diagnostics-bug-runtime-debug-rules-runtime-entry-conditions.md](runtime-diagnostics-bug-runtime-debug-rules-runtime-entry-conditions.md) | 运行时诊断进入条件 |
| [runtime-diagnostics-bug-runtime-debug-rules-runtime-observation-methods.md](runtime-diagnostics-bug-runtime-debug-rules-runtime-observation-methods.md) | 运行时观察手段 |

## runtime-diagnostics-bug-runtime-debug-rules-runtime-exit 组（1）

| 文件 | 说明 |
|---|---|
| [runtime-diagnostics-bug-runtime-debug-rules-runtime-exit-and-handoff.md](runtime-diagnostics-bug-runtime-debug-rules-runtime-exit-and-handoff.md) | 运行时诊断退出与交接 |

## 其他（5）

| 文件 | 说明 |
|---|---|
| [bug-description-template.md](bug-description-template.md) | Bug 描述模板 |
| [discovery-and-gap.md](discovery-and-gap.md) | Bug 条件路由：discovery-and-gap |
| [intake-examples.md](intake-examples.md) | Bug 入口正反例 |
| [minimum-intake-fields.md](minimum-intake-fields.md) | Bug 入口最小字段 |
| [runtime-diagnostics.md](runtime-diagnostics.md) | Bug 条件路由：runtime-diagnostics |
