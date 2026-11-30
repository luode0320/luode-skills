---
name: micro-function-rules
description: 【强制自动触发】本轮新增或修改任何业务函数代码时必须自动命中，不依赖用户点名；用户提出「微函数 / 同类函数分组 / 微业务分组 / 单一调用方 / 单文件单函数 / 函数版本化 / 契约冻结 / 单测门禁」等诉求时也触发。负责把 AI 代码控制粒度降到函数级：业务函数强制单一调用方、按「入口 + `_vN` 版本化实现」组织为单文件函数单元、已提交实现只增不改、切版本只改入口一行、收口前须有主路径/边界/异常三类用例的单元测试通过、版本切换与共享函数改动前冻结契约；提供 `micro_function.py check/init/detect-new` 门禁。行数与参数判据归 `code-quality-rules`，测试落点归 `test-strategy-rules`，目录归 `package-structure-rules`。
---

# 微函数架构规则

## 目标

- 把 AI 代码控制粒度从业务域级降到函数、类、单文件级，让每个函数的控制范围、边界情况和改动影响面都收敛到最小。
- 根治「改一个函数的 bug 引出另外两个 bug」：业务函数强制单一调用方，外部永远只调入口函数，改动被锁定在单个函数单元内部。
- 用函数版本化承接迭代：每次修改都不改原函数，新增 `_vN` 版本并切换入口调用，让每次迭代都是「加一个新版本 + 切一行入口」，不触碰任何既有代码路径。
- 用单元测试和契约冻结把「结果不变就不影响其他流程」从口号变成可验证断言。

## 核心理念

- 微函数不是真实微服务，也不引入网络、消息队列或独立部署；它是单进程内的函数级隔离与版本治理。
- 微函数可按业务、数据对象或处理类别归组：在项目规则允许的目录下，将关联紧密的多个单元放入语义明确的分组目录；归组不改变单文件单元，也不自行设立隔离或部署边界。目录版本、跨域依赖与物理位置由项目规则和 `package-structure-rules` 决定，无共同分组需求时允许平铺。
- 业务函数与工具函数分治：业务函数走微函数约束（单一调用方、单文件函数单元、版本化、单测门禁）；纯工具函数照旧归 `common-util-rules` 复用优先，不强制入口/版本结构。

## 自动触发信号

- 本轮新增或修改任何业务函数代码（强制，不依赖用户点名）。
- 用户提出微函数、微业务分组、函数级控制、单一调用方、单文件单函数、函数版本化、入口函数、函数隔离、函数相互独立、单测门禁、契约冻结、改一个 bug 引出两个 bug。
- 用户要求新增业务函数、迭代函数版本、校验函数隔离或审查函数调用方。
- 项目已存在微函数标记（`## 微函数架构约束`）。

## 进入后先做什么

1. 明确当前对象是业务项目，不是 `luode-skills` 规则仓库本身。
2. 新会话首轮先联动 `context-recovery-rules`，再依 `trigger-and-marker.md` 判断引导或守护模式。
3. 需要目录或源码根位置时先查询 `package-structure-rules`；本 Skill 不复制其目录 Owner 职责。
4. 需要函数分类时读取 `caller-classification.md`，用目录 + 副作用双判据判定业务函数与工具函数。
5. 需要隔离与版本检查时读取 `function-versioning.md`、`single-file-single-function.md`，使用 `micro_function.py check` 辅助检查，并按实际源码范围和符号身份复核。

## 七项核心原则

1. **函数最小控制范围**：函数只做一件事，边界情况最少化。行数与参数数值判据（单文件 200 行、单函数 80 行、参数 ≤2）引用 `code-quality-rules`，不重复定义；多版本文件的行数门禁按「扣除已过期版本函数行数」计算。
2. **业务函数单一调用方**：单一调用方约束作用于入口函数——外部调用方永远只调无后缀入口函数。出现第二个调用方时，克隆为独立函数单元各自演进（clone-and-own），禁止在共享函数里加分支或 flag。判据见 `caller-classification.md`。
3. **业务函数单文件函数单元**：一个业务函数单元独占一个文件——1 个无后缀入口函数 + 该单元全部 `_vN` 版本实现函数，文件名即入口函数名。多个微函数单元按业务能力、数据对象、处理类别或生命周期关联紧密时，可在项目允许的业务目录下归组；不改变单文件单元约束，无共同分组需求时允许平铺。纯工具函数、DTO/实体定义、常量/声明式数据表允许多个共存一文件，避免碎片化。详见 `single-file-single-function.md`、`micro-business-groups.md`。
4. **函数版本迭代（实现只增不改）**：实现函数首版即 `名_v1`；每次修改函数都不修改原函数——已提交的 `_vN` 实现函数体代码永不原地改动，任何修改（含 bug 修复、优化、行为变更）一律新增 `名_v2`、`名_v3` 递增版本，然后把入口调用改指新版本；旧版本加机器可读过期标记（含 `deprecated-by: <新版本名>` 键）后全部保留在同文件，过期标记等纯注释改动是旧版本唯一允许的修改；入口函数是唯一可修改的切换点，只做转发、禁止写业务逻辑；实现函数只能被本文件入口调用，外部文件禁止直接引用 `_vN` 实现；版本切换必须走契约冻结基线对比。详见 `function-versioning.md`。
5. **函数相互独立**：函数只经参数与返回值交互，禁止共享可变模块级状态；内部实现变化默认保持对外结果，需求明确要求行为变更时按契约冻结规则声明并核验差异。
6. **增量单测门禁**：以 git diff 界定增量，新增或修改的函数收口前必须有对应单元测试且通过，否则阻断；每个业务函数的用例必须覆盖主路径 + 边界情况 + 异常路径三类，缺一类即 FAIL；存量函数不追溯。详见 `incremental-unit-test-gate.md`。
7. **契约冻结**：被 ≥2 处引用的函数、以及任何版本切换（入口从 `_vN` 改指 `_vN+1`），改动前必须冻结输入输出黄金基线，改动后对比确认结果不变或显式声明变更；沿用 `reference-parity-golden-test-rules` 的冻结语义与「故意改错期望值验证测试会红」反向验证法。详见 `contract-freeze.md`。

## 业务函数与工具函数判据（目录 + 副作用双判据）

- **目录初判**：业务源码中的 `service/`、`controller/`、`router/`、`migrate/`、`migration/` 默认纳入检查。其他业务目录通过 `--business-path` 明确加入；识别出的无法归类源码变更必须先明确业务或非业务范围。当前机器检查只支持 Go；识别出的其他语言业务变更必须阻断并交对应语言流程验证。源码识别按 `scripts/micro_history.py` 的扩展名清单进行，清单未涵盖的语言须人工核对，不能据脚本通过推断已覆盖。
- **副作用复核**：写库、发请求、改状态、发事件、业务编排、业务校验即业务函数；纯转换、格式化、解析且无副作用即工具函数。
- **边界个案**：纯转换经人工分类并标注后，只有 Go 语法树能保守证明无副作用时才自动排除；无法证明时阻断并交人工处理。
- 工具函数照旧归 `common-util-rules` 复用优先，不强制入口/版本结构。

## exemption 口径

- 沿用 `code-quality-rules` 的 `// exemption: [理由]` 格式与 6-review 核验，不新设标记体系。
- 本规则仅新增理由类别：`single-caller`（单一调用方豁免）、`single-file`（单文件函数单元豁免）、`contract-freeze`（契约冻结豁免）。

## 与相邻 Skill 的边界

详见 `references/boundaries.md`。摘要：

- `code-quality-rules`：拥有 200/80/≤2 数值判据与 exemption 格式；本规则只做可执行校验与调用方维度。
- `test-strategy-rules` / `test-program-rules`：拥有根 `test/` 镜像落点与 Go 测试路径；单测门禁消费其落点，不另立。
- `reference-parity-golden-test-rules`：仅借用冻结语义，不接管移植一致性本体。
- `common-util-rules`：管工具函数复用与 7 天冻结，边界互指。
- `code-change-finalization-gate-rules`：消费本 skill 的 `micro_function.py check` PASS/FAIL。
- `codegraph-analysis-rules`：`callers` 结果作调用方计数证据。
- `package-structure-rules`：唯一目录 Owner。
- `code-style-consistency-rules`：静态路由登记目标。
- `continuous-code-quality-supervisor-rules`：owner-routing-matrix 消费方。

## 执行入口

- 触发、标记和守护：`references/trigger-and-marker.md`。
- 业务/工具函数判据与克隆模式：`references/caller-classification.md`。
- 单文件函数单元结构：`references/single-file-single-function.md`。
- 微业务分组准入、命名与平铺例外：`references/micro-business-groups.md`。
- 版本迭代与只增不改铁律：`references/function-versioning.md`。
- 增量单测门禁与三类用例：`references/incremental-unit-test-gate.md`。
- 契约冻结：`references/contract-freeze.md`。
- 检查脚本：`scripts/micro_function.py check`、`check --detect-new`、`init`。`check` 使用 Go 类型信息检查当前构建范围内的符号与调用方，并按 Git 基线核对历史版本；接口分派、反射、构建范围遗漏、基线不可读或迁移身份不唯一时停止。变更版本须提供逐单元执行证据；入口和格式见 `references/incremental-unit-test-gate.md`。运行前核实依赖属于 local，运行后人工核对旧、新样本的业务输入和契约覆盖。

## 通过标准

- 业务函数入口、调用方、单文件单元、版本结构、只增不改、增量测试与契约冻结均须符合规则；脚本只提供辅助线索，需结合符号级分析、实际测试运行及契约对比复核。
- 业务函数按「入口 + `_vN` 实现」组织为单文件函数单元，外部只调入口，版本切换只改入口一行。
- 新增/修改业务函数的单元测试覆盖主路径 + 边界 + 异常三类且通过。
- 不创建真实网络通信、数据库迁移、业务仓库迁移或 Git 历史写入。
