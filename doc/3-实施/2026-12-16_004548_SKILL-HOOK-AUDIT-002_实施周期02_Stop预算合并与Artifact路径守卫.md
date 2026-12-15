---
schema_version: 1
doc_id: CYCLE-SKILL-HOOK-02
doc_type: implementation_cycle
source_ids: [SKILL-HOOK-AUDIT-002, CYCLE-SKILL-HOOK-01]
status: confirmed
version: 1
current_slice: SLICE-01
updated_at: 2026-12-16 00:45
template_version: v1
complexity: S3
baseline_commit: f77eec1ffbe411a8899fb78b2a4758427135267a
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# Skill 补充 Hook 实施周期 02 Stop 预算合并与产物路径守卫

结论：下一轮按七个最小任务先裁决并合并 Stop 事件预算，再为产物路径新增工具调用前的守卫，随后修正会话启动提醒通道，最后收口回归与交接。影响：Stop 事件改由一个处理器承担代码规则与测试污染两项检查，产物路径检查新增一个校验脚本、一个包装脚本与一份声明，会话启动新增一个只读提醒脚本，用户级 Hook 配置文件由三个处理器变为四个。范围：覆盖阶段零至阶段四的裁决、规格与任务拆分，并冻结阶段四的入口改造清单。非范围：本计划不写实现代码、不改任何 SKILL.md 与既有脚本、不装载 Hook 声明、不执行任何 Git 写历史动作。变化：先只读核验装载器清理能力与耗时预算，再实测工具调用前事件字段，随后改包装脚本与声明并清理孤儿条目，再实现产物路径校验与守卫，之后新增会话启动提醒，最后全量回归并更新交接。完成标准：七个任务的验收命令逐条取得预期退出码，计划文档与测试主文档的文档门禁全部通过，工作树只有计划文档与项目状态文件两类改动，提交动作留到用户当轮授权之后。术语说明：Stop 预算指同一事件下全部处理器共享的十五秒总时限；孤儿条目指声明文件删除后仍留在用户级配置里的托管处理器；守卫指在工具调用发生前拦截不合规写入的只读检查程序。验证状态：本计划依据本轮只读实测、源码阅读与命令输出撰写，字段探针与用户级配置写入安排在实施任务内现场执行。

## 文档信息

| 项目 | 内容 |
| --- | --- |
| 文档标识 | `CYCLE-SKILL-HOOK-02` |
| 来源对象 | `SKILL-HOOK-AUDIT-002`，来源审计文档为 `doc/3-实施/2026-12-15_212835_SKILL-HOOK-AUDIT-002_33个skill脚本入口盘点与hook可装载分档.md`；上游周期为 `doc/3-实施/2026-12-15_224004_SKILL-HOOK-AUDIT-002_实施周期01_Stop门禁首批Hook接入与验证.md` |
| 版本 | `v1` |
| 状态 | `confirmed`，本计划作为下一轮开工基线 |
| 当前切片 | `SLICE-01`，阶段零至阶段四的规格固化 |
| 任务分级 | `S3`，涉及公共 Hook 层资产、用户级配置、工具调用前拦截与跨项目会话隔离 |
| 代码基线 | 分支 `main`，提交 `f77eec1ffbe411a8899fb78b2a4758427135267a` |
| 前序处置 | 周期 01 已交付两条 Stop 处理器与三份声明，用户级配置现为三个处理器；本周期承接其预算与扩展余量问题 |

图片资产决策：N/A，原因：本计划只包含 Mermaid 文本图，不含任何位图，证据：全文没有 Markdown 图片语法，两个图形均为 Mermaid 代码块。

## 当前代码/文档基线

| 对象 | 基线事实 | 本周期处理 |
| --- | --- | --- |
| Git 状态 | 撰写前 `git rev-parse HEAD` 为 `f77eec1ffbe411a8899fb78b2a4758427135267a`，分支 `main`，`git status --porcelain --untracked-files=normal` 行数为 0 | 开工前复核提交与工作树，不回退也不擅自提交 |
| 用户级配置 `C:/Users/luode/.minimax/hooks.json` | 1486 字节，SHA-256 为 `6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b`，`enabled` 为真，含三个处理器：启动事件 `hook-framework:bootstrap-sync` 超时 5；Stop 事件 `hook-framework:repo-diff-gate` 超时 6，命令含 `--check code-rules`；Stop 事件 `hook-framework:repo-test-pollution-gate` 超时 8，命令含 `--check test-pollution` | 本周期经用户当轮授权后写入，目标为四个处理器、超时集合 5、10、3、2 |
| 现行声明目录 `hook-framework-rules/references/hooks/` | 三份声明：`bootstrap-sync.hook.json`、`repo-diff-gate.hook.json`、`repo-test-pollution-gate.hook.json`；`repo-diff-gate.hook.json` 的事件为 `stop`、id 为 `repo-diff-gate`、超时 6、命令含 `--check code-rules` | 改 `repo-diff-gate.hook.json` 命令与超时，删除 `repo-test-pollution-gate.hook.json`，新增两份声明，最终为四份 |
| Stop 包装脚本 `hook-framework-rules/scripts/hooks/repo_stop_gate.py` | `REPO_ROOT` 取脚本路径向上三级；`CHECK_SCRIPTS` 仅含 `code-rules` 与 `test-pollution` 两个键；`GIT_STATUS_TIMEOUT_SECONDS` 为 3；`MAX_STDERR_BYTES` 为 1600；`MAX_CHILD_OUTPUT_BYTES` 为 1400；退出码 0 放行、1 告警、2 阻断；`stop_hook_active` 为真与仓库外工作目录均静默退出 0 | 新增 `repo-closeout` 综合检查，复用一次 `git status` 结果顺序执行两个子检查，保留两个旧检查名供测试复用 |
| 装载器与合并模块 | `hook_loader.py` 的 `prepare_sync` 只做校验、读取已有配置、逐条合并、限额预检与字节比较；`spec_merger.build_document` 只遍历当前声明条目；`host_document.find_managed` 只用于查找，`merge_declaration` 只做原地替换或新增分组；全模块没有删除托管条目的入口 | 删除声明不会自动清理用户级配置中的孤儿条目，方案 A 必须附带一次受控清理 |
| 宿主 Hook 语义文档 `C:/Users/luode/.minimax/.builtin-skills/minimax-code-product/references/hooks.md` | 同一事件的全部匹配 Hook 共享 15 秒预算，会话结束事件为 3 秒；`timeout` 取值 1 至 10；退出码 0 为成功，退出码 2 为阻断，其他非零视为失败且不阻断；工具调用前事件退出码 2 表示拒绝该次调用并把标准错误交给模型；Stop 事件退出码 2 触发续跑且续跑上下文 `stop_hook_active` 为真；启动事件与提示提交事件的纯文本标准输出在退出码 0 时作为上下文，启动事件退出码 2 无效果 | 作为阶段零与阶段三的判据来源；阶段三的提醒通道必须改正为纯文本标准输出加退出码 0 |
| 运行环境档案 `hook-framework-rules/environment-data/reference-agent.profile.json` | 事件别名含 `pre_tool_use` 与 `session_start`；匹配表达式的不支持事件仅 `user_prompt_submit` 与 `stop`，分隔符为 `|`，最大长度 256；超时范围 1 至 10；处理器上限 64；配置上限 262144 字节；用户级作用域为数据目录下 `hooks.json` | 工具调用前事件允许使用匹配表达式，Stop 与提示提交事件禁止 |
| 产物规则 `artifact-storage-rules/SKILL.md` 与 `references/path-map.yaml` | 活动产物时间前缀固定 `YYYY-MM-DD_HHmmss`；`doc/5-tests/` 只承载扁平测试主文档，`doc/5-tests/基线/` 是唯一豁免子目录；位图统一落 `doc/data/images/` 并用 `/` 分隔的相对路径引用；文档必须声明图片资产决策；路径图 `version` 为 11，含 `entry_files`、`directories`、`policies` 三类键，无命名豁免键 | 新增 `naming_exemptions` 键并把版本升到 12；豁免只来自路径图，不写死在脚本里 |
| 文档质量档案 `delivery-rules/references/document-quality-profiles.yaml` | 图片口径包含相对路径、非空替代文本、图片编号、资产清单、禁止远程图片与禁止内嵌数据；`implementation_cycle` 档案要求五处固定章节、两组以上任意章节、编号前缀、至少两个图形与四张表格 | 阶段二的判据与图片口径对齐，避免两套口径 |
| 四项候选入口现状 | `code-style-consistency-rules/scripts/static_owner_router.py --root .` 输出 0 字节且退出码 0，属假绿灯；`package-structure-rules/scripts/placement_catalog.py` 无摘要模式；`delivery-rules/scripts/validate_engineering_docs.py`、`planning-rules/scripts/check_plan_readiness.py`、`test-strategy-rules/scripts/scan_test_pollution.py`、`memory-rules/scripts/validate_handoff_packet.py` 均要求显式路径参数 | 阶段四只冻结改造点与验收命令，本周期不实施 |
| 目录与测试入口 | `test/` 下 24 个 skill 子目录与 `test/run_python_tests.py` 全量入口；`test/test-asset-governance/` 已有三份产物规则测试；`test/hook-framework-rules/` 有 15 份测试文件；`doc/5-tests/` 有 2 份测试主文档 | 新增两份测试文件，测试主文档追加一份 |
| 项目状态与归档 | `PROJECT_CURRENT.md` 为 13322 字节，`archive_project_current.py --check` 输出 `ARCHIVE: PASS（13322 字节 / 3 个日期小节，未超阈值）` 且退出码 0 | 阶段三的提醒数据源；收口时在顶部日期小节追加交接 |

## 当前周期目标、边界与进入条件

### 当前周期目标

把追加 Hook 检查能力所需的三项前置决策收敛成可直接开工的规格：其一，裁决 Stop 十五秒预算的去向，给出合并方案与保持方案各自的判据、预算账与后果；其二，实测工具调用前事件的输入字段，确定目标路径键名，为产物路径守卫提供唯一依据；其三，为产物路径守卫、会话启动提醒与三项入口改造写出逐条判据、扫描范围、退出码与验收命令。七个最小任务按顺序执行后，用户级配置由三个处理器变为四个，Stop 事件的总声明预算由 14 秒降为 10 秒，产物路径检查在工具调用前生效。

### 边界

- 仓库内只允许新增 `artifact-storage-rules/scripts/check_artifact_layout.py`、`hook-framework-rules/scripts/hooks/artifact_path_guard.py`、`hook-framework-rules/scripts/hooks/project_state_reminder.py`、两份新声明、两份新测试与一份测试主文档；只允许修改 `repo_stop_gate.py`、`repo_stop_gate_test.py`、`repo-diff-gate.hook.json`、`path-map.yaml`、`字典.md`、`skill-dictionary/data.js` 与 `PROJECT_CURRENT.md`；只允许删除 `repo-test-pollution-gate.hook.json`。
- 仓库外只允许写入 `C:/Users/luode/.minimax/hooks.json`，且必须在用户当轮显式授权的实施轮内执行，写入前必须先备份到 `D:/tmp`。
- 本周期不修改任何 `SKILL.md` 的正文与描述，不修改 `AGENTS.md` 与 `CLAUDE.md`，不改变任何既有检查脚本的判据。
- 阶段四的三项入口改造只写规格与验收命令，不写实现。

### 进入条件

1. `git rev-parse HEAD` 等于 `f77eec1ffbe411a8899fb78b2a4758427135267a`，或其后仅出现 `doc/` 内的追加提交。
2. `git status --porcelain` 为空，或仅有本计划文档一行未跟踪记录。
3. 用户级配置存在且 SHA-256 等于 `6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b`；实现轮开工时若哈希不同，先备份再比对差异，差异来自其他会话则停止。
4. `code_rules_gate.py --root . --diff-only`、`scan_test_pollution.py --root . --diff-only`、`archive_project_current.py --check` 三项退出码均为 0。
5. 实施轮已取得写用户级配置的当轮显式授权；未取得授权时只执行 `TASK-01` 与 `TASK-02` 的只读部分，其余任务停止。

### 收口条件

本周期完成条件为下列五项同时成立：七个最小任务的验收命令全部取得预期退出码；计划文档与测试主文档的格式、标点与开工就绪门禁全部通过；用户级配置回读为四个处理器且超时对应正确；工作树只含预期新增、修改与一处删除，暂存区为空，提交未变；交接段写入 `PROJECT_CURRENT.md` 顶部日期小节。

## 阶段 0：Stop 十五秒预算去向裁决

### 方案 A 与方案 B 对照

| 维度 | 方案 A 合并 | 方案 B 保持 |
| --- | --- | --- |
| 声明形态 | `repo-diff-gate.hook.json` 保留 id 与处理器名，命令改为 `--check repo-closeout`，超时由 6 改为 10；删除 `repo-test-pollution-gate.hook.json` | 两份 Stop 声明原样保留，超时 6 与 8，合计 14 秒 |
| Stop 声明预算 | 10 秒，占同事件 15 秒的三分之二，留 5 秒给未来同事件处理器 | 14 秒，仅余 1 秒，无法再加入任何 Stop 处理器 |
| 每次结束回复的子进程数 | 一次 `git status` 加两个检查子进程，顺序执行，前一步阻断即跳过后续 | `git status` 两次加两个检查子进程，分属两个处理器 |
| 用户级配置副作用 | 必须清理一个孤儿托管条目，属受控手工写入 | 无删除动作，装载器原地替换即可 |
| 测试与生成物影响 | `repo_stop_gate_test.py` 的声明断言需改，声明目录列表变化需刷新字典 | 无影响 |
| 语义清晰度 | 单一入口负责收口，名称 `repo-diff-gate` 与实际检查范围出现偏差 | 两个入口各自对应一个检查，名称与行为一致 |
| 失败面 | 一处异常会同时中断两个检查 | 两个检查互相独立 |

### 方案 A 的预算账

| 项 | 取值 | 依据 |
| --- | --- | --- |
| 声明超时 | 10 秒 | 环境档案上限为 10，取上限即用满单处理器允许值 |
| 内部子进程超时合计 | 9 秒 | `git status` 1 秒、代码规则聚合门禁 3 秒、测试污染扫描 5 秒 |
| 实测总耗时 | 约 3.79 秒 | 干净树守卫 0.13 秒，代码规则聚合门禁 0.735 秒，测试污染扫描 2.918 秒 |
| 实测余量 | 约 6.21 秒 | 10 秒减 3.79 秒，满足大于等于 1 秒的余量要求 |
| 最坏余量 | 1 秒 | 三个子进程都触顶 9 秒时，仍留 1 秒供解释器启动与收尾 |
| 与同事件共享预算的关系 | 10 秒小于 15 秒 | 删除第二份声明后同事件只剩一个处理器，不存在合计超限 |

内部超时取值理由：`git status` 的历史实测为 0.13 秒，取 1 秒是 7.7 倍余量；代码规则聚合门禁实测 0.735 秒，取 3 秒是 4.1 倍余量；测试污染扫描实测 2.918 秒，取 5 秒是 1.7 倍余量。三个内部超时之和为 9 秒，比声明超时少 1 秒，保证包装脚本先按退出码返回，而不是被宿主超时终止。

### 裁决规则、判据与后果

裁决结论：本周期执行方案 A。判定为方案 A 需要同时满足三条可复核判据。

1. `TASK-01` 的只读检索确认装载器与合并模块没有删除托管条目的入口，因此方案 A 必须自带受控清理步骤，清理步骤本身已在 `TASK-01` 的临时副本演练中验证通过。
2. `TASK-01` 的演练副本在删除指定处理器后回读为两个处理器、超时分别为 5 与 10，且重复执行不再改变字节与哈希。
3. 实施轮已取得写用户级配置的当轮显式授权。

三条判据任一不成立时切换方案 B，并停止 `TASK-03` 之后的声明改动，仅保留 `TASK-04` 至 `TASK-06` 的工具调用前与启动事件接入。不选方案 A 的后果是 Stop 事件只能停在 14 秒声明预算上，后续任何 Stop 检查都无处安放，且每次结束回复要付出两次解释器启动与两次 `git status`。不选方案 B 的后果是增加一次用户级配置受控清理、一处声明文件删除、五处测试断言修改与一次字典刷新，并且 `repo-diff-gate` 的名称与综合收口语义出现偏差。

### 孤儿托管条目清理规格

清理对象是 `hook-framework:repo-test-pollution-gate` 这一个处理器，不触碰其他条目，不整体覆盖配置文件。

| 步骤 | 动作 | 判据 |
| --- | --- | --- |
| 1 | 备份当前用户级配置到 `D:/tmp/hooks_user_backup_cycle02_<时间戳>.json`，记录字节数与 SHA-256 | 备份文件哈希与源文件一致 |
| 2 | 只读定位处理器所在事件名、分组序号与处理器序号，输出定位行 | 命中数恰为 1 |
| 3 | 读取配置文件，按定位结果删除该处理器；若删除后分组为空则一并删除该分组；以临时文件加原子替换写回 | 写入前后其他处理器的名称、命令、超时逐字段相等 |
| 4 | 回读并断言处理器总数为 2、名称集合为 `hook-framework:bootstrap-sync` 与 `hook-framework:repo-diff-gate`、超时为 5 与 10 | 全部成立且文件字节数小于 262144 |
| 5 | 再次执行同一清理脚本 | 输出字节一致，哈希不变，证明幂等 |
| 6 | 记录清理前与清理后的 SHA-256 | 前后哈希不同且已写入测试主文档 |

清理脚本放在 `D:/tmp` 且不进入仓库；若第 3 步或第 4 步失败，直接用第 1 步备份整文件恢复并重算哈希，不在失败现场反复改写。

## 阶段 1：pre_tool_use 契约真实验证

### 探针脚本与临时声明

探针脚本 `D:/tmp/pre_tool_use_probe.py` 的行为固定为：读取标准输入全文，按 JSON 解析，取顶层 `tool_name` 与 `tool_input`，把工具名、`tool_input` 的键名列表、每个键的值类型与长度、每个键值前 120 个字符的样本写入 `D:/tmp/pre_tool_use_probe.log` 单行 JSON，标准输出保持为空，退出码 0。临时声明 `D:/tmp/hook_probe/pre-tool-use-probe.hook.json` 的字段为：`spec_version` 取 `1.0`，`id` 取 `probe-pre-tool-use`，`event` 取 `pre_tool_use`，`matcher` 先取 `Write|Edit`，处理器名取 `probe:pre-tool-use`，超时取 3，命令使用 `{repo_root}` 占位符与 Windows 字段。

该探针必须在实施阶段作为第一个任务执行，并且在本计划阶段不装载任何声明，也不改动仓库内声明目录。

### 验证步骤

| 步骤 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 1 备份 | `cp C:/Users/luode/.minimax/hooks.json D:/tmp/hooks_user_backup_cycle02_<时间戳>.json` 后比对哈希 | 两个哈希相同，字节数 1486 | 0 |
| 2 装载探针声明 | `hook_loader.py --spec D:/tmp/hook_probe/pre-tool-use-probe.hook.json --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope user --apply` | 输出处理器数量 3 到 4，目标为用户级配置 | 0 |
| 3 触发一次写工具 | 在 `D:/tmp` 下新建一个探针目标文件 | 探针日志文件被创建 | 0 |
| 4 读日志 | `cat D:/tmp/pre_tool_use_probe.log` | 恰 1 行 JSON，`tool_name` 非空，键名列表非空 | 0 |
| 5 断言字段 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/assert_probe.py` | 断言 `tool_input` 含目标路径键，并打印实测键名 | 0 |
| 6 恢复配置 | `cp D:/tmp/hooks_user_backup_cycle02_<时间戳>.json C:/Users/luode/.minimax/hooks.json` 后比对哈希 | 哈希等于 `6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b`，处理器 3 个 | 0 |

要确认的字段有两项：`tool_name` 的实际取值是否与 `Write|Edit` 匹配表达式命中一致；`tool_input` 中目标路径的键名是 `file_path`、`path` 还是其他名称。第 5 步的断言脚本按 `file_path` 与 `path` 依次尝试，命中即打印键名并把结论写入测试主文档。

### 失败回退路径

若第 3 步日志未生成，说明该事件在真实会话中不发散上下文，此时执行第 6 步恢复配置，并把阶段二降级为启动事件提示：`artifact_path_guard.py` 不实现，改为在 `project_state_reminder.py` 的提醒文本中追加产物落点提示，产物路径校验保留为人工只读入口。若第 5 步两个候选键名都不存在，同样恢复配置并降级，同时在测试主文档记录实测键名与降级原因。任何回退都不得跳过第 6 步，避免用户级配置残留探针处理器。

## 阶段 2：artifact-storage-rules 路径守卫规格

### 两层结构与文件落点

校验层为 `artifact-storage-rules/scripts/check_artifact_layout.py`，只读，接受 `--root`、`--diff-only` 与 `--target`；判据数据全部从 `artifact-storage-rules/references/path-map.yaml` 读取。包装层为 `hook-framework-rules/scripts/hooks/artifact_path_guard.py`，读取工具调用前事件的标准输入，做仓库归属守卫，再以 `--target` 调用校验层。两层分离的理由是校验层可以人工运行与单测，包装层只处理宿主协议与退出码映射。

### 五条判据、扫描范围与豁免来源

| 编号 | 判据 | 扫描范围 | 豁免来源 | 结论与退出码 |
| --- | --- | --- | --- | --- |
| `R1` | 活动区新增或修改的 Markdown 文件名必须以 `YYYY-MM-DD_HHmmss` 加下划线开头 | `doc/1-架构`、`doc/2-需求`、`doc/3-实施`、`doc/4-bugs`、`doc/5-tests`、`doc/6-review` 下的 Markdown，`--diff-only` 时取 `git status --porcelain` 的新增与修改项，排除删除项 | 路径图 `naming_exemptions` 列表与 `entry_files` 中登记的固定中文入口文件名 | 违反阻断，退出码 2；仅缺来源对象标识时告警，退出码 1 |
| `R2` | `doc/5-tests/` 下不得新建子目录 | 新增路径中位于 `doc/5-tests/` 且深度大于一层的目录 | 路径图 `directories.test_baseline_dir`，即 `doc/5-tests/基线` | 违反阻断，退出码 2 |
| `R3` | 图片引用必须是相对路径、以 `/` 分隔、指向 `doc/data/images/`，不得出现盘符、根斜杠、反斜杠、远程协议与内嵌数据 | 活动区 Markdown 全文的图片语法 | 无豁免，判据与文档质量档案的图片口径一致 | 违反阻断，退出码 2 |
| `R4` | 每个活动区 Markdown 必须出现图片资产决策声明行，写法与文档质量档案一致 | 活动区 Markdown 全文 | 无豁免 | 缺行阻断，退出码 2；声明为 N/A 但缺原因或证据时告警，退出码 1 |
| `R5` | 图片扩展名限于 `.png`、`.jpg`、`.jpeg`、`.webp` | 活动区 Markdown 的图片引用 | 无豁免 | 违反阻断，退出码 2 |

路径图新增键位的具体写法：顶层新增 `naming_exemptions` 列表，首条为 `doc/5-tests/基线`，其余条目登记无法由 `entry_files` 推导的固定文件名，例如 `AGENTS.md`、`CLAUDE.md`、`SKILL.md`；`version` 由 11 升到 12。脚本只读取该键与既有 `entry_files`、`directories`，不在脚本内出现任何具体目录字面量。

### 三态退出码与误报处理

通过为退出码 0 且标准输出为空；告警为退出码 1 且标准输出一行 `ARTIFACT: WARN` 加条数；阻断为退出码 2 且标准输出每行一条 `ARTIFACT: FAIL` 加相对路径与判据编号。`--diff-only` 缺省开启，全量模式需显式关掉。误报处置只允许改路径图的 `naming_exemptions` 或 `policies`，并把改动理由写进任务记录；禁止在脚本里新增路径分支，禁止用注释标记在单篇文档上开豁免。修复后重跑同一条命令，输出必须回到退出码 0 且标准输出为空。

### 包装脚本与声明规格

| 项 | 规格 |
| --- | --- |
| 脚本路径 | `hook-framework-rules/scripts/hooks/artifact_path_guard.py` |
| 输入 | 标准输入 JSON，取 `cwd`、`tool_name`、`tool_input`；目标路径键名以 `TASK-02` 实测结果为准 |
| 工具过滤 | 由声明 `matcher` 过滤写与编辑类工具，脚本内不维护第二份工具名清单 |
| 归属守卫 | 解析 `cwd` 或目标路径，不在本仓库物理路径下时退出码 0 且零输出 |
| 判定路径 | 仅当目标为仓库内 `doc/` 下的 `.md` 或图片引用所在文档时调用校验层，其他路径退出码 0 |
| 退出码映射 | 校验层 0 映射放行 0；1 映射告警 1 并在标准错误输出一行；2 映射阻断 2 并把标准错误截断到 1600 字节以内 |
| 输出约定 | 标准输出恒为空；阻断首行固定为 `[artifact-layout-guard]` 加判据编号与相对路径 |
| 声明 | `hook-framework-rules/references/hooks/artifact-layout-guard.hook.json`，id 取 `artifact-layout-guard`，事件取 `pre_tool_use`，匹配表达式与实测工具名一致，处理器名取 `hook-framework:artifact-layout-guard`，超时 3 |
| 内部超时 | 调用校验层 2 秒，比声明超时少 1 秒 |

## 阶段 3：session_start 提醒通道修正

### 通道对比

| 项 | 错误写法 | 修正写法 |
| --- | --- | --- |
| 退出码 | 检查失败时返回 1 | 无论检查结果都返回 0 |
| 输出通道 | 失败原因写标准错误 | 失败时把单行提醒写标准输出 |
| 宿主行为 | 退出码 1 记为失败，内容不进入上下文，模型看不到提醒 | 退出码 0 时纯文本标准输出作为上下文注入 |
| 阻断能力 | 无，退出码 2 对启动事件无效果 | 无阻断能力，提醒只做提示 |

上一版第二批计划把该通道写成退出码 1 加标准错误，本周期判定为通道错误，并以本表的口径替代。

### 声明与预算

| 项 | 规格 |
| --- | --- |
| 脚本路径 | `hook-framework-rules/scripts/hooks/project_state_reminder.py` |
| 数据源 | 以内部超时 1 秒调用 `context-recovery-rules/scripts/archive_project_current.py --check` |
| 归属守卫 | 比较环境变量 `MINIMAX_PROJECT_DIR` 解析出的物理路径与本仓库物理路径，不一致时退出码 0 且零输出 |
| 通过 | 输出含 `ARCHIVE: PASS` 时退出码 0 且标准输出为空 |
| 失败 | 输出含 `ARCHIVE: FAIL` 时标准输出一行中文提醒，说明项目状态文件需要归档并给出检查命令，退出码 0 |
| 异常 | 脚本缺失、超时或解析失败时退出码 0 且零输出，不打扰会话 |
| 声明 | `hook-framework-rules/references/hooks/project-state-reminder.hook.json`，id 取 `project-state-reminder`，事件取 `session_start`，处理器名取 `hook-framework:project-state-reminder`，超时 2，不带匹配表达式 |
| 预算 | 启动事件两个处理器超时 5 与 2，合计 7 秒，小于同事件 15 秒 |

### 与既有自举处理器的先后关系

自举处理器 `hook-framework:bootstrap-sync` 负责把声明目录同步进用户级配置，本提醒处理器只读仓库状态文件，两者没有共享状态与写入依赖，先后顺序不改变结果。产品文档没有规定同一事件多个处理器的执行顺序，本设计按无顺序依赖实现：提醒脚本不读取自举脚本的输出，也不依赖声明是否已经装载。启动事件合计 7 秒，留 8 秒余量。

## 阶段 4：P1 三项入口改造（周期 03 前置，本周期不实施）

| 改造项 | 现状证据 | 改造点 | 验收命令与预期退出码 |
| --- | --- | --- | --- |
| 假绿灯 `static_owner_router.py` | `--root .` 实测标准输出 0 字节、退出码 0，无内容也可视为通过 | 无违例时输出一行 `STYLE: PASS（扫描 N 个文件）`；有违例时输出逐条定位并以退出码 1 返回；扫描数为零时仍输出计数行 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B code-style-consistency-rules/scripts/static_owner_router.py --root .` 标准输出不少于一行，退出码 0 |
| 摘要模式 `placement_catalog.py` | 无摘要模式，接入 Hook 后输出体积不可控 | 新增 `--summary`，只输出一行统计，明细仍需显式参数 | `... -B package-structure-rules/scripts/placement_catalog.py --root . --summary` 标准输出恰 1 行，退出码 0 |
| 参数自治 | `validate_engineering_docs.py`、`check_plan_readiness.py`、`scan_test_pollution.py`、`validate_handoff_packet.py` 均要求显式文档或根路径 | 新增 `--latest` 取最近一份活动区文档，新增 `--staged` 取暂存区改动；两者互斥，缺省仍要求显式参数 | `... -B delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --latest --root .` 能定位到最近一份实施文档并输出校验结论，退出码 0 或 1 |

前置约束：任何把这三项入口接入 Hook 的周期，必须先完成本阶段改造并通过上表验收命令；在改造完成前接入，假绿灯会被当成通过，没有文档时的空扫描会被当成合规，缺参数会被当成运行失败。本周期只冻结改造点与验收命令，不写实现，也不修改这四个脚本。

## 周期内最小任务执行顺序

| 顺序 | 任务 | 所属阶段 | 产出 | 前置 | 验收 |
| --- | --- | --- | --- | --- | --- |
| 1 | `TASK-01` | 阶段 0 裁决与阶段 1 准备 | 只读核验台账与清理演练 | 进入条件全部满足 | `TEST-01` |
| 2 | `TASK-02` | 阶段 1 | 工具调用前字段探针结论 | `TASK-01` 判据成立 | `TEST-02` |
| 3 | `TASK-03` | 阶段 0 方案 A 实施 | Stop 合并与孤儿条目清理 | `TASK-01`、`TASK-02` 通过且已获写入授权 | `TEST-03` |
| 4 | `TASK-04` | 阶段 2 校验层 | 路径校验脚本、路径图豁免键、测试 | `TASK-02` 给出路径键名 | `TEST-04` |
| 5 | `TASK-05` | 阶段 2 包装层 | 守卫脚本、声明、测试 | `TASK-04` 通过 | `TEST-05` |
| 6 | `TASK-06` | 阶段 3 | 启动提醒脚本、声明、测试 | `TASK-03` 的声明目录清理完成 | `TEST-06` |
| 7 | `TASK-07` | 收口 | 字典刷新、显式同步、全量回归、测试主文档、交接 | `TASK-03` 至 `TASK-06` 全部通过 | `TEST-07`、`TEST-08` |

图形目的：把七个最小任务按前置依赖与方案 A 分支串成执行顺序；关联 ID：`AC-01` 至 `AC-12`、`TASK-01` 至 `TASK-07`。

```mermaid
flowchart TD
    S[开工复核] --> T1[TASK-01 只读核验与预算决算]
    T1 --> D{方案 A 三条判据全部成立}
    D -->|成立| T2[TASK-02 工具调用前字段探针]
    D -->|不成立| B[切换方案 B 并停止报告]
    T2 --> P{探针读到目标路径键}
    P -->|是| T3[TASK-03 Stop 合并与孤儿条目清理]
    P -->|否| R2[按 ROLLBACK-02 恢复配置并降级阶段二]
    T3 --> T4[TASK-04 路径校验层与豁免键]
    T4 --> T5[TASK-05 守卫包装层与声明]
    T5 --> T6[TASK-06 启动提醒通道]
    T6 --> T7[TASK-07 字典刷新 同步 回归 交接]
    T7 --> E[收口]
```

## 最小任务闭环

### TASK-01 只读核验、预算决算与清理演练

目标与文件位置：不写仓库文件；结论写入 `D:/tmp/stop_budget_ledger.md`，演练使用 `D:/tmp/hooks_orphan_drill.py` 与用户级配置副本 `D:/tmp/hooks_copy.json`。

前置依赖：进入条件全部满足；用户级配置哈希等于基线。

执行步骤：核对提交与工作树；记录用户级配置字节数与哈希；检索装载器与合并模块是否存在删除托管条目的入口；在副本上演练删除 `hook-framework:repo-test-pollution-gate` 并回读；把声明超时、内部超时、实测耗时与余量写进台账；复核三项只读基线命令。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 提交 | `git rev-parse HEAD` | `f77eec1ffbe411a8899fb78b2a4758427135267a` | 0 |
| 工作树 | `git status --porcelain --untracked-files=normal` | 仅本计划一行未跟踪记录 | 0 |
| 无清理入口 | `grep -rn "remove_managed\|delete_managed\|unmanage\|prune" hook-framework-rules/scripts` | 无匹配 | 1 |
| 配置哈希 | `sha256sum C:/Users/luode/.minimax/hooks.json` | `6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b` | 0 |
| 孤儿定位 | `grep -c "hook-framework:repo-test-pollution-gate" C:/Users/luode/.minimax/hooks.json` | `1` | 0 |
| 演练幂等 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/hooks_orphan_drill.py --config D:/tmp/hooks_copy.json --name hook-framework:repo-test-pollution-gate` | 首次输出处理器 3 到 2 与前后哈希，第二次输出字节一致 | 0 |
| 演练回读 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/hooks_orphan_drill.py --verify --config D:/tmp/hooks_copy.json` | 名称集合为自举与 `repo-diff-gate`，超时 5 与 10 | 0 |
| 只读基线 | `code_rules_gate.py --root . --diff-only` 与 `scan_test_pollution.py --root . --diff-only` | 末行 PASS | 0 |

停止条件：配置哈希与基线不符且差异来源无法确认；演练第 4 步回读不为两个处理器；检索发现装载器已有清理入口，此时重写方案 A 的清理规格并报告，不继续后续任务。

回滚方式：本任务无仓库改动，直接删除 `D:/tmp` 台账、演练脚本与副本即可，对应 `ROLLBACK-01`。

### TASK-02 工具调用前字段探针

目标与文件位置：仓库内不新增文件；临时文件为 `D:/tmp/pre_tool_use_probe.py`、`D:/tmp/assert_probe.py`、`D:/tmp/pre_tool_use_probe.log`、`D:/tmp/hook_probe/pre-tool-use-probe.hook.json`；备份 `D:/tmp/hooks_user_backup_cycle02_<时间戳>.json`。

前置依赖：`TASK-01` 通过；实施轮已获写用户级配置授权。

执行步骤：写探针脚本与断言脚本；备份配置并比对哈希；装载临时声明；在 `D:/tmp` 触发一次写工具；读日志并断言字段；恢复配置并复核哈希与处理器数；把实测字段写入测试主文档草稿。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 备份 | `sha256sum D:/tmp/hooks_user_backup_cycle02_<时间戳>.json` | 等于基线哈希 | 0 |
| 装载 | `hook_loader.py --spec D:/tmp/hook_probe/pre-tool-use-probe.hook.json --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope user --apply` | 处理器数量 3 到 4 | 0 |
| 探针日志 | `wc -l D:/tmp/pre_tool_use_probe.log` | `1` | 0 |
| 字段断言 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/assert_probe.py` | 打印工具名与目标路径键名 | 0 |
| 恢复 | `sha256sum C:/Users/luode/.minimax/hooks.json` | 等于基线哈希 | 0 |
| 恢复回读 | `grep -c "hook-framework:" C:/Users/luode/.minimax/hooks.json` | `3` | 0 |

停止条件：日志未生成或断言失败时，按失败回退路径恢复配置并降级阶段二，随后停止后续任务并报告；装载输出处理器数量不为 4 时停止，不重复装载。

回滚方式：恢复备份配置，删除 `D:/tmp/hook_probe`、探针脚本、断言脚本与日志，对应 `ROLLBACK-02`。

### TASK-03 Stop 合并与孤儿条目清理

目标与文件位置：改 `hook-framework-rules/scripts/hooks/repo_stop_gate.py`、`test/hook-framework-rules/repo_stop_gate_test.py`、`hook-framework-rules/references/hooks/repo-diff-gate.hook.json`；删除 `hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json`；用户级配置按阶段零清理规格处理。

前置依赖：`TASK-01` 与 `TASK-02` 通过；已获写用户级配置授权；备份文件仍然存在。

执行步骤：在包装脚本新增 `repo-closeout` 分支，复用守卫阶段的一次 `git status` 结果，顺序调用代码规则聚合门禁与测试污染扫描，任一子检查阻断即返回 2；把 `GIT_STATUS_TIMEOUT_SECONDS` 由 3 调为 1；保留 `code-rules` 与 `test-pollution` 两个单检查分支供测试复用；改声明命令与超时；把测试的声明断言改为只统计事件为 `stop` 的声明，并断言超时为 10；删除第二份声明；按清理规格处理用户级配置并回读。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 单测 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/repo_stop_gate_test.py` | `OK` | 0 |
| 干净树 | `echo '{"cwd":"F:/luode-skills"}' | PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B hook-framework-rules/scripts/hooks/repo_stop_gate.py --check repo-closeout` | 标准输出 0 字节 | 0 |
| 脏树正例 | 仓库根临时新建 `hook_probe_violation.py` 后重跑上一条 | 标准错误首行含 `[repo-stop-gate]`，删除探针后回到 0 | 2 |
| 声明目录 | `ls hook-framework-rules/references/hooks` | 两份：`bootstrap-sync.hook.json`、`repo-diff-gate.hook.json` | 0 |
| 只读装载 | `hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope project --workspace D:/tmp/loader_probe` | 处理器数量 0 到 2，结果声明未写入 | 0 |
| 孤儿清零 | `grep -c "hook-framework:repo-test-pollution-gate" C:/Users/luode/.minimax/hooks.json` | `0` | 1 |
| 清理回读 | 按清理规格第 4 步回读 | 两个处理器，超时 5 与 10 | 0 |
| 改动集合 | `git status --porcelain` | 恰好四个计划路径，其中一份为删除 | 0 |

停止条件：单测两轮修复后仍失败；脏树正例未返回 2；清理后回读不是 2 个处理器或哈希异常；声明目录出现计划外文件。任一成立即停止并执行回滚。

回滚方式：按 `ROLLBACK-03` 逐 hunk 还原三份改动文件，用备份恢复用户级配置，重建被删声明文件；禁止整文件执行 `git checkout`，避免丢弃工作树内其他未提交改动。

### TASK-04 路径校验层与豁免键

目标与文件位置：新建 `artifact-storage-rules/scripts/check_artifact_layout.py`；改 `artifact-storage-rules/references/path-map.yaml`；新建 `test/test-asset-governance/artifact_layout_check_test.py`。

前置依赖：`TASK-02` 已给出目标路径键名，用于 `--target` 模式的参数设计；`TASK-01` 的只读基线通过。

执行步骤：先写判据函数，五条判据各自独立返回结论列表；再写入口解析 `--root`、`--diff-only`、`--target`；再读路径图的 `naming_exemptions`、`entry_files`、`directories`；最后补测试，覆盖五条判据的正例与反例、豁免目录放行、绝对路径与内嵌数据阻断、`--diff-only` 缺省行为。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 单测 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/test-asset-governance/artifact_layout_check_test.py` | `OK` | 0 |
| 当前树通过 | `... -B artifact-storage-rules/scripts/check_artifact_layout.py --root . --diff-only` | 标准输出 0 字节 | 0 |
| 单文件模式 | `... -B artifact-storage-rules/scripts/check_artifact_layout.py --root . --target doc/3-实施/<本计划文件名>` | 标准输出 0 字节 | 0 |
| 三类违规 | 在 `D:/tmp/artifact_negatives` 造无前缀文档、`doc/5-tests/子目录` 子目录与绝对路径图片引用后运行上一条全量 | 每条一行 `ARTIFACT: FAIL` | 2 |
| 豁免键 | `grep -n "naming_exemptions" artifact-storage-rules/references/path-map.yaml` | 命中且 `version: 12` | 0 |
| 既有测试 | `... -B test/test-asset-governance/asset_location_test.py` | `OK` | 0 |

停止条件：单测两轮修复后仍失败；路径图新键导致 `asset_location_test.py` 失败；脚本内出现具体目录字面量。任一成立即停止并按 `ROLLBACK-04` 还原。

回滚方式：删除新建脚本与测试，把路径图 `version` 与 `naming_exemptions` 逐行还原，对应 `ROLLBACK-04`。

### TASK-05 守卫包装层与声明

目标与文件位置：新建 `hook-framework-rules/scripts/hooks/artifact_path_guard.py`、`hook-framework-rules/references/hooks/artifact-layout-guard.hook.json`、`test/hook-framework-rules/artifact_path_guard_test.py`。

前置依赖：`TASK-04` 通过；`TASK-02` 的实测工具名与路径键名已记录；`TASK-03` 已完成声明目录清理。

执行步骤：读标准输入并取工具名与目标路径；做仓库归属守卫；仅在目标位于仓库内 `doc/` 时调用校验层并传 `--target`；按退出码映射输出；写声明并在测试里断言字段闭集、事件、匹配表达式与超时；运行公共性测试确认无禁止词。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 单测 | `... -B test/hook-framework-rules/artifact_path_guard_test.py` | `OK` | 0 |
| 仓库外放行 | 注入 `cwd` 为 `D:/tmp` 与目标路径在 `D:/tmp` 的输入 | 标准输出 0 字节 | 0 |
| 阻断例 | 注入目标为 `doc/5-tests/子目录/无前缀.md` | 标准错误首行含 `[artifact-layout-guard]`，长度不超过 1600 字节 | 2 |
| 声明字段 | `... -B hook-framework-rules/scripts/validate_hook_spec.py` 校验新声明 | 声明合法 | 0 |
| 只读装载 | `hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope project --workspace D:/tmp/loader_probe` | 处理器数量 0 到 3 | 0 |
| 公共性 | `... -B -m unittest discover -s test/hook-framework-rules -t test/hook-framework-rules -p public_neutrality_test.py` | `OK` | 0 |

停止条件：阻断例未返回 2；声明字段校验失败两轮不通过；公共性测试命中禁止词；只读装载数量不符。任一成立即停止并按 `ROLLBACK-05` 还原。

回滚方式：删除新建脚本、声明与测试，声明目录回到两份，对应 `ROLLBACK-05`。

### TASK-06 启动提醒通道

目标与文件位置：新建 `hook-framework-rules/scripts/hooks/project_state_reminder.py`、`hook-framework-rules/references/hooks/project-state-reminder.hook.json`、`test/hook-framework-rules/project_state_reminder_test.py`。

前置依赖：`TASK-03` 至 `TASK-05` 通过；归档检查退出码 0 的基线已记录。

执行步骤：实现归属守卫与内部超时调用；按通道对比表实现通过静默与失败单行标准输出；写声明；补测试，覆盖通过、失败、异常与跨项目四种输入；复核启动事件预算为 7 秒。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 单测 | `... -B test/hook-framework-rules/project_state_reminder_test.py` | `OK` | 0 |
| 通过静默 | `echo '{"cwd":"F:/luode-skills"}' | MINIMAX_PROJECT_DIR=F:/luode-skills ... -B hook-framework-rules/scripts/hooks/project_state_reminder.py` | 标准输出 0 字节 | 0 |
| 失败提醒 | 对 `D:/tmp/fake_repo` 构造超阈值项目状态文件后重跑 | 标准输出恰 1 行中文提醒 | 0 |
| 跨项目静默 | `MINIMAX_PROJECT_DIR=D:/tmp/other_project` 重跑 | 标准输出 0 字节 | 0 |
| 只读装载 | `hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope project --workspace D:/tmp/loader_probe` | 处理器数量 0 到 4 | 0 |
| 预算 | 读取两份启动声明 | 超时 5 与 2，合计 7 | 0 |

停止条件：失败输入没有产生单行提醒却返回非零；通过输入出现输出；声明超时超过 2；只读装载数量不符。任一成立即停止并按 `ROLLBACK-06` 还原。

回滚方式：删除新建脚本、声明与测试，对应 `ROLLBACK-06`。

### TASK-07 字典刷新、显式同步、回归与交接

目标与文件位置：改 `字典.md` 与 `skill-dictionary/data.js`（由生成脚本产出）；新建 `doc/5-tests/2026-12-16_<时间戳>_TEST-SKILL-HOOK-02_Stop预算合并与产物路径守卫测试记录.md`；改 `PROJECT_CURRENT.md`。

前置依赖：`TASK-03` 至 `TASK-06` 全部通过；用户级配置备份与清理后哈希已记录。

执行步骤：运行字典生成并复核；显式同步用户级配置并回读四个处理器与超时集合；运行全量测试与三项门禁；按 `implementation_cycle` 与 `test` 档案校验文档并跑标点门禁；把命令、cwd、耗时、退出码与输出摘要写进测试主文档；在 `PROJECT_CURRENT.md` 顶部日期小节追加交接段；最后核对工作树与暂存区。

| 验收点 | 命令 | 预期输出 | 预期退出码 |
| --- | --- | --- | --- |
| 字典生成 | `... -B skill-dictionary/generate_dictionary.py` 与 `--check` | `PASS` | 0 |
| 显式同步 | `hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope user --apply` | 处理器数量 3 到 4，或字节一致跳过写入 | 0 |
| 同步回读 | 读取用户级配置 | 四个处理器，超时 5、10、3、2 | 0 |
| 全量测试 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/run_python_tests.py` | `OK`，无失败项 | 0 |
| 聚合门禁 | `... -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | 末行 `CODE RULES GATE: PASS` | 0 |
| 污染扫描 | `... -B test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | `POLLUTION: PASS` | 0 |
| 文档门禁 | `validate_engineering_docs.py --profile implementation_cycle --doc <本计划> --root .`、`check_punctuation.py --lang zh <本计划>` 与测试主文档同项 | `valid` 为真且 `errors` 为空，`punctuation: ok` | 0 |
| 收口状态 | `git status --porcelain`、`git diff --cached --name-only`、`git rev-parse HEAD` | 仅预期路径，暂存区为空，提交未变 | 0 |

停止条件：同步回读数量或超时不符；全量测试出现失败；字典检查不通过；工作树出现计划外路径。任一成立即停止，执行对应回滚并报告。

回滚方式：删除测试主文档与生成物改动（按生成前哈希核对），从 `PROJECT_CURRENT.md` 移除追加的交接段，用备份恢复用户级配置，对应 `ROLLBACK-07`。

## 文件/符号操作契约

| 文件或符号 | 动作 | 关键契约 |
| --- | --- | --- |
| `hook-framework-rules/scripts/hooks/repo_stop_gate.py` | 修改 | 新增 `repo-closeout` 分支与综合检查表；保留 `code-rules`、`test-pollution` 两个分支；`GIT_STATUS_TIMEOUT_SECONDS` 改为 1；新增内部超时常量 3 与 5；退出码语义保持 0、1、2 |
| `hook-framework-rules/references/hooks/repo-diff-gate.hook.json` | 修改 | id 与处理器名不变；命令改为 `--check repo-closeout`；`timeout_seconds` 改为 10 |
| `hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json` | 删除 | 文件移除后声明目录只剩启动声明与本周期新增声明 |
| `hook-framework-rules/scripts/hooks/artifact_path_guard.py` | 新建 | 只读；标准输入 JSON；标准输出恒空；归属守卫；退出码 0、1、2 映射；标准错误截断 1600 字节 |
| `hook-framework-rules/references/hooks/artifact-layout-guard.hook.json` | 新建 | 事件 `pre_tool_use`；匹配表达式与实测工具名一致；超时 3；命令使用 `{repo_root}` 占位符 |
| `hook-framework-rules/scripts/hooks/project_state_reminder.py` | 新建 | 纯文本标准输出加退出码 0；失败单行提醒；归属守卫依据环境变量；内部超时 1 秒 |
| `hook-framework-rules/references/hooks/project-state-reminder.hook.json` | 新建 | 事件 `session_start`；不带匹配表达式；超时 2 |
| `artifact-storage-rules/scripts/check_artifact_layout.py` | 新建 | 只读；`--root`、`--diff-only`、`--target`；判据数据全部来自路径图；标准输出三态 |
| `artifact-storage-rules/references/path-map.yaml` | 修改 | `version` 升到 12；新增 `naming_exemptions`；既有键值不变 |
| `test/hook-framework-rules/repo_stop_gate_test.py` | 修改 | 声明断言改为只统计 `stop` 事件；新增综合检查行为用例；超时断言 10 |
| `test/hook-framework-rules/artifact_path_guard_test.py` | 新建 | 仓库外放行、阻断映射、标准输出为空、声明字段闭集 |
| `test/hook-framework-rules/project_state_reminder_test.py` | 新建 | 通过静默、失败单行、异常静默、跨项目静默 |
| `test/test-asset-governance/artifact_layout_check_test.py` | 新建 | 五条判据正反例、豁免目录、内嵌数据与绝对路径 |
| `C:/Users/luode/.minimax/hooks.json` | 修改 | 四个处理器；超时 5、10、3、2；写入前备份、写入后回读；不允许整文件覆盖他人条目 |

## 当前周期验证矩阵

| 测试编号 | 覆盖验收 | 命令与 cwd | 预期退出码 | 判定依据 |
| --- | --- | --- | --- | --- |
| `TEST-01` | `AC-01`、`AC-02` | `TASK-01` 验收表全部命令，cwd 为 `F:/luode-skills` | 0、1（检索无匹配）、0 | 台账记录预算与清理演练结论 |
| `TEST-02` | `AC-03` | `TASK-02` 验收表全部命令，cwd 为 `F:/luode-skills` | 0 | 日志恰一行且断言打印路径键名 |
| `TEST-03` | `AC-02`、`AC-09` | `TASK-03` 验收表全部命令 | 0、2、0 | 单测通过、脏树正例阻断、清理回读两处理器 |
| `TEST-04` | `AC-04`、`AC-05`、`AC-06` | `TASK-04` 验收表全部命令 | 0、2 | 当前树零输出、负例逐条阻断、路径图 12 |
| `TEST-05` | `AC-07` | `TASK-05` 验收表全部命令 | 0、2 | 声明合法、仓库外放行、阻断首行可读 |
| `TEST-06` | `AC-08` | `TASK-06` 验收表全部命令 | 0 | 通过静默、失败单行、跨项目静默 |
| `TEST-07` | `AC-10`、`AC-11` | `TASK-07` 的全量测试、聚合门禁、污染扫描与公共性测试 | 0 | `OK` 与末行 `PASS` |
| `TEST-08` | `AC-12`、`AC-13`、`AC-14` | `TASK-07` 的文档门禁、同步回读与收口状态命令 | 0 | 文档两项门禁通过、四处理器回读、工作树符合预期 |

真实测试与断言的执行口径：每个测试编号只以表中命令的终端输出与退出码判定，不采信计划文字；命令的 cwd、耗时与输出摘要写入测试主文档对应行；断言失败时先修正实现或测试，再重跑同一命令，不降级判据。

### 验证与回滚时序

图形目的：把各测试编号的验证动作与回滚入口按先后排成时序；关联 ID：`TEST-01` 至 `TEST-08`、`ROLLBACK-01` 至 `ROLLBACK-07`。

```mermaid
sequenceDiagram
    participant EX as 执行者
    participant CFG as 用户级配置
    participant LDR as 装载器
    participant CHK as 校验层
    participant GRD as 守卫脚本
    EX->>CFG: TASK-01 记录字节与哈希并备份
    EX->>EX: TASK-01 在副本演练删除孤儿条目
    EX->>LDR: TASK-02 装载临时探针声明
    EX->>EX: 触发写工具并断言字段
    EX->>CFG: TASK-02 用备份整文件恢复并复核哈希
    EX->>LDR: TASK-03 只读校验两份 Stop 声明
    EX->>CFG: TASK-03 清理孤儿条目并回读两处理器
    EX->>CHK: TASK-04 运行路径校验与负例
    EX->>GRD: TASK-05 注入仓库内外输入
    EX->>EX: TASK-06 注入通过与失败输入
    EX->>LDR: TASK-07 显式同步并回读四处理器
    alt 回读或测试失败
        EX->>CFG: 用备份恢复并重算哈希
        EX->>EX: 按 ROLLBACK 编号逐项还原并重跑受影响命令
    else 全部通过
        EX->>EX: 落盘测试主文档并写交接
    end
```

## 周期阻断、停止与回滚

### 开工前起始复核条件

| 复核项 | 命令 | 通过条件 | 不通过处置 |
| --- | --- | --- | --- |
| 基线提交 | `git rev-parse HEAD` | 等于基线或其后只有文档追加提交 | 停止并报告实际提交与差异文件 |
| 工作树 | `git status --porcelain` | 空或仅本计划一行 | 停止，不清理也不覆盖 |
| 用户级配置 | `sha256sum` 与 `wc -c` | 哈希等于基线、字节数 1486 | 停止并备份后报告差异 |
| 声明目录 | `ls hook-framework-rules/references/hooks` | 恰三份现行声明 | 停止并登记多出或缺失的文件 |
| 只读基线 | 聚合门禁、污染扫描、归档检查 | 三项退出码 0 | 停止并报告失败输出 |
| 目标文件不存在 | `ls` 三个新增脚本与三份新测试 | 均提示不存在 | 停止，说明同名来源后报告 |
| 路径图版本 | `grep -n "version:" artifact-storage-rules/references/path-map.yaml` | 为 11 | 停止并按实际版本修订任务 |

### 停止条件

1. 任一进入条件或起始复核条件不满足。
2. 用户级配置备份未完成、备份哈希不一致，或备份后配置被其他进程改动。
3. 任一小任务两轮修复后验收命令仍失败，或失败原因超出该任务允许改动的文件范围。
4. 方案 A 三条判据任一不成立，或清理演练回读不为两个处理器。
5. 工具调用前探针未读到目标路径键，且降级方案未取得用户同意。
6. 声明无法在闭集字段与禁止词表约束下通过校验。
7. 显式同步后回读不是四个处理器，或超时集合不是 5、10、3、2。
8. `git status --porcelain` 出现预期路径之外的任何条目，或暂存区非空，或提交偏离基线。
9. 用户明确要求停止或调整范围。

### 回滚任务

| 编号 | 适用任务 | 触发条件 | 操作步骤 | 回滚后验证 |
| --- | --- | --- | --- | --- |
| `ROLLBACK-01` | `TASK-01` | 台账或演练结论不足 | 删除 `D:/tmp` 下的台账、演练脚本与配置副本 | 仓库工作树仍只有本计划一行 |
| `ROLLBACK-02` | `TASK-02` | 探针未读到字段或断言失败 | 用备份整文件恢复用户级配置，删除临时声明、探针脚本、断言脚本与日志 | 配置哈希等于基线，处理器 3 个 |
| `ROLLBACK-03` | `TASK-03` | 单测、脏树正例或清理回读失败 | 逐 hunk 还原三份改动文件，重建被删声明，用备份恢复配置 | 声明目录两份或三份，配置哈希等于备份哈希 |
| `ROLLBACK-04` | `TASK-04` | 单测或既有产物测试失败 | 删除新建脚本与测试，逐行还原路径图版本与豁免键 | `asset_location_test.py` 通过，路径图恢复 11 |
| `ROLLBACK-05` | `TASK-05` | 阻断映射、声明校验或公共性测试失败 | 删除守卫脚本、声明与测试 | 声明目录回到两份，只读装载数量回到 2 |
| `ROLLBACK-06` | `TASK-06` | 通道行为或只读装载失败 | 删除提醒脚本、声明与测试 | 声明目录回到三份，启动声明只剩自举 |
| `ROLLBACK-07` | `TASK-07` | 字典、同步、全量测试或文档门禁失败 | 删除测试主文档，按生成前哈希还原生成物，移除交接段，用备份恢复配置 | 工作树只剩回升路径，配置哈希等于备份哈希 |

回滚通用约束：禁止 `git reset --hard`、`git checkout --`、`git clean` 与任何写 Git 历史的命令；只回滚本周期产生的文件与段落，改动文件一律按 hunk 逐处还原；每次回滚后重跑受影响命令并记录退出码；回滚完成保持未提交状态，把范围、验证输出与遗留备份路径写入交接。

## 周期可行性假设与探针

下列判断来自本轮与上一周期的只读命令输出、源码阅读与文档记录；每条给出证据编号、实测数据与失效处置。

### FEAS-01 耗时与预算数据

| 编号 | 命令 | 退出码 | 最短耗时（秒） | 输出摘要 |
| --- | --- | --- | --- | --- |
| M01 | `code_rules_gate.py --root . --diff-only` | 0 | 0.735 | 通过末行 `CODE RULES GATE: PASS` |
| M02 | `scan_test_pollution.py --root . --diff-only` | 0 | 2.918 | 首行 `扫描生产文件 0 个，命中 0 条。` |
| M03 | `repo_stop_gate.py --check code-rules` 干净树 | 0 | 0.13 | 标准输出为空 |
| M04 | `repo_stop_gate.py --check test-pollution` 干净树 | 0 | 0.138 | 标准输出为空 |
| M05 | `archive_project_current.py --check` | 0 | 0.047 | `ARCHIVE: PASS（13322 字节 / 3 个日期小节，未超阈值）` |
| M06 | `static_owner_router.py --root .` | 0 | 未计时 | 标准输出 0 字节，属假绿灯 |

推断：综合检查的内部超时 1、3、5 之和为 9 秒，比声明超时少 1 秒；实测合计约 3.79 秒，余量约 6.21 秒。失效处置：若实施时实测耗时接近内部超时，调整内部超时并重算台账，必要时把声明超时改为 9 后重新裁决。

### FEAS-02 装载器不具备清理能力的代码依据

证据链有三处：`hook_loader.prepare_sync` 只做校验、读配置、合并、限额与字节比较；`spec_merger.build_document` 只遍历当前声明条目并调用合并；`host_document` 只有 `find_managed`、`merge_declaration`、`build_native_handler`、`serialize` 四个写入相关函数，没有删除入口。复核命令为 `grep -rn "remove_managed\|delete_managed\|unmanage\|prune" hook-framework-rules/scripts`，预期无匹配。失效处置：若实施时检索到清理入口，重写阶段零的清理规格并把它并入 `TASK-03` 的装载流程，不再使用手工清理脚本。

### FEAS-03 宿主事件语义与预算依据

依据为产品 Hook 文档第 104 行的同事件共享 15 秒、第 109 至 129 行的退出码语义，以及运行环境档案的事件别名、匹配表达式不支持事件清单与超时范围。结论：工具调用前事件可用匹配表达式过滤写工具；启动事件的纯文本标准输出在退出码 0 时进入上下文；Stop 事件删除一份声明后同事件只剩一个处理器。失效处置：若真实宿主对启动事件标准输出的注入与文档不一致，`TEST-06` 会观察到提醒缺失，此时停止并记录观察结果，不回改文档迁就结果。

### FEAS-04 产物规则与图片口径依据

依据为 `artifact-storage-rules/SKILL.md` 的活动时间前缀、测试主文档扁平、基线子目录豁免、图片资产根与相对路径条款，路径图的 `entry_files`、`directories`、`policies` 键，以及文档质量档案的图片策略。结论：五条判据的豁免来源都能从路径图读取；路径图新增顶层键不会触发 `asset_location_test.py` 的键集合断言。失效处置：若路径图已有测试对顶层键做闭集断言，改为在 `policies` 下新增开关并在 `TASK-04` 记录改写原因。

## 反方批判与开工前裁决事项

反方批判一：方案 A 把两个不同性质的检查塞进一个处理器，任一检查的偶发异常都会连带影响另一个，且名称 `repo-diff-gate` 与综合收口语义出现偏差。缓解：保留两个单检查分支供独立调用与测试；阻断输出首行带判据编号，能直接区分是代码规则还是测试污染；文档与交接写明名称沿用是为了遵守标识发布后不改动的约束。

反方批判二：手工清理用户级配置是本周期风险最高的动作，一次索引写错就可能删掉其他项目的处理器。缓解：只按处理器名定位，删除前后逐字段比对其他处理器；写入走临时文件加原子替换；备份前置；清理脚本放在仓库外且带幂等断言；失败一律整文件恢复。

反方批判三：工具调用前事件在每个写工具调用前都启动一次解释器，跨项目会话也会命中，成本由用户级作用域承担。缓解：声明用匹配表达式限定写与编辑类工具；脚本先做仓库归属判断再启动校验层；跨项目只付出一次解释器启动。若探针显示该事件在真实会话中不发散上下文，则按阶段一的失败回退路径整段降级，不在仓库里留下无用的拦截代码。

反方批判四：产物路径判据若照抄文档规则，容易与文档质量档案的图片检查形成两套口径，出现一边通过一边阻断。缓解：图片四条判据与档案的图片策略逐项对齐，校验层只做前置拦截不做替代；发现口径差异时先改路径图与档案，再改脚本，不允许脚本单边放宽。

开工前裁决事项：阶段零的方案选择按本文件的判据在 `TASK-01` 内完成，结果写入台账；不需要额外的设计评审。已收敛假设如下。

- 假设一：宿主对启动事件标准输出注入、工具调用前事件退出码 2 拒绝调用、Stop 续跑上下文字段的行为与产品文档一致，由 `TEST-02`、`TEST-03`、`TEST-06` 现场确证。
- 假设二：装载器在任何情况下都不会删除托管条目，因此方案 A 附带受控清理；该假设由 `TASK-01` 的检索与演练复核。
- 假设三：三个子检查的实测耗时相对内部超时留有 1.7 倍以上余量，声明超时 10 与内部合计 9 的搭配可在最坏情况下仍留 1 秒给解释器启动。
- 假设四：备份文件、演练脚本与探针全部放在 `D:/tmp`，仓库内不产生临时残留；提交动作由用户在收口后决定。

## 周期追踪矩阵

| 验收编号 | 验收条款 | 需求 | 任务 | 测试 | 证据 |
| --- | --- | --- | --- | --- | --- |
| `AC-01` | Stop 预算裁决给出方案 A 与方案 B 的判据、预算账与后果，默认方案 A | `REQ-01` | `TASK-01`、`TASK-03` | `TEST-01`、`TEST-03` | `EVIDENCE-01` |
| `AC-02` | 孤儿条目清理具备备份、按名定位、原子写、回读与幂等五步规格 | `REQ-01` | `TASK-01`、`TASK-03` | `TEST-01`、`TEST-03` | `EVIDENCE-01`、`EVIDENCE-04` |
| `AC-03` | 工具调用前事件的工具名与目标路径键名由真实探针确证，失败有回退路径 | `REQ-02` | `TASK-02` | `TEST-02` | `EVIDENCE-02` |
| `AC-04` | 路径校验覆盖五条判据，扫描范围与豁免来源编号化 | `REQ-03` | `TASK-04` | `TEST-04` | `EVIDENCE-03` |
| `AC-05` | 三态退出码 0、1、2 与误报处理规则写死，豁免只来自路径图 | `REQ-03` | `TASK-04` | `TEST-04` | `EVIDENCE-03` |
| `AC-06` | 文件名前缀、测试主文档基线豁免、图片引用与资产决策四项行为有正反例测试 | `REQ-03` | `TASK-04` | `TEST-04` | `EVIDENCE-03` |
| `AC-07` | 守卫脚本具备归属守卫、标准输出恒空、标准错误截断与超时 3 | `REQ-03` | `TASK-05` | `TEST-05` | `EVIDENCE-03` |
| `AC-08` | 启动提醒采用标准输出加退出码 0，启动事件预算 7 秒且与自举无顺序依赖 | `REQ-04` | `TASK-06` | `TEST-06` | `EVIDENCE-03` |
| `AC-09` | 阶段四三项改造冻结改造点、验收命令与先于接入的前置约束 | `REQ-05` | `TASK-03`、`TASK-07` | `TEST-03`、`TEST-07` | `EVIDENCE-04` |
| `AC-10` | 七个最小任务均不超过五个文件，含前置依赖、验收命令、预期退出码与停止条件 | `REQ-06` | `TASK-01` 至 `TASK-07` | `TEST-01` 至 `TEST-08` | `EVIDENCE-04` |
| `AC-11` | 回滚按 hunk 逐处还原，禁止整文件检出与写历史命令 | `REQ-06` | `TASK-03` 至 `TASK-07` | `TEST-03` 至 `TEST-08` | `EVIDENCE-04` |
| `AC-12` | 计划文档通过就绪度、格式与标点三门禁 | `REQ-08` | `TASK-07` | `TEST-08` | `EVIDENCE-04` |
| `AC-13` | 收口时工作树只含计划路径，暂存区为空，提交未变 | `REQ-08` | `TASK-07` | `TEST-08` | `EVIDENCE-04` |
| `AC-14` | 非范围项零触碰：未写实现、未改 SKILL.md、未装载声明、未提交 | `REQ-08` | `TASK-07` | `TEST-08` | `EVIDENCE-04` |

需求与证据索引：`REQ-01` 阶段零裁决与预算；`REQ-02` 工具调用前字段验证；`REQ-03` 产物路径守卫规格；`REQ-04` 启动提醒通道；`REQ-05` 入口改造冻结；`REQ-06` 任务拆分与回滚；`REQ-07` 真实测试与门禁；`REQ-08` 文档落盘与交接。`EVIDENCE-01` 为只读核验台账与清理演练输出；`EVIDENCE-02` 为探针日志与字段断言输出；`EVIDENCE-03` 为四份单测、只读装载与注入式正反例输出；`EVIDENCE-04` 为全量测试、三项门禁、同步回读、文档门禁与收口状态输出。

## 自审结论

- 结论：本计划把追加 Hook 能力所需的四段前置工作拆成七个顺序最小任务，每个任务给出唯一文件位置、前置依赖、验收命令、cwd、预期退出码、停止条件与回滚编号，独立执行者可按顺序开工而无需重新做设计决策。
- 范围自洽：只覆盖 Stop 预算裁决与合并、工具调用前字段验证、产物路径守卫、启动提醒通道与入口改造冻结；不实施阶段四改造，不修改规则正文与既有脚本，不触碰 Git 历史。
- 风险闭环：用户级配置由备份前置、按名定位、原子写与回读四道约束保护；跨项目影响由归属守卫与声明的匹配表达式控制；假绿灯与参数缺失由阶段四的前置约束挡住；两套图片口径的冲突由判据对齐与改档先于改码的顺序控制。
- 校验口径：本计划落盘后按完成标准逐条运行就绪度、格式与标点门禁，实际命令与退出码写入交付说明；真实字段探针、用户级配置写入、全量回归与测试主文档属后续任务，本计划不代称其已完成。
