# 吸收裁决表（manual-testcase-delivery-rules）

外部来源：WalletFlutter 项目本地 skill `code-to-excel-testcase`（只读引用，源未删除）。
裁决口径：`skill-absorption-rules` 三态（合并 / 改写 / 拒绝）+ 形态分离 + 方法类零复制 + agent 通用性。
来源路径、只读基线与落点台账见 `references/source-notes.md`。

## 1. 逐条裁决

| # | 来源原子条目 | 吸收前本地现状 | 裁决 | 落点 | 整理去重 |
| --- | --- | --- | --- | --- | --- |
| 1 | 代码是信息来源不是用例内容，读者是手工测试人员 | 测试域无此交付视角 | 合并 | SKILL.md §1 | 新文件，无重复 |
| 2 | 从分支、枚举、空值、数值边界提取业务规则（只作内部草稿） | `test-case-design-methods.md` 有黑盒五法但无「从代码反向提取」动作链 | 合并 | SKILL.md §2.1 | 只写怎么抽，方法定义引用权威 |
| 3 | 翻译硬约束（禁类名、字段名、枚举、返回值、文件行号）+ 对照示例 | 本地零覆盖 | 合并 | SKILL.md §2.2 | 示例通用化为「代币 A / 地址格式」，不带 XDC、BIP44 等领域词 |
| 4 | 固定 6 列字段与填写要求 | 本地零覆盖（apifox 是接口字段模板，TAPD 是另一套列） | 合并（平台化） | SKILL.md §3 + TAPD 字段映射 | 明确默认模板与「表头以目标平台为准」，写清 6 列不等于 TAPD 列 |
| 5 | 步骤与预期条目一一对应、多行进单格并自动换行 | 本地零覆盖 | 合并 | SKILL.md §3 硬约束 | 与 §6 的 E-8 合并为同一判据，不两处各写 |
| 6 | 覆盖度要求（每规则至少一条正常、每边界至少一条、异常优先真实场景、不拆同义句） | `test-case-design-methods.md` 更系统 | 保留本地 + 引用 | SKILL.md §4 | 五法表、维度裁剪、四性检查全部引用，禁止复制 |
| 7 | 场景 A：openpyxl 写 xlsx（样式、冻结首行、Sheet2 统计） | 测试域无生成范式 | 合并 | SKILL.md §5 场景 A | 「Claude Code / 命令行」改为「能跑 Python 的环境」 |
| 8 | 场景 B：UTF-8 CSV + 双引号转义 | 本地零覆盖 | 合并 | SKILL.md §5 场景 B | 与场景 A 共用同一列契约 |
| 9 | 交付前 8 条自检清单 | 本地零覆盖 | 合并（升级为机器门禁） | SKILL.md §6 + `scripts/check_testcase_echo.py` | 8 条与脚本 E-1~E-8 一一编号 |
| 10 | 源 §6 的单行正则片段 | 无 | 合并（修正） | `scripts/echo_rules.py` | 加编号、分级、行列定位、列契约参数；中文 UI 文案误报用样本锁死 |
| 11 | 只能靠改代码或改库触发的分支不进表，单列建议单测清单 | 本地无此清单 | 合并 | SKILL.md §7 | 通道分离口径互引 `test-strategy-rules`，不重复通道定义 |
| 12 | 前置条件禁止写成造数据描述 | 本地无 | 合并 | SKILL.md §3 前置条件列要求 + E-5 | 归入列契约，不单独成节 |
| 13 | 源头部 `when_to_use` 字段 | 本仓 frontmatter 只含 `name` + `description` | 合并（改写） | SKILL.md frontmatter | 不引入外部字段 |
| 14 | 源目录结构与 `.claude/skills/` 落点 | 本仓要求通用落点 | 拒绝 | — | 理由见 `references/source-notes.md` §3 |
| 15 | 表头必须一字不差、平台按表头导入 | 只有单平台证据 | 改写 | SKILL.md §3 | 改为以目标平台模板为准，并标未验证 |

## 2. 净增减

| 项 | 行数 | 说明 |
| --- | --- | --- |
| SKILL.md | 164 | 10 节，含 6 列契约、TAPD 映射、E-1~E-8 自检表 |
| scripts/echo_rules.py | 136 | 正则、命中模型与扫描逻辑 |
| scripts/check_testcase_echo.py | 105 | CLI、读取与报告 |
| references/source-notes.md | 67 | 来源与落点台账 |
| workbuddy-absorption-map.md | 64 | 本文件 |
| test/.../check_testcase_echo_test.py | 71 | 6 个用例 |
| test/.../samples/*.csv | 4 | clean / dirty / header_wrong / warn_only |
| 编码skill.md | +1 | 测试域表登记 |
| test-strategy-rules/SKILL.md | +1 | 互引指针 |

拒绝 1 条（外部目录形态），改写 3 条（agent 措辞、表格绝对承诺、自检正则），方法类零复制约省 3 KB 重复正文。

## 3. 同域扫描结论

扫描范围：`test-strategy-rules` / `functional-validation-rules` / `test-regression-rules` / `test-program-rules` / `apifox-cli__skillhub` / `tapd-openapi`。

| 检查项 | 扫描方式 | 结论 | 证据 |
| --- | --- | --- | --- |
| 重复段落 | 六目录搜「用例表 / 六列 / 6 列 / 步骤描述类型 / 翻译硬约束 / 规则编号」 | PASS | 唯一命中是 `test-strategy-rules/SKILL.md` 本次新增的互引指针，以及 `apifox-cli__skillhub/workbuddy-absorption-map.md` 的历史登记行；无第二份列契约或翻译硬约束正文 |
| 门控层叠 | 六目录搜「交付前自检 / check_testcase / 零代码符号」 | PASS | 六目录零命中，用例表交付闸门只有本 skill 一处 |
| 散落产物 | 仓库搜 `*testcase*` | PASS | 仅本 skill 的脚本与测试各 1 个，无另立的生成器或模板副本 |
| 引用链 | 逐路径存在性检查 | PASS | SKILL.md、两个脚本、测试、`test-case-design-methods.md`、`tapd-openapi/SKILL.md`、`apifox-cli__skillhub/SKILL.md` 全部存在 |

## 4. 编号命名空间消歧

`apifox-cli__skillhub` 的 `test-case-generation.md` 用「规则 E-1」指接口用例正向分层规则，本 skill 的 E-1~E-8 是交付前自检规则号。两者域不同，不做跨域统一编号，SKILL.md §6 已在表头写明编号作用域；若将来需要全局唯一编号，由 `skill-absorption-rules` 统一裁决，本 skill 不单方面改名。

## 5. 未验证项

| 项 | 状态 | 影响 |
| --- | --- | --- |
| 6 列是否为某平台的真实导入模板 | 未验证（仓库内仅 WalletFlutter 一处记载） | 平台列名不同则替换表头，步骤与预期写法不变 |
| 交付后的用例由谁执行、是否回归 | 不在本 skill 范围 | 执行归 `functional-validation-rules` / `test-regression-rules` |
