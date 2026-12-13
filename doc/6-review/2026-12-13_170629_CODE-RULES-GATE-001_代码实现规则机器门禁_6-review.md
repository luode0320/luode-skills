---
schema_version: 1
doc_id: "STYLE-CODE-RULES-GATE-001"
doc_type: style_regression
source_ids: ["TEST-CODE-RULES-GATE-01", "TEST-CODE-RULES-GATE-02"]
status: confirmed
version: "v1.0"
current_slice: "TASK-CODE-RULES-GATE-01"
updated_at: "2026-12-13 17:06:29"
template_version: "style-regression-v1"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 代码实现规则机器门禁落地风格回归

结论：本轮新增的五个门禁脚本、聚合器与 hook 安装器在写法、位置与格式上与项目既有约定一致，无风格跳变；影响：注释规则、代码风格规则、静态属性硬编码规则、代码目录存放规则、凭据落点规则、微函数规则六类软约束首次具备可执行强制点，提交前门禁从九步扩为十步；范围：本轮新增的二十个文件与修改的二十九个文件，共四十七个文件，不含工作区内宿主运行时迁移的文档目录与其他会话遗留改动；非范围：不判断业务正确性、不重新验需求覆盖、不作发布放行、不为语言未被覆盖的微函数形态背书；变化：注释头门禁、凭据落点门禁、硬编码门禁接入提交前编排器，微函数门禁与落点门禁在无适用场景时显式输出 SKIP 原因而不静默消失；完成标准：八个命中检查步骤全部通过、真实测试无新增失败、字节码残留归零；术语说明：风格回归指只检查写法、位置、格式与既有习惯，不判断业务正确性；验证状态：全量测试五百三十九项与基线逐条一致，新增专项用例二十一项全过，四个门禁入口实测不再产生字节码残留。

## 文档信息

| 字段 | 内容 |
| --- | --- |
| 关联任务 | TASK-CODE-RULES-GATE-01（来源对象：本轮用户批准的「代码实现规则弱约束优化升级」C 方案，本轮未单独产出需求主文档） |
| 验证记录 | TEST-CODE-RULES-GATE-01、TEST-CODE-RULES-GATE-02 |
| 规则来源 | code-style-consistency-rules、comment-rules、code-quality-rules、common-util-rules、package-structure-rules、micro-function-rules、knowledge-flow、test-program-rules |

## 检查范围

检查本轮新增的硬编码门禁、凭据落点门禁、聚合器与 hook 安装器等二十个文件，以及修改的 AGENTS.md、CLAUDE.md、八个 Skill 正文与 references、四个测试文件等二十九个文件。本轮未改动宿主钩子配置、宿主程序与任何业务代码，未执行任何 Git 写历史操作。

## 真实测试前置证据

专项用例实跑聚合门禁、硬编码门禁与凭据落点门禁的测试文件全部通过；全仓 python -B test/run_python_tests.py 实跑五百三十九项，与实施前基线的三十一条失败项逐条完全一致，零新增、零消失。风格回归以该全量测试为真实测试前置，不以流水线输出冒充测试通过。

## 完成标准

本轮改动位点无格式漂移、无命名跳变、注释分层正确、函数签名无越界、脚本行数未超上限、测试资产归位正确，全量测试已先行通过且无新增失败。

## 6-review 结论

STYLE: PASS

## 检查清单

| 检查项 | 结论 | 证据 |
| --- | --- | --- |
| STYLE-01 格式与编码 | 通过 | 本轮四十七个文件实测 UTF-8 无 BOM、CRLF 0、尾随空白 0、均以换行结尾 |
| STYLE-02 命名 | 通过 | 脚本名沿用被测规则域前缀 check_ 与模块名 hardcode_/credential_/code_rules_；测试文件落在根 test/ 对应镜像目录且不用 test_ 前缀 |
| STYLE-03 注释分层 | 通过 | 新增函数头补齐 [参数]、[返回]、最近修改时间 三要素；注释头门禁输出 HEADER: PASS |
| STYLE-04 函数签名 | 通过 | 新增函数参数与返回值均不超过两个，多参数场景统一收敛为字典或结构体 |
| STYLE-05 结构与落点 | 通过 | 门禁脚本按规则域就近落点，共享原语 scan_scope.py 置于 git-collaboration-rules/scripts/；脚本行数全部不超过二百行，最大一百九十四行 |
| STYLE-06 公共复用与工具落点 | 通过 | 硬编码门禁对重复业务字面量出报告；硬编码门禁输出 HARDCODE: PASS |
| STYLE-09 测试资产与编码前契约 | 通过 | 新增用例落在根 test/ 并按被测目录镜像；测试污染扫描输出 POLLUTION: PASS |
| STYLE-10 微函数结构 | 通过 | 微函数门禁在本仓库无 go.mod 时显式输出 SKIP 与原因；已用临时 Go 夹具实测真实违规可被检出 |

## 问题与修复

本轮八个命中步骤首次检查即通过，无风格类问题需要修复。检查中发现并修复两项工程缺陷：① 凭据落点测试调起门禁脚本时未带 -B 参数，导致被测生产模块被编译成字节码写回生产目录；已在该调用补 -B，并在三个门禁脚本的本地模块导入前设置 sys.dont_write_bytecode = True，四个入口实测均不再产生字节码残留。② 自举校验时发现权威源 `bootstrap_agents.sh` 中受管章节「已知限制」一句与规则文件措辞不一致，漏掉「不适用时显式输出 SKIP 原因而不是从报告中消失」这半句；已同步修正权威源并重跑自举，两次运行 md5 一致、幂等通过，两个规则文件正文完全一致。

图片资产决策：N/A + 原因：本轮检查的是写法、位置与格式，不产出视觉证据 + 证据：检查输出与引用均为文本。

## 范围外说明

业务正确性、需求覆盖与发布放行：N/A + 原因：不属于 6-review 职责，分别由真实测试与实施总览的验收追踪负责 + 证据：全量测试基线对账与实施计划 AC 追踪矩阵。

## 执行附录

EVIDENCE-CODE-RULES-GATE-STYLE-001：静态 Owner 路由按本轮变更路径推导检查步骤，逐项核对编码、命名、注释、函数签名、结构落点、公共复用与测试资产归位。

EVIDENCE-CODE-RULES-GATE-STYLE-002：编码核查输出为本轮四十七个文件 BOM False、CRLF 0、尾随空白 0、均以换行结尾；注释闸门输出为 HEADER: PASS，硬编码闸门输出为 HARDCODE: PASS，凭据闸门输出为 CREDENTIAL: PASS。

EVIDENCE-CODE-RULES-GATE-STYLE-003：聚合门禁输出为 HEADER、CREDENTIAL、HARDCODE 三项 PASS，MICRO 与 PLACEMENT 两项 SKIP 并各自附不适用原因，退出码 0；凭据门禁对违规样例输出文件与行号且不回显原值，退出码 1。

## 追踪附录

TEST-CODE-RULES-GATE-01 → EVIDENCE-CODE-RULES-GATE-STYLE-001 → STYLE-CODE-RULES-GATE-001。

TEST-CODE-RULES-GATE-02 → EVIDENCE-CODE-RULES-GATE-STYLE-002 → STYLE-CODE-RULES-GATE-001。
