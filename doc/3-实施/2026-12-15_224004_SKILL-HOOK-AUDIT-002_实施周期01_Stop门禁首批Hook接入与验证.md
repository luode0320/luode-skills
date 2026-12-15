---
schema_version: 1
doc_id: CYCLE-SKILL-HOOK-01
doc_type: implementation_cycle
source_ids: [SRC-01]
status: confirmed
version: 1
current_slice: SLICE-01
updated_at: 2026-12-15 22:40
template_version: v1
complexity: S3
baseline_commit: ff249eb64af1958770d2a31505b853f46a0d6616
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# Skill 补充 Hook 实施周期 01 首批 Stop 门禁 Hook 接入与验证

结论：下一轮按五个最小任务为仓库接入两条 Stop 阶段只读检查处理器，并在真实会话中完成正例、反例与跨项目隔离验证。影响：新增一个共享包装脚本、两份 Hook 声明与一个测试文件，用户级 Hook 配置文件会增加两条处理器，其他项目会话由归属守卫静默跳过。范围：覆盖仓库全部三十三个 skill 的纳入与排除结论，本周期只实现代码规则聚合门禁与测试污染扫描两条 Stop 检查。非范围：不接入归档提醒等后续批次入口，不修改任何 skill 的规则文档与既有检查脚本，不手工编辑 Hook 配置文件，不执行 Git 提交或推送。变化：先备份用户级配置并写包装脚本与单元测试，再写声明并做只读装载校验，随后运行测试、公共性检查与代码门禁，再显式同步用户级配置并完成真实会话验证，最后落盘测试主文档与项目交接。完成标准：五个任务按顺序通过各自验证命令，声明可被装载器识别为三个处理器，正例会话获得阻断原因、反例会话无输出、跨项目会话不受影响，改动停在未提交状态。术语说明：Stop 门禁处理器是指会话回复结束时由宿主按退出码决定是否阻断结束的只读检查程序，退出码二表示阻断并把错误原因回传模型，退出码零表示放行。验证状态：本计划依据前序只读实测与只读装载演练撰写，真实用户级同步与真实会话验证安排在后续任务执行。

## 文档信息

| 项目 | 内容 |
| --- | --- |
| 文档标识 | `CYCLE-SKILL-HOOK-01` |
| 来源对象 | `SRC-01`，来源审计文档为 `doc/3-实施/2026-12-15_212835_SKILL-HOOK-AUDIT-002_33个skill脚本入口盘点与hook可装载分档.md`，本计划的字段约定依据审计文档与 hook-framework-rules/references/hook-spec.md 编写 |
| 版本 | `v1` |
| 状态 | `confirmed`，本计划作为下一轮开工基线 |
| 当前切片 | `SLICE-01`，首批 Stop 门禁接入与验证 |
| 任务分级 | `S3`，涉及公共 Hook 层资产、用户级配置与跨项目会话隔离 |
| 代码基线 | 分支 `main`，提交 `ff249eb64af1958770d2a31505b853f46a0d6616` |
| 前序处置 | 审计文档第十三节已处置字典漂移 R1 与项目状态超阈值 R2；R3、R4 与遗留项 F1、F3、F4、F5 维持开放 |

图片资产决策：N/A，原因：本实施计划只包含 Mermaid 文本图且不含位图，证据：正文没有 Markdown 图片语法，全部图形均为 Mermaid 代码块。

## 当前代码/文档基线

| 对象 | 基线事实 | 本周期处理 |
| --- | --- | --- |
| Git 状态 | 撰写前 `git rev-parse HEAD` 为 `ff249eb64af1958770d2a31505b853f46a0d6616`，分支为 `main`，工作树干净；撰写后工作树只有本计划文档一行未跟踪记录 | 开工前复核 `HEAD` 与工作树，不回退也不擅自提交 |
| 33 个 skill 盘点与分档 | 来源审计文档记录 33 个 skill、448 个脚本、94 个入口；A 档 7 个、B 档 10 个、C 档 16 个；A 档含 8 行入口（code-conventions-rules 有 2 个独立入口）；R3 的 HEADER 全量基线为 82 处 INVALID 与 699 处 MISSING，R4 的 HARDCODE 全量基线为 934 处违例 | 作为本周期分批与逐条规格的唯一盘点依据，不重新分档 |
| `hook-framework-rules/references/hooks/bootstrap-sync.hook.json` | 目录内唯一声明；`spec_version` 为 `1.0`；含 1 个 `session_start` 处理器 `hook-framework:bootstrap-sync`，`timeout_seconds` 为 5，命令使用 `{repo_root}` 占位符与 `command_windows` 字段 | 保留不动，新增两份 `stop` 声明后目录共三份声明 |
| `hook-framework-rules/scripts/hooks/bootstrap_sync.py` | `SPEC_DIR` 固定指向 `references/hooks`；扫描 `environment-data` 下首个 `*.profile.json`；`resolve_scope` 取档案的 `default_scope`（值为 `user`）；`build_request` 固定 `apply=True`；标准输出保持为空、结论写标准错误、异常返回 1 | 保留不动；它决定声明落盘后下一次会话启动会自动写入用户级配置，故备份必须早于声明落盘 |
| `hook-framework-rules/scripts/spec_merger.py` | `REPO_ROOT` 取脚本目录向上两级；只替换 `command` 与 `command_windows` 中的 `{repo_root}`；托管名为 `hook-framework:` 加声明 `id`；替换后若文本只含正斜杠则统一为正斜杠 | 声明中的占位符路径与 Windows 路径风格按此契约书写 |
| `hook-framework-rules/scripts/hook_loader.py` | 支持 `--spec` 或 `--spec-dir`、`--profile`、`--scope`、`--workspace`、`--apply`、`--stderr-only`；`--workspace` 缺省取仓库根，用户级作用域目标固定为用户数据目录下的配置文件，故 `TASK-04` 的同步命令不带 `--workspace`；不带 `--apply` 只校验不写盘，结论区分 `校验模式，未写入` 与 `字节一致，跳过写入` 两种分支；失败保留原文件 | `TASK-02` 用只读校验；`TASK-04` 经备份后显式 `--apply` 同步用户级配置 |
| `hook-framework-rules/environment-data/reference-agent.profile.json` | `default_scope` 为 `user`；用户级配置以 `.minimax` 为相对目录；项目级目标为项目根下的 `.minimax/hooks.json`；处理器上限 64；配置上限 262144 字节；`timeout_seconds` 范围 1 至 10；`enabled_key` 为 `enabled` | 声明超时 6 与 8 均落在 1 至 10；同步后回读处理器总数为 3 |
| `C:/Users/luode/.minimax/hooks.json` | 当前 `enabled` 为真；仅有 1 个 `SessionStart` 处理器 `hook-framework:bootstrap-sync`，`timeout` 为 5，命令指向本仓库自举脚本的绝对路径 | 本周期唯一允许写入的仓库外文件；先备份、再显式同步、再回读验证，不手工编辑 |
| `hook-framework-rules/references/hook-spec.md` 与 `hook-spec.schema.json` | 事件别名表含 `stop`；`stop` 在 `matcher` 不支持事件清单内，声明不得含 `matcher`；声明顶层仅 `spec_version` 与 `hooks`；单条仅 `id`、`event`、`handler`、`matcher`；`handler` 仅 `command`、`name`、`command_windows`、`timeout_seconds`，`name` 不超过 64 字符，`timeout_seconds` 为 1 至 10 的整数 | 两份声明严格使用闭集字段，不含 `matcher` |
| `git-collaboration-rules/scripts/code_rules_gate.py` 与 `code_rules_gates.py` | 聚合门禁包含固定子门禁 HEADER、CREDENTIAL、HARDCODE、PLACEMENT、DICTIONARY；`--root` 默认为当前目录，`--diff-only` 默认为真；失败末行为 `[code-rules-gate] 失败子门禁：` 加标签列表并返回 1，通过末行为 `[code-rules-gate] CODE RULES GATE: PASS` 并返回 0；`gate_context.py` 的规则资产根独立于 `--root` | 作为 A 组首批入口；已涵盖的 HEADER、CREDENTIAL、HARDCODE 不重复单挂 |
| `code-conventions-rules/scripts/check_function_header.py`、`check_hardcode_constants.py` 与 `knowledge-flow/scripts/check_credential_placement.py` | 三者均支持 `--root` 与 `--diff-only`；只读；全量基线未清零（HEADER 82 处 INVALID 与 699 处 MISSING，HARDCODE 934 处违例）；`--diff-only` 只扫描工作树改动与未跟踪的 Python 文件 | 不单独挂 Hook；新增 Python 文件必须通过 HEADER 与 HARDCODE 检查 |
| `test-strategy-rules/scripts/scan_test_pollution.py` | 退出码 0 表示通过、1 表示存在阻断级污染、2 表示参数或运行错误；通过输出含 `POLLUTION: PASS`，失败末行含 `POLLUTION: FAIL`；支持 `--root`、`--diff-only`、`--json`；只读 | 作为 B 组首批入口；只以 `--diff-only` 调用 |
| `context-recovery-rules/scripts/archive_project_current.py` | `ROOT` 固定为脚本所在仓库根；`--check` 只读；通过输出 `ARCHIVE: PASS（…）` 并返回 0，失败输出 `ARCHIVE: FAIL（…）` 并返回 1；`--apply` 属禁用清单 | 列入第二批 SessionStart 归档提醒，本周期不实现，不运行 `--apply` |
| `code-change-finalization-gate-rules/scripts/description_audit.py` | `--root` 只读审计返回 0 并输出统计摘要（实测 211 字节、7 行），返回码不代表违规结论；`--json` 会写文件 | 不挂 Hook，保留为人工审计入口 |
| `hook-framework-rules/environment-data/forbidden-terms.txt` 与 `test/hook-framework-rules/public_neutrality_test.py` | 扫描框架目录（排除 `environment-data`）与 `test/hook-framework-rules/` 下全部 `.py`、`.md`、`.json`、`.txt` 文件以及文件名含 `HOOK-FRAMEWORK-001` 的文档；禁止词表包含宿主产品与事件名标识 | 包装脚本、声明与测试文件不得出现任何禁止词；事件名用别名 `stop`，Windows 字段用 `command_windows` |
| `test/hook-framework-rules/` | 现有 14 个文件，包含 `public_neutrality_test.py` 与 `bootstrap_sync_test.py` | 新增 `repo_stop_gate_test.py`，不改既有测试 |
| `.gitignore` 与 `.minimax/` | `.gitignore` 未忽略 `.minimax/`；仓库根 `.minimax/` 目录不存在 | 不创建项目级配置目录，不采用项目级作用域 |
| `doc/5-tests/` 与 `PROJECT_CURRENT.md` | `doc/5-tests/` 现有 1 份测试文档；`PROJECT_CURRENT.md` 为 10275 字节，`archive_project_current.py --check` 通过 | `TASK-05` 新建本周期测试主文档并在 `PROJECT_CURRENT.md` 顶部当天小节内更新交接 |

## 当前周期目标、边界与进入条件

### 当前周期目标

完成 `CYCLE-01`：按 `TASK-01` 至 `TASK-05` 的顺序落地两条 `stop` 门禁 Hook，交付一个共享包装脚本 `repo_stop_gate.py`、两份声明 `repo-diff-gate.hook.json` 与 `repo-test-pollution-gate.hook.json`、一个测试文件 `repo_stop_gate_test.py`、用户级配置同步与真实会话验证、测试主文档与项目交接。完成时覆盖 `AC-01` 至 `AC-12`；全量 33 个 skill 的纳入、排除与批次归属以本计划决策表为准，下一轮独立执行者无需重新做设计决策。

### 边界

- 仓库内只允许新增 `hook-framework-rules/scripts/hooks/repo_stop_gate.py`、`hook-framework-rules/references/hooks/repo-diff-gate.hook.json`、`hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json`、`test/hook-framework-rules/repo_stop_gate_test.py` 与 `doc/5-tests/` 下本周期测试主文档；仓库内只允许修改 `PROJECT_CURRENT.md`；`TASK-04` 正例验证期间允许在仓库根临时创建探针文件 `hook_probe_violation.py`，并在该任务第 7 步删除，收口时工作树不得残留该文件。
- 唯一允许的仓库外写入是 `C:/Users/luode/.minimax/hooks.json`，且只能由 `hook_loader.py --apply` 在备份之后写入；禁止手工编辑该文件，也禁止直接运行 `bootstrap_sync.py`。
- 不修改任何 `SKILL.md`、skill 规则文档、既有检查脚本、`.gitignore` 或 `README.md`；不新增第三份声明；不创建项目级 `.minimax/` 目录。
- 不实现第二批 SessionStart 归档提醒，不接入 `description_audit.py`、B 档其余 9 个 skill、C 档 16 个 skill 的任何入口。
- 不运行审计文档 11.2 禁用清单中的安全禁用命令：`test-strategy-rules/scripts/cleanup_pycache.py`、`context-recovery-rules/scripts/archive_project_current.py --apply`、`hook-framework-rules/scripts/hook_loader.py --apply` 的无备份盲跑、`delivery-rules/scripts/check_punctuation.py --fix`、`skill-governance-rules/scripts/env-bootstrap-check.py --fix`、`skill-governance-rules/scripts/apply_skill_descriptions.py --apply`、`frontend-design/scripts/_apply_motion_language.py --apply`。
- 不执行 MySQL 写操作，不连接外部网络服务，不写入兄弟项目，不执行 Git 提交、推送、分支改写或历史重写；结束停在已改动未提交状态。

### 进入条件

- 执行 `git rev-parse HEAD`：等于 `ff249eb64af1958770d2a31505b853f46a0d6616` 时直接继续；若不同，核对 `git diff --name-only ff249eb64af1958770d2a31505b853f46a0d6616..HEAD` 只包含 `doc/` 下本计划或文档校验相关文件且不触碰 `hook-framework-rules/`、`test/hook-framework-rules/`、`git-collaboration-rules/`、`test-strategy-rules/`、`context-recovery-rules/` 时允许继续并记录实际 `HEAD`；否则停止并报告。
- 执行 `git status --short`：允许为空，或只出现本计划文档一行未跟踪记录（路径以 `doc/3-实施/` 开头且以本计划文件名结尾），因为本计划自身尚未入库；出现其他任何路径时停止并回读差异，不覆盖也不删除已有未提交内容。
- 核对四个仓库目标文件均不存在：`hook-framework-rules/scripts/hooks/repo_stop_gate.py`、`hook-framework-rules/references/hooks/repo-diff-gate.hook.json`、`hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json`、`test/hook-framework-rules/repo_stop_gate_test.py`；任一已存在则停止并报告。
- 核对 `hook-framework-rules/references/hooks/` 只有 `bootstrap-sync.hook.json`；存在其他声明文件时停止并列出，因为装载器会扫描整目录。
- 核对 `C:/Users/luode/.minimax/hooks.json` 可读、JSON 合法、`enabled` 为真且处理器总数为 1、处理器名为 `hook-framework:bootstrap-sync`；同时记录其字节数与 SHA-256；与基线不符时停止并报告。
- 在仓库根以只读方式运行 `code_rules_gate.py --root . --diff-only`、`scan_test_pollution.py --root . --diff-only`、`archive_project_current.py --check`，三者退出码必须均为 0；否则停止并报告既有基线问题。
- 核对 `hook_loader.py` 对当前声明目录的项目级只读校验返回 0，输出含 `结果：校验模式，未写入`，处理器数量从 0 变为 1；否则停止并报告。

### 收口条件

- `AC-01` 至 `AC-12` 均有对应验证证据，`TEST-01` 至 `TEST-08` 全部执行并如实记录退出码与输出摘要。
- 新增单元测试、公共性测试、聚合代码规则门禁与测试污染扫描全部通过；用户级配置同步后回读处理器总数为 3，重复执行同步文件字节不变；真实会话正例、反例与跨项目验证结果记录在测试主文档。
- 本实施计划与测试主文档均通过对应文档校验与标点校验；`PROJECT_CURRENT.md` 通过 `archive_project_current.py --check`。
- 工作树只包含本周期预期新增与修改文件以及已登记备份路径，无临时脚本、临时目录或 `__pycache__`；`HEAD` 未因本周期写入提交历史，无暂存内容，未提交未推送。

## 周期范围、分批与逐条接入规格

### 分批总览

| 批次 | 实施周期 | 纳入入口 | 纳入理由 | 本周期动作 |
| --- | --- | --- | --- | --- |
| 首批 A 组 | 周期 1（第一期） | `git-collaboration-rules/scripts/code_rules_gate.py`，参数 `--root` 与 `--diff-only` | 只读、参数仅依赖仓库根与常量、实测 0.735 秒、282 字节、退出码即结论；聚合 HEADER、CREDENTIAL、HARDCODE、PLACEMENT、DICTIONARY 五个子门禁，避免重复挂单入口 | 本周期实现并验证 |
| 首批 B 组 | 周期 1（第一期） | `test-strategy-rules/scripts/scan_test_pollution.py`，参数 `--root` 与 `--diff-only` | 只读、参数仅依赖仓库根与常量、实测 2.918 秒、63 字节、通过输出含 `POLLUTION: PASS`、阻断输出含 `POLLUTION: FAIL`；覆盖测试不得污染生产代码红线 | 本周期实现并验证 |
| 第二批 | 周期 2（第二期，后续周期） | `context-recovery-rules/scripts/archive_project_current.py --check` | 只读、实测 0.047 秒、68 字节、退出码即结论；适合做会话启动时的项目状态提醒，需新增包装脚本把通过输出静默、只在失败时输出单行提醒 | 本周期只登记规格边界，不创建文件、不写声明 |
| 不纳入 | 后续按需 | 其余入口 | 见全量决策表与各档排除理由 | 不声明、不接入、不修改 |

### 全量 33 个 skill 纳入与排除决策表

| # | skill | 档位 | 入口数 | 本周期决策 | 理由 |
| --- | --- | --- | --- | --- | --- |
| 1 | frontend-design | C | 31 | 不纳入 | 多数检查需浏览器服务地址或目标页面，含 7 个写险脚本，输出体量不可控，C 档不接 |
| 2 | pptx | C | 9 | 不纳入 | 依赖 python-pptx 与 LibreOffice，写文件并创建目录，属办公套件类 |
| 3 | knowledge-flow | A | 6 | 不纳入首批；credential 子检查由 A 组聚合门禁覆盖 | `check_credential_placement` 已包含在 `code_rules_gate` 的 CREDENTIAL 子门禁；`check_secrets` 需知识库根且本仓库实测返回 1；`audit_vault_knowledge` 实测 7.785 秒且扫外部知识库 595 篇，超出预算 |
| 4 | skill-governance-rules | B | 5 | 不纳入 | `env-bootstrap-check` 的 `--check` 路径含写文件语句需逐分支复核；`ralph-stop` 写文件；其余入口需参数或写产物 |
| 5 | tapd-rules | C | 5 | 不纳入 | 需 TAPD 平台网络与 `--api-token`，并写排查产物 |
| 6 | code-change-finalization-gate-rules | A | 4 | 不纳入 | `description_audit` 恒返回 0 且输出统计摘要，不是违规结论码；其余入口依赖审核上下文或写文件 |
| 7 | delivery-rules | B | 4 | 不纳入 | `validate_engineering_docs` 与 `check_punctuation` 需运行时文档路径与档位参数；其余入口写文件 |
| 8 | ops-rules | B | 4 | 不纳入 | 需 token 文件与网络，或写文件；`set_repo_secret` 缺位置参数返回 2 |
| 9 | test-strategy-rules | A | 4 | 首批 B 组 | `scan_test_pollution` 满足只读、参数可定、3 秒内、输出小、退出码即结论 |
| 10 | frontend-rules | B | 3 | 不纳入 | 依赖 data 知识库，`--persist` 会写文件 |
| 11 | imagegen | C | 3 | 不纳入 | 需图像生成服务与 `--api-key`，三个脚本全部写文件 |
| 12 | backend-rules | B | 2 | 不纳入 | `validate_openapi` 需 `--swag-dir` 且本仓库无 `swag/openapi.yaml`；`metersphere_client` 需网络与平台凭据 |
| 13 | code-conventions-rules | A | 2 | 不单挂；由 A 组聚合门禁覆盖 | HEADER 与 HARDCODE 已作为 `code_rules_gate` 子门禁执行，单独挂会重复耗时并挤占共享预算 |
| 14 | git-collaboration-rules | A | 2 | 首批 A 组 | `code_rules_gate` 满足只读、参数可定、1 秒内、输出小、退出码即结论，且聚合五个子门禁 |
| 15 | hook-framework-rules | A | 2 | 不新增独立 Hook | `bootstrap_sync` 已是现役 SessionStart 处理器；`hook_loader` 是写入配置的运维工具不挂 Hook；本周期新增的包装脚本与声明由本组承载 |
| 16 | memory-rules | B | 2 | 不纳入 | `validate_handoff_packet` 需交接包 JSON 路径；同步脚本写文件 |
| 17 | browser-rules | C | 1 | 不纳入 | 实测缺 `BROWSER_USE_API_KEY` 返回 2，需浏览器云服务 |
| 18 | code-style-consistency-rules | B | 1 | 不纳入 | `static_owner_router` 无参空转 0 字节且返回 0，会形成假绿灯（F3），需先改造 |
| 19 | context-recovery-rules | A | 1 | 第二批（周期 2，后续周期） | `archive_project_current --check` 只读且 0.047 秒、68 字节，但需要新包装脚本让通过时静默、只在失败时向会话输出提醒，留后续周期 |
| 20 | package-structure-rules | B | 1 | 不纳入 | `placement_catalog` 只读输出 33 至 37KB，超出上下文预算（F4），需先增加摘要查询模式 |
| 21 | planning-rules | B | 1 | 不纳入 | `check_plan_readiness` 需计划文档路径与 `--tier`，无固定路径可自动确定 |
| 22 | testing-rules | B | 1 | 不纳入 | `check_testcase_echo` 需位置参数 path 与 `--contract` |
| 23 | gdrive-junction-mount | C | 0 | 不纳入 | 仅有 PowerShell 挂载验证脚本，无 Python 入口，涉及盘符挂载副作用 |
| 24 | ssh-server-ops-rules | C | 0 | 不纳入 | 仅有备份与推送公钥脚本，需 SSH 连接与远端写操作 |
| 25 | windows-encoding-rules | C | 0 | 不纳入 | 仅有 PowerShell 编码初始化脚本，无入口形态 |
| 26 | artifact-storage-rules | C | 0 | 不纳入 | 纯规则文档，无脚本目录 |
| 27 | bug-rules | C | 0 | 不纳入 | 纯规则文档，无脚本目录 |
| 28 | docx | C | 0 | 不纳入 | 纯文档技能，无脚本目录 |
| 29 | goal-blocker-self-resolution-rules | C | 0 | 不纳入 | 纯规则文档，无脚本目录 |
| 30 | pdf | C | 0 | 不纳入 | 纯文档技能，无脚本目录 |
| 31 | rea | C | 0 | 不纳入 | 纯参考文档技能，无脚本目录 |
| 32 | requirement-rules | C | 0 | 不纳入 | 纯规则文档，无脚本目录 |
| 33 | wecom-unified | C | 0 | 不纳入 | 纯规则文档，无脚本目录 |

合计核对：33 个 skill 中，首批实现 2 个 skill 的 2 个入口（git-collaboration-rules 与 test-strategy-rules）；由聚合门禁覆盖 2 个 skill 的 3 个入口（code-conventions-rules 2 个与 knowledge-flow 的 credential 1 个）；现役保留 1 个（hook-framework-rules 的 bootstrap_sync）；第二批 1 个（context-recovery-rules）；不纳入 27 个。A 档 7 个、B 档 10 个、C 档 16 个全部有归属。

### 首批逐条接入规格

| 规格项 | A 组：code_rules_gate | B 组：scan_test_pollution |
| --- | --- | --- |
| skill 名称 | `git-collaboration-rules` | `test-strategy-rules` |
| 脚本路径 | `git-collaboration-rules/scripts/code_rules_gate.py` | `test-strategy-rules/scripts/scan_test_pollution.py` |
| Hook 事件 | `stop` | `stop` |
| 触发条件 | 宿主触发 `stop` 后，包装脚本解析 stdin 成功、`stop_hook_active` 不为真、stdin 的 `cwd` 解析后位于本仓库根内、工作树 `git status --porcelain --untracked-files=normal` 输出非空 | 与 A 组相同的四项守卫条件，全部满足后执行 B 组脚本 |
| 参数与 `{repo_root}` 推导 | 包装脚本以 `[sys.executable, "-B", str(REPO_ROOT / 脚本相对路径), "--root", str(REPO_ROOT), "--diff-only"]` 调用子进程，子进程 cwd 为 `REPO_ROOT`；`REPO_ROOT` 取包装脚本 `Path(__file__).resolve().parents[3]`，恒为本仓库真实根目录；stdin 的 `cwd` 只用于归属守卫，不当作 `--root`；声明命令中的 `{repo_root}` 由装载器替换为本仓库根绝对路径 | 同 A 组推导，脚本相对路径换成 `test-strategy-rules/scripts/scan_test_pollution.py` |
| 包装声明与命令 | `repo-diff-gate.hook.json`，id 为 `repo-diff-gate`，命令为 `repo_stop_gate.py --check code-rules` | `repo-test-pollution-gate.hook.json`，id 为 `repo-test-pollution-gate`，命令为 `repo_stop_gate.py --check test-pollution` |
| 超时 | 包装脚本调用子进程的内部超时 5 秒；`git status` 超时 3 秒；声明 `timeout_seconds` 为 6；只读实测仓库根 cwd 为 0.735 秒，`D:/tmp` cwd 配绝对路径为 0.724 秒 | 内部超时 7 秒；声明 `timeout_seconds` 为 8；只读实测仓库根 cwd 为 2.918 秒，`D:/tmp` cwd 配绝对路径为 4.086 秒；两份声明合计 14 秒不超过同事件共享的 15 秒 |
| stdout 大小与格式约束 | 包装脚本 stdout 恒为 0 字节；子进程 stdout 与 stderr 全部捕获且不转发 stdout；仅阻断时把合并输出按 UTF-8 字节截断到 1400 字节写入 stderr，stderr 总长不超过 1600 字节；通过或跳过时零输出；只有子进程退出码 1 且输出含 `[code-rules-gate] 失败子门禁：` 才判阻断，无标记的退出码 1 判告警而不是通过 | 同 A 组约束；阻断标记为 `POLLUTION: FAIL`；告警时 stderr 只有一行固定文案；通过时零输出 |
| 退出码语义 | 包装脚本：0 放行或跳过；2 阻断并回传原因；1 非阻断告警。子进程：0 通过；1 存在阻断项并输出标记；其他退出码视为运行异常 | 包装脚本退出码语义同 A 组。子进程：0 通过；1 存在阻断级污染并输出 `POLLUTION: FAIL`；2 参数或运行错误按告警处理 |
| 失败策略与适用条件 | 阻断适用于归属本仓库、工作树有改动、子进程退出码 1 且含标记，退出码 2，原因要求修复后重新结束回复；告警适用于 stdin 非法、cwd 缺失、`git status` 失败或超时、子进程超时、OSError、退出码 2、退出码 1 无标记，退出码 1 不阻断会话；跳过适用于 `stop_hook_active` 为真、cwd 不在仓库内、工作树干净，退出码 0 零输出 | 与 A 组同一失败策略与适用条件，阻断判定只认 `POLLUTION: FAIL` 标记 |
| 并发与幂等 | 全程只读：`code_rules_gate` 的各子门禁只读工作树与 git 状态；不写临时文件、不加锁、不保存持久状态、不访问网络；与 B 组处理器互不依赖顺序；同一工作树重复执行结果一致 | 全程只读：`scan_test_pollution --diff-only` 只读改动文件与生产文件引用关系；不写临时文件、不加锁、不访问网络；与 A 组处理器可并行可重排；同一工作树重复执行结果一致 |
| 日志与凭据不回显 | 包装脚本不打印 stdin JSON、环境变量或异常原文；stderr 只含固定前缀、检查名与截断后的子进程输出；CREDENTIAL 子门禁只提示落点不输出凭据值；截断上限保证日志不超过 1600 字节 | 包装脚本拦截方式同 A 组；不打印 stdin、环境变量或异常原文；stderr 只含固定前缀、检查名与截断后的子进程输出，不超过 1600 字节 |

### 包装脚本统一行为规格

包装脚本路径为 `hook-framework-rules/scripts/hooks/repo_stop_gate.py`，只接受两种命令行形态：`--check code-rules` 与 `--check test-pollution`；其他任何参数组合都按告警处理，返回 1 且 stdout 为空。脚本常量定义：检查映射 `CHECK_SCRIPTS` 把检查名映射为脚本相对路径、内部超时秒数与阻断标记；`GIT_STATUS_TIMEOUT_SECONDS = 3`；`MAX_STDERR_BYTES = 1600`；`MAX_CHILD_OUTPUT_BYTES = 1400`；`EXIT_ALLOW = 0`；`EXIT_WARN = 1`；`EXIT_BLOCK = 2`；全部固定文案各定义为模块级常量只出现一次，以满足硬编码常量检查。模块与函数注释用中文；每个函数与测试方法 docstring 写齐 `[参数]`、`[返回]`、`最近修改时间` 三项元信息。

| 顺序 | 判断 | 动作与输出 | 退出码 |
| --- | --- | --- | --- |
| 1 | 读取 stdin 全量文本并解析 JSON 对象；解析失败或顶层不是对象 | stderr 单行固定文案 `[repo-stop-gate] 无法解析输入上下文，已跳过检查` | 1 |
| 2 | 顶层 `stop_hook_active` 为布尔真 | 无任何输出，立即返回 | 0 |
| 3 | 顶层 `cwd` 为非空字符串且 `Path(cwd).resolve()` 成功 | 继续第 4 步；缺失、类型错误或解析异常时 stderr 单行固定文案并返回 | 1 |
| 4 | 解析后的 `cwd` 等于 `REPO_ROOT`，或以 `REPO_ROOT` 为父目录（`Path.is_relative_to` 为真） | 不在仓库内时无输出直接返回；在仓库内继续第 5 步 | 不在仓库内为 0 |
| 5 | 以 `REPO_ROOT` 为 cwd 运行 `git status --porcelain --untracked-files=normal`，超时 3 秒，UTF-8 捕获 | 启动失败、超时或退出码非 0 时 stderr 单行固定文案并返回 1；标准输出去除空白后为空时无输出返回 0；非空继续第 6 步 | 异常为 1，干净为 0 |
| 6 | 按 `--check` 选择脚本，以 `[sys.executable, "-B", 脚本绝对路径, "--root", str(REPO_ROOT), "--diff-only"]` 运行，cwd 为 `REPO_ROOT`，环境变量复制后设置 `PYTHONUTF8=1`、`PYTHONIOENCODING=utf-8`、`PYTHONDONTWRITEBYTECODE=1`，内部超时取映射值，捕获字节输出 | 子进程退出码 0 返回 0 且零输出；退出码 1 且任一输出含对应阻断标记进入第 7 步；其余情形进入第 8 步 | 通过为 0 |
| 7 | 阻断分支 | stderr 第一行 `[repo-stop-gate] {检查名} 检查发现阻断项，请修复后重新结束回复`，随后输出合并捕获内容按 UTF-8 字节截断到不超过 1400 字节的解码文本，发生截断时追加一行 `（输出已截断）`，stderr 总字节数不超过 1600；stdout 保持空 | 2 |
| 8 | 告警分支：子进程退出码 1 无标记、退出码非 0 非 1、超时、OSError 或参数不合法 | stderr 单行固定文案 `[repo-stop-gate] {检查名} 检查未能完成，请人工复核`；不输出子进程原始内容与异常原文；stdout 保持空 | 1 |

### Hook 声明规格

两份声明均为 UTF-8 无 BOM、LF 换行、以换行结尾的 JSON；顶层只含 `spec_version` 与 `hooks`，每条声明只含 `id`、`event`、`handler`，`handler` 只含 `name`、`command`、`command_windows`、`timeout_seconds`，不含 `matcher`；两份文件内不得出现禁止词表中的任何词。

| 字段 | `repo-diff-gate.hook.json` | `repo-test-pollution-gate.hook.json` |
| --- | --- | --- |
| 声明文件路径 | `hook-framework-rules/references/hooks/repo-diff-gate.hook.json` | `hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json` |
| `spec_version` | `1.0` | `1.0` |
| `id` | `repo-diff-gate` | `repo-test-pollution-gate` |
| `event` | `stop` | `stop` |
| `matcher` | 不得存在 | 不得存在 |
| `handler.name` | `hook-framework:repo-diff-gate` | `hook-framework:repo-test-pollution-gate` |
| `handler.command` | `python3 -B "{repo_root}/hook-framework-rules/scripts/hooks/repo_stop_gate.py" --check code-rules` | `python3 -B "{repo_root}/hook-framework-rules/scripts/hooks/repo_stop_gate.py" --check test-pollution` |
| `handler.command_windows` | `python -B "{repo_root}\\hook-framework-rules\\scripts\\hooks\\repo_stop_gate.py" --check code-rules` | `python -B "{repo_root}\\hook-framework-rules\\scripts\\hooks\\repo_stop_gate.py" --check test-pollution` |
| `handler.timeout_seconds` | 6 | 8 |

### 第二批与后续周期规格边界

- 第二批（周期 2，后续周期）拟纳入 `context-recovery-rules/scripts/archive_project_current.py --check`：事件 `session_start`，新增独立包装脚本处理 stdin 的 `cwd` 归属守卫与退出码映射，子进程退出码 0 且输出 `ARCHIVE: PASS` 时零输出，退出码 1 且输出 `ARCHIVE: FAIL` 时 stderr 单行提醒，声明 `timeout_seconds` 为 2；本周期不创建该脚本、不写该声明，也不预留占位文件。
- 后续周期再评估的入口包括 `knowledge-flow` 的 `check_secrets.py` 与 `audit_vault_knowledge.py`、`delivery-rules`、`planning-rules`、`memory-rules`、`backend-rules`、`ops-rules`、`testing-rules`、`frontend-rules`、`skill-governance-rules` 与 `code-style-consistency-rules` 的 B 档入口；进入前须先把参数来源固定为仓库根或常量、把写文件分支剥离并实测输出体量。
- C 档 16 个 skill 不进入任何后续 Hook 批次，原因见全量决策表；若未来需要，须先满足只读、无凭据、退出码即结论、输出不超过 1KB 四项硬条件并另立计划。

## 作用域选择与跨项目影响

### 三种作用域方案取舍

| 方案 | 生效范围 | 启用与维护方式 | 风险 | 结论 |
| --- | --- | --- | --- | --- |
| 项目级 `.minimax/hooks.json` | 仅本仓库会话 | 需在宿主设置中手工开启项目级 Hook；项目配置文件改动会关闭开关；项目级配置忽略 `enabled` 字段；声明目录不是真源 | 易出现声明与项目配置漂移；仓库未忽略 `.minimax/`，配置易被误提交；换目录或换机器不随仓库声明生效 | 不采用 |
| 用户级 `C:/Users/luode/.minimax/hooks.json` 手工编辑 | 本机所有项目会话 | 手工维护 JSON，每次新增声明要同步两份内容 | 违反声明目录唯一真源与禁止手工编辑规则；装载器合并会改写托管条目，手改易冲突 | 不采用 |
| 声明目录唯一真源经装载器同步到用户级 | 本机所有项目会话，由包装脚本按 `cwd` 归属隔离到本仓库 | 声明放 `hook-framework-rules/references/hooks/`；`bootstrap_sync` 在会话启动自动同步；本周期先备份，再用 `hook_loader.py --apply` 显式同步；回滚先删声明再恢复备份 | 用户级配置全局生效且 `{repo_root}` 固定本仓库根，其他项目会话也会启动处理器，需归属守卫与预算控制 | 采用 |

### 跨项目影响与隔离方案

- 用户级生效事实：用户级 `hooks.json` 位于用户数据目录，对本机所有本地会话生效；本仓库的 `stop` 处理器在每个项目的会话结束回复时都会被宿主调用。
- `{repo_root}` 事实：装载器把 `{repo_root}` 替换为本仓库根的绝对路径，实测解析为 `D:\谷歌云盘\luode-skills`，不指向当前会话所在项目；因此命令路径恒指向本仓库脚本，`--root` 也恒为本仓库根。
- 归属守卫：包装脚本读取 stdin JSON 的 `cwd`，用 `Path(cwd).resolve()` 归一后判断是否等于本仓库根或位于其子目录；路径别名已验证 `F:\luode-skills` 与 `D:\谷歌云盘\luode-skills` 解析后同为 `D:\谷歌云盘\luode-skills` 且 `os.path.samefile` 为真；不在仓库内直接返回 0，不执行 `git status`，不启动任何子进程，其他项目会话只承担一次解释器启动与 JSON 解析。
- 防循环守卫：stdin 的 `stop_hook_active` 为真时立即返回 0 且零输出，遵守宿主 Stop 阻断后自动续跑最多额外 8 次的约束，避免重复阻断形成死循环。
- 共享预算：同一事件处理器共享 15 秒预算；两份声明 timeout 为 6 与 8，合计 14 秒不超过 15 秒；内部子进程超时 5 与 7 秒分别比声明少 1 秒，保证包装脚本能在宿主终止前按告警退出；干净工作树跳过子进程，脏工作树只读实测分别为 0.735 秒与 2.918 秒。
- 现有处理器不受影响：装载器合并保留非托管条目与现有托管条目 `hook-framework:bootstrap-sync`，其声明与 timeout 5 保持不变；本周期只新增两条 `stop` 处理器。
- 跨会话与跨项目交接：验证阶段在本机新建独立本地会话完成正例、反例与跨项目对照，结果写入测试主文档，交接后独立执行者可复核会话记录与输出摘要。

### 自动同步风险与备份恢复流程

- 自动同步事实：`bootstrap_sync.py` 的 `build_request` 固定 `apply=True` 且作用域取档案 `default_scope`（值为 `user`）；声明落到 `references/hooks/` 后，下一次任意项目的会话启动都会把新处理器同步进用户级 `hooks.json`，不需要人工触发。
- 控制方式：`TASK-01` 第一步先备份 `C:/Users/luode/.minimax/hooks.json` 到 `D:/tmp/hooks_user_backup_<时间戳>.json`，记录字节数与 SHA-256 并回读比对；备份完成前不得创建声明文件；声明落盘后先做只读校验，再在 `TASK-04` 显式执行 `--apply` 并回读记录应用后 SHA-256。
- 幂等验证：对用户级配置连续执行两次 `--apply`，第二次输出的处理器数量仍为 3，且文件 SHA-256 与第一次一致。
- 回滚顺序：先删除两份声明与包装脚本，避免下一次会话启动再次自动写回；再比较当前用户级配置 SHA-256 与 `TASK-04` 记录的应用后快照；一致时用备份文件整文件恢复并回读处理器总数回到 1；不一致时停止并报告差异，不覆盖其他改动。
- 手工编辑禁令：全程不得用编辑器改写用户级配置；恢复备份属于回滚动作，按 `ROLLBACK-04` 执行。

### 作用域与隔离验证方式

- 单元测试：临时目录复制包装脚本与假子进程脚本，通过 stdin 构造仓库内 `cwd`、仓库外 `cwd`、`stop_hook_active` 为真、干净树与脏树，断言退出码、stdout 恒为空、stderr 内容与字节上限（确认为验证步骤 `TEST-01`）。
- 只读装载校验：`hook_loader.py --scope project --workspace <临时目录>` 不带 `--apply`，断言生成 3 个处理器且不写仓库；`--scope user` 不带 `--apply` 断言输出含 `结果：校验模式，未写入` 且用户级配置 SHA-256 不变。
- 真实会话验证：`TEST-06` 在本仓库正例会话观察 `[repo-stop-gate] code-rules 检查发现阻断项` 阻断原因与续跑，在反例会话观察零输出放行，在跨项目会话观察零输出且会话按预期结束。

## 周期内最小任务执行顺序

图形目的：展示五个最小任务的先后依赖、各自验证失败后的停止出口与回滚引用，确保独立执行者按顺序推进而不跳步。
关联 ID：TASK-01 至 TASK-05、TEST-01 至 TEST-08、ROLLBACK-01 至 ROLLBACK-05。

```mermaid
flowchart TD
    S0["起始复核：备份用户级配置并记录哈希"] --> T1["TASK-01 包装脚本与行为测试"]
    T1 --> V1{"行为测试与头部检查通过"}
    V1 -- "否" --> STOP1["停止：执行 ROLLBACK-01"]
    V1 -- "是" --> T2["TASK-02 两份 Stop 声明与声明测试"]
    T2 --> V2{"声明测试与只读装载校验通过"}
    V2 -- "否" --> STOP2["停止：执行 ROLLBACK-02"]
    V2 -- "是" --> T3["TASK-03 公共性与门禁复核"]
    T3 --> V3{"公共性测试、聚合门禁与污染扫描通过"}
    V3 -- "否" --> STOP3["停止：回到 TASK-01 或 TASK-02 修复资产"]
    V3 -- "是" --> T4["TASK-04 显式同步与真实会话验证"]
    T4 --> V4{"回读三处理器、幂等与真实会话通过"}
    V4 -- "否" --> STOP4["停止：执行 ROLLBACK-04"]
    V4 -- "是" --> T5["TASK-05 测试主文档与交接收口"]
    T5 --> V5{"文档校验与收口复核通过"}
    V5 -- "否" --> STOP5["停止：执行 ROLLBACK-05"]
    V5 -- "是" --> DONE["周期收口：工作树保留预期改动，不提交不推送"]
```

| 序号 | 任务 | 目标 | 文件位置与改动点 | 前置依赖 | 最小完成条件 | 归属 |
| --- | --- | --- | --- | --- | --- | --- |
| `TASK-01` | 备份用户级配置、实现包装脚本与行为测试 | 产出只读包装脚本并以子进程方式验证全部退出码与静默行为 | 备份 `C:/Users/luode/.minimax/hooks.json` 到 `D:/tmp/hooks_user_backup_<时间戳>.json`；新建 `hook-framework-rules/scripts/hooks/repo_stop_gate.py`；新建 `test/hook-framework-rules/repo_stop_gate_test.py` | 无，进入条件全部满足 | `TEST-01` 通过，`check_function_header.py --diff-only` 与 `check_hardcode_constants.py --diff-only` 均退出码 0 | 第一期首批 A 组与 B 组 |
| `TASK-02` | 新增两份 Stop 声明并通过声明测试与只读装载校验 | 让声明目录成为三处理器的唯一真源且不改用户级配置 | 新建 `hook-framework-rules/references/hooks/repo-diff-gate.hook.json`；新建 `hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json`；在 `test/hook-framework-rules/repo_stop_gate_test.py` 追加声明测试类 | `TASK-01` 验收通过且备份哈希一致 | 声明测试通过，只读用户级校验退出码 0 且用户级配置 SHA-256 不变 | 第一期首批 A 组与 B 组 |
| `TASK-03` | 公共性、聚合门禁与污染扫描复核 | 在不改文件的前提下确认新增资产满足公共层中性、编码与不污染约束 | 无新增文件；发现违例时只允许修改 `TASK-01` 与 `TASK-02` 的四个新文件 | `TASK-02` 验收通过 | `TEST-02`、`TEST-03`、`TEST-04` 均通过，`git status --short` 只列四个新文件与计划文档 | 第一期首批 A 组与 B 组 |
| `TASK-04` | 显式同步用户级配置并完成真实会话验证 | 把三处理器写入用户级配置并验证正例阻断、反例放行、跨项目静默 | 写入 `C:/Users/luode/.minimax/hooks.json`（仅经装载器显式同步）；仓库内临时探针 `hook_probe_violation.py` 用后即删；无持久仓库改动 | `TASK-03` 验收通过 | `TEST-05` 与 `TEST-06` 通过，回读处理器数为 3，第二次同步 SHA-256 不变，`git status --short` 只列四个新文件与计划文档 | 第一期首批 A 组与 B 组 |
| `TASK-05` | 落盘测试主文档并更新项目交接 | 形成 `TEST-01` 至 `TEST-08` 的真实测试记录与可交接状态 | 新建 `doc/5-tests/` 下本周期测试主文档；在 `PROJECT_CURRENT.md` 顶部当天小节内追加本周期交接 | `TASK-04` 验收通过 | `TEST-07` 与 `TEST-08` 通过，`HEAD` 未变化，无暂存区改动，无提交无推送 | 第一期首批 A 组与 B 组 |

三条约束贯穿全部任务：任何任务不得修改既有 skill 的规则文档与既有检查脚本；不得手工编辑用户级配置；不得执行 Git 写历史命令。第二期入口只在本周期收口后的后续计划中处理，本周期不创建第二期声明。

## 最小任务闭环

### TASK-01 备份用户级配置并实现包装脚本与行为测试

目标：先完成用户级配置备份，再交付只读包装脚本 `hook-framework-rules/scripts/hooks/repo_stop_gate.py` 与子进程行为测试 `test/hook-framework-rules/repo_stop_gate_test.py`，覆盖退出码 0、1、2 三态以及静默、截断、不回显三类输出约束。

前置依赖：进入条件全部满足，即 `HEAD` 为 `ff249eb64af1958770d2a31505b853f46a0d6616`（允许其后仅追加本计划文档的提交）、工作树为空或只有本计划文档一行未跟踪记录、`hook-framework-rules/references/hooks/` 仅含既有自举声明、`repo_stop_gate.py` 与 `repo_stop_gate_test.py` 均不存在。

文件位置与改动点：

| 文件 | 改动类型 | 改动点 |
| --- | --- | --- |
| `C:/Users/luode/.minimax/hooks.json` | 只读备份 | 不修改内容，复制到 `D:/tmp/hooks_user_backup_<时间戳>.json` 并记录字节数与 SHA-256 |
| `hook-framework-rules/scripts/hooks/repo_stop_gate.py` | 新建 | 模块级常量、十个函数、模块与函数中文函数头，按「包装脚本统一行为规格」实现八步判断 |
| `test/hook-framework-rules/repo_stop_gate_test.py` | 新建 | `unittest` 测试类 `RepoStopGateBehaviorTest` 共十一个测试方法，只通过 `subprocess.run` 调用脚本 |

操作步骤：

1. 备份：在仓库根 cwd 执行 `mkdir -p D:/tmp && cp "C:/Users/luode/.minimax/hooks.json" "D:/tmp/hooks_user_backup_$(date +%Y%m%d_%H%M%S).json" && sha256sum "C:/Users/luode/.minimax/hooks.json" D:/tmp/hooks_user_backup_*.json`，记录备份路径、字节数与两份哈希一致；不一致或复制失败立即停止，禁止继续创建任何文件。
2. 写包装脚本：按规格表定义 `REPO_ROOT = Path(__file__).resolve().parents[3]`、`CHECK_SCRIPTS`、`GIT_STATUS_TIMEOUT_SECONDS = 3`、`MAX_STDERR_BYTES = 1600`、`MAX_CHILD_OUTPUT_BYTES = 1400`、`EXIT_ALLOW = 0`、`EXIT_WARN = 1`、`EXIT_BLOCK = 2` 与全部固定文案常量；每个固定文案只出现一次，每次出现于单一调用点，避免触发硬编码常量检查；模块与每个函数写中文函数头与最近修改时间。
3. 写行为测试：测试只调用脚本进程，不导入生产模块；每个测试用例用 `tempfile.TemporaryDirectory()` 造临时仓库，把包装脚本复制到临时仓库的 `hook-framework-rules/scripts/hooks/` 下，并在临时仓库放入假 `git-collaboration-rules/scripts/code_rules_gate.py` 与假 `test-strategy-rules/scripts/scan_test_pollution.py`，两假脚本的行为由环境变量 `REPO_STOP_GATE_FAKE_MODE` 决定，取值集合为 `pass`、`block`、`block_no_marker`、`crash`、`sleep`，并在被调用时写入 `called.marker`。
4. 造干净树与脏树：测试里在临时仓库执行 `git init`，用 `.git/info/exclude` 排除三个框架目录后用 `git status --porcelain --untracked-files=normal` 确认输出为空，得到干净树；再写入 `dirty.txt` 得到脏树；子进程 `cwd` 传给包装脚本的是临时仓库内路径，触发归属守卫。
5. 十一个测试方法的断言集合：非法标准输入返回退出码 1；缺少 `cwd` 字段返回退出码 1；`stop_hook_active` 为真时返回退出码 0 且标准错误为空；仓库外 `cwd` 返回退出码 0 且标准错误为空且未生成 `called.marker`；干净树返回退出码 0 且未生成 `called.marker`；`pass` 模式脏树返回退出码 0 且标准输出与标准错误均为空；`block` 模式脏树（对 `code-rules` 与 `test-pollution` 两个子用例）返回退出码 2、标准输出为空、标准错误不超过 1600 字节、标准错误含截断提示、标准错误不包含标准输入里的探针字符串、标准错误含对应阻断标记与首行阻断文案；`block_no_marker` 模式返回退出码 1 且标准输出为空；`crash` 模式返回退出码 1 且标准输出为空；`sleep` 模式在内部超时后返回退出码 1 且标准输出为空；非法 `--check` 取值返回退出码 1 且标准错误含参数不合法文案。
6. 运行下表的验收命令，逐项记录退出码与输出摘要；任一项失败按停止条件处理，不得进入 `TASK-02`。

可验收完成条件与验证步骤：

| 序号 | cwd | 命令 | 预期退出码 | 输出摘要 |
| --- | --- | --- | --- | --- |
| 1 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/repo_stop_gate_test.py` | 0 | 末行 `OK`，失败数 0 |
| 2 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B code-conventions-rules/scripts/check_function_header.py --root . --diff-only` | 0 | 末行 `HEADER: PASS`，新增两个 Python 文件无 INVALID 或 MISSING |
| 3 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B code-conventions-rules/scripts/check_hardcode_constants.py --root . --diff-only` | 0 | 末行违例 0 处 |
| 4 | `F:/luode-skills` | `git status --short` | 0 | 仅出现计划文档、包装脚本与测试文件三行未跟踪记录 |

验证方式：命令 1 逐条核对测试方法名与断言；命令 2 与命令 3 检查新增 Python 资产风格与常量复用；命令 4 核对没有范围外改动。全部记录写入 `TEST-01` 证据。

回滚方案：执行 `ROLLBACK-01`，删除新建的包装脚本与测试文件，保留备份文件直到周期结束。

停止条件：备份哈希不一致；十一个测试方法任一失败且在同一根因上修复两轮仍失败；头部检查或硬编码检查对新建文件报错且两轮内无法消除；命令 4 出现计划文档、包装脚本与测试文件之外的新增或修改；出现创建声明文件或写入用户级配置的迹象。触发后停在本任务并报告失败证据。

### TASK-02 新增两份 Stop 声明并完成声明测试与只读装载校验

目标：把两条 Stop 处理器声明落到声明目录，并通过声明合同测试与只读装载校验确认声明可生成三个处理器且不写入任何配置文件。

前置依赖：`TASK-01` 四项验收命令全部通过，备份文件存在且哈希与用户级配置一致。

文件位置与改动点：

| 文件 | 改动类型 | 改动点 |
| --- | --- | --- |
| `hook-framework-rules/references/hooks/repo-diff-gate.hook.json` | 新建 | `id` 为 `repo-diff-gate`，事件 `stop`，不带 `matcher`，超时 6 秒，命令带 `--check code-rules` |
| `hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json` | 新建 | `id` 为 `repo-test-pollution-gate`，事件 `stop`，不带 `matcher`，超时 8 秒，命令带 `--check test-pollution` |
| `test/hook-framework-rules/repo_stop_gate_test.py` | 追加 | 新增测试类 `RepoStopGateDeclarationTest`，不改动 `RepoStopGateBehaviorTest` 的任何断言 |

操作步骤：

1. 复核备份：确认 `D:/tmp/hooks_user_backup_*.json` 存在，且 `sha256sum` 与 `C:/Users/luode/.minimax/hooks.json` 一致；不一致立即停止。
2. 写两份声明：字段集合严格等于 `spec_version`、`hooks` 与单条内的 `id`、`event`、`handler`，`handler` 字段集合为 `name`、`command`、`command_windows`、`timeout_seconds`；文件使用 UTF-8 无 BOM、LF 换行、结尾保留单个换行；内容不得包含禁止词表中的任何词，`stop` 事件只写别名不写宿主事件名。
3. 追加声明测试：测试类 `RepoStopGateDeclarationTest` 的子进程 cwd 取仓库根，仓库根由 `Path(__file__).resolve().parents[2]` 计算，不写死用户目录。
4. 声明合同断言：逐条解析两份声明，断言顶层键集合、`spec_version` 等于 `1.0`、`event` 等于 `stop`、单条不含 `matcher`、`handler.name` 分别为 `hook-framework:repo-diff-gate` 与 `hook-framework:repo-test-pollution-gate` 且长度不超过 64、`timeout_seconds` 分别为 6 与 8、两个 Stop 超时 6 与 8 合计 14 秒不超过同事件共享预算 15 秒，既有自举声明属启动事件不参与 Stop 预算、命令文本不含简体中文、文件字节以 LF 结尾且前三个字节不是 BOM。
5. 禁止词断言：读取 `hook-framework-rules/environment-data/forbidden-terms.txt` 的词表，逐词断言两份声明、包装脚本与测试源码均不包含该词；测试源码本身也不得写出这些词的字面量，用循环收词，避免测试自身踩线。
6. 只读装载断言：在 `tempfile.TemporaryDirectory()` 作为工作区执行装载器只读校验，参数为 `--spec-dir` 指向声明目录、`--profile` 指向 `hook-framework-rules/environment-data/reference-agent.profile.json`、`--scope project`、`--workspace` 指向临时目录，不带 `--apply`；断言退出码 0、标准输出含 `处理器数量：0 -> 3` 与 `结果：校验模式，未写入`、临时目录下没有生成任何 `hooks.json`。
7. 项目级写入演练断言：在同一临时目录追加一次带 `--apply` 的装载器调用，随后用 `rglob` 查找临时目录下的目标配置文件并解析，断言 `enabled` 为真、三个处理器的 `name` 均已出现、三个 `timeout` 分别为 5、6、8、两条新处理器命令不含占位符残留并分别含 `--check code-rules` 与 `--check test-pollution`、文件字节数不超过 262144；断言结束即删除临时目录。
8. 运行下表的验收命令，记录退出码与输出摘要；此步骤只做只读用户级校验，不得带 `--apply`。

可验收完成条件与验证步骤：

| 序号 | cwd | 命令 | 预期退出码 | 输出摘要 |
| --- | --- | --- | --- | --- |
| 1 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/repo_stop_gate_test.py` | 0 | 末行 `OK`，两个测试类全部通过 |
| 2 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B hook-framework-rules/scripts/hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope user --workspace .` | 0 | 输出含 `结果：校验模式，未写入`；目标路径指向用户级配置文件；记录输出中的处理器数量前后值 |
| 3 | `F:/luode-skills` | `sha256sum "C:/Users/luode/.minimax/hooks.json"` 与备份文件比对 | 0 | 哈希与备份一致，确认只读校验没有写盘 |
| 4 | `F:/luode-skills` | `git status --short` | 0 | 出现四个未跟踪新文件与计划文档，共五行 |

验证方式：命令 1 覆盖声明字段、禁止词与装载结果；命令 2 与命令 3 共同证明只读校验不写用户级配置；声明落盘后任何新的桌面会话启动都可能触发自动同步，执行者不得在 `TASK-02` 与 `TASK-04` 之间启动新的桌面会话，若发生自动写入则以 `TASK-04` 的回读结果为准并在测试主文档记录实际状态。

回滚方案：执行 `ROLLBACK-02`，删除两份声明并从测试文件移除 `RepoStopGateDeclarationTest`，保留行为测试与备份。

停止条件：只读用户级校验退出码非 0 或输出出现校验失败文案；声明字段与 schema 冲突且在核对规格表后仍无法消除；备份哈希与用户级配置不再一致；命令 4 出现四个新文件与计划文档之外的改动。触发后停止并报告。

### TASK-03 公共性、聚合门禁与污染扫描复核

目标：在不修改任何文件的前提下，确认 `TASK-01` 与 `TASK-02` 产出的四个新文件满足公共层中性、代码规则聚合门禁、测试不污染生产与编码换行约束；发现违例时只允许回到 `TASK-01` 或 `TASK-02` 的文件修复。

前置依赖：`TASK-02` 四项验收命令全部通过，四个新文件均在位。

文件位置与改动点：本任务不新增也不修改任何文件；修复违例只能改 `hook-framework-rules/scripts/hooks/repo_stop_gate.py`、`test/hook-framework-rules/repo_stop_gate_test.py`、`hook-framework-rules/references/hooks/repo-diff-gate.hook.json`、`hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json` 四个文件，每处修复后重跑受影响命令。

操作步骤：

1. 依次运行下表前四项命令，逐项记录退出码与末行输出；任一退出码非 0 时按失败处理，修复后整表重跑。
2. 运行编码检查命令，确认四个新文件均无 BOM 且以 LF 结尾。
3. 运行状态复核命令，确认 `git status --short` 只出现四个新文件与计划文档，且没有 `__pycache__` 目录生成。

可验收完成条件与验证步骤：

| 序号 | cwd | 命令 | 预期退出码 | 输出摘要 |
| --- | --- | --- | --- | --- |
| 1 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/repo_stop_gate_test.py` | 0 | 末行 `OK` |
| 2 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/public_neutrality_test.py` | 0 | 末行 `OK` |
| 3 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/bootstrap_sync_test.py` | 0 | 末行 `OK`，既有自举测试未受影响 |
| 4 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | 0 | 末行 `[code-rules-gate] CODE RULES GATE: PASS` |
| 5 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | 0 | 末行 `POLLUTION: PASS` |

编码检查命令（cwd 为仓库根）：

```bash
for f in hook-framework-rules/scripts/hooks/repo_stop_gate.py test/hook-framework-rules/repo_stop_gate_test.py hook-framework-rules/references/hooks/repo-diff-gate.hook.json hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json; do printf "%s " "$f"; head -c 3 "$f" | od -An -tx1 | tr -d " \n"; printf " "; tail -c 1 "$f" | od -An -tx1 | tr -d " \n"; printf "\n"; done
```

预期结果：每行前三个字节不是 `ef bb bf`，末尾字节为 `0a`，共四行。

状态复核命令（cwd 为仓库根）：

```bash
git status --short && ls -d hook-framework-rules/scripts/hooks/__pycache__ test/hook-framework-rules/__pycache__ 2>/dev/null || true
```

预期结果：`git status --short` 出现计划文档与四个新文件共五行未跟踪记录；`ls` 输出为空。

验证方式：五项命令与两项辅助检查全部通过后，把退出码与输出摘要写入 `TEST-02`、`TEST-03`、`TEST-04` 证据；本任务不接受口头替代，必须有命令输出。

回滚方案：本任务无自有产物；若连续两轮修复仍不能通过，回滚对应任务，即 `ROLLBACK-02` 或 `ROLLBACK-01`。

停止条件：聚合门禁报出新增文件的违规项且在只改四个新文件的范围内两轮修复仍不通过；污染扫描判定新增测试文件污染生产；公共性测试因禁止词失败且无法在不违反规格的前提下消除；`git status --short` 出现四个新文件与计划文档之外的改动。触发后停止并报告，不得进入 `TASK-04`。

### TASK-04 显式同步用户级配置并完成真实会话验证

目标：通过装载器显式把三个处理器写入用户级配置并回读核对，再在真实桌面会话里完成正例阻断、反例放行与跨项目静默三类端到端验证。

前置依赖：`TASK-03` 五项命令全部通过；`D:/tmp/hooks_user_backup_*.json` 存在且与当前用户级配置哈希一致；执行者不得在此之前启动新的桌面会话。

文件位置与改动点：

| 文件 | 改动类型 | 改动点 |
| --- | --- | --- |
| `C:/Users/luode/.minimax/hooks.json` | 经装载器写入 | 由 1 个处理器变为 3 个处理器；只允许通过 `hook_loader.py --scope user --apply` 写入，禁止任何手工编辑 |
| `F:/luode-skills/hook_probe_violation.py` | 临时探针 | 正例会话期间存在，用于触发 HEADER 阻断，验证完成后立即删除 |
| `D:/tmp/hooks_user_backup_<时间戳>.json` | 只读保留 | 作为回滚依据，周期收口后保留到用户验收 |

操作步骤：

1. 复核前置：执行 `sha256sum "C:/Users/luode/.minimax/hooks.json" D:/tmp/hooks_user_backup_*.json` 与 `wc -c "C:/Users/luode/.minimax/hooks.json"`，记录应用前字节数与 SHA-256；两处哈希不一致时立即停止，不继续执行同步。
2. 同步前只读复核：运行 `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B hook-framework-rules/scripts/hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope user --workspace .`（不带 `--apply`），cwd 为 `F:/luode-skills`，预期退出码 0 且输出含 `结果：校验模式，未写入`，再确认用户级配置哈希未变。
3. 显式同步：运行 `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B hook-framework-rules/scripts/hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope user --apply`，cwd 为 `F:/luode-skills`，预期退出码 0，记录输出中的目标路径、处理器数量前后值与写入结果；若退出码非 0，先比对用户级配置哈希，仍等于备份哈希时停止报告，已变化时执行 `ROLLBACK-04` 后停止。
4. 回读核对：执行 `grep -o "hook-framework:[a-z-]*" "C:/Users/luode/.minimax/hooks.json" | sort | uniq -c`、`grep -o "\"timeout\"[^,}]*" "C:/Users/luode/.minimax/hooks.json"`、`grep -n "\"enabled\"" "C:/Users/luode/.minimax/hooks.json"` 与 `wc -c "C:/Users/luode/.minimax/hooks.json"`，并打印完整文件核对；预期三条托管名各出现一次、超时值为 5、6、8、`enabled` 为真、原有自举处理器的命令文本与备份一致、总字节数不超过 262144。随后执行 `sha256sum "C:/Users/luode/.minimax/hooks.json"` 记录应用后哈希。
5. 幂等复核：再次执行第 3 步同一命令，预期退出码 0、输出中的处理器数量前后值均为 3、结果为 `字节一致，跳过写入`，且 `sha256sum` 与第 4 步记录的应用后哈希一致。
6. 真实会话正例：在仓库根新建探针文件 `F:/luode-skills/hook_probe_violation.py`，内容为单行 `def hook_probe_missing_docstring(): return 1`；用本机桌面新建一个独立本地会话，会话工作目录选 `F:/luode-skills`，在会话中发送一条普通请求并结束回复；宿主此时触发 Stop 处理器，包装脚本以退出码 2 阻断并把标准错误作为原因回传，预期会话出现 `[repo-stop-gate] code-rules 检查发现阻断项，请修复后重新结束回复` 与含 `HEADER` 字样的检查摘要；该轮继续处理并再次结束回复时宿主把 `stop_hook_active` 置真，处理器静默退出码 0 放行。记录会话标识、时间、请求文本与阻断文本，阻断文本不超过 1600 字节。
7. 清理探针并验证反例：执行 `rm -f F:/luode-skills/hook_probe_violation.py` 后用 `git status --short` 确认探针文件不再出现；在仓库根新建另一个独立本地会话，完成一轮普通问答并结束回复，此时工作树只有四个合规新文件与计划文档，处理器子进程检查通过并静默退出码 0，会话不出现任何 `[repo-stop-gate]` 文本，也无阻断提示。
8. 跨项目会话验证：新建独立本地会话，工作目录选非本仓库的已有目录（例如 `D:/谷歌云盘/知识库`），只读完成一轮普通问答并结束回复，不在该目录写入任何文件；归属守卫在读取改动状态与启动子进程之前静默退出码 0，会话不出现任何 `[repo-stop-gate]` 文本；随后再次执行第 4 步的 `grep` 与 `sha256sum` 命令，确认用户级配置仍为 3 个处理器且哈希与第 5 步一致。
9. 清理与登记：确认仓库内无探针文件、无临时目录、无 `__pycache__`；在测试主文档与交接中登记备份文件绝对路径、应用前哈希、应用后哈希与两次同步的时间。

可验收完成条件与验证步骤：

| 序号 | cwd | 命令或观察对象 | 预期退出码 | 输出摘要或观察结论 |
| --- | --- | --- | --- | --- |
| 1 | `F:/luode-skills` | 第 2 步只读用户级校验 | 0 | 输出含 `结果：校验模式，未写入`，用户级配置哈希未变 |
| 2 | `F:/luode-skills` | 第 3 步显式同步 | 0 | 输出含目标路径、处理器数量与写入结果，文件字节数不超过 262144 |
| 3 | `F:/luode-skills` | 第 4 步回读命令组 | 0 | 三条托管名各一次，超时 5、6、8，`enabled` 为真，原自举处理器在列 |
| 4 | `F:/luode-skills` | 第 5 步幂等复核 | 0 | 处理器数量前后均为 3，结果为 `字节一致，跳过写入`，哈希与首次同步后一致 |
| 5 | 本机桌面独立会话 | 第 6 步正例会话观察项 | 无命令退出码，按观察判定 | 出现阻断文案与 `HEADER` 摘要各一次，续跑后放行 |
| 6 | 本机桌面独立会话 | 第 7 步反例会话观察项 | 无命令退出码，按观察判定 | 无 `[repo-stop-gate]` 文本，无阻断提示 |
| 7 | 本机桌面独立会话 | 第 8 步跨项目会话观察项 | 无命令退出码，按观察判定 | 无 `[repo-stop-gate]` 文本，用户级配置仍 3 个处理器 |

验证方式：命令类验收以退出码与输出摘要为准；会话类验收以会话标识、时间、输入文本与输出文本为准，并在测试主文档中原样记录阻断首行与检查摘要行。两类验收缺一不可。

回滚方案：执行 `ROLLBACK-04`，先删除两份声明与包装脚本以阻止再次自动写回，再比对应用后哈希并整文件恢复备份，回读处理器总数回到 1。

停止条件：同步退出码非 0；回读处理器数不等于 3 或超时值不等于 5、6、8；幂等复核哈希与首次不一致；正例会话未出现阻断文本；反例或跨项目会话出现 `[repo-stop-gate]` 文本；跨项目会话期间工作目录出现任何新增或修改文件；用户级配置哈希意外变化。触发后停止并按 `ROLLBACK-04` 收尾。

### TASK-05 落盘测试主文档并更新项目交接

目标：把 `TEST-01` 至 `TEST-08` 的真实测试记录、命令与退出码整理成测试主文档，并把本周期交接写入 `PROJECT_CURRENT.md`，完成收口复核且保持未提交状态。

前置依赖：`TASK-04` 验收项全部通过，用户级配置已为 3 个处理器且备份文件在位。

文件位置与改动点：

| 文件 | 改动类型 | 改动点 |
| --- | --- | --- |
| `doc/5-tests/<时间戳>_TEST-SKILL-HOOK-01_Stop门禁首批Hook接入测试记录.md` | 新建 | 按测试文档模板记录八组真实测试证据 |
| `PROJECT_CURRENT.md` | 修改 | 在顶部当天小节内追加上周期交接段，不新增日期小节 |
| `D:/tmp/project_current_before_t05.md` | 临时备份 | 修改前复制并记录哈希，用于 `ROLLBACK-05` |

操作步骤：

1. 备份 `PROJECT_CURRENT.md`：复制到 `D:/tmp/project_current_before_t05.md` 并记录字节数与 SHA-256。
2. 新建测试主文档：文件名为当天时间戳加 `TEST-SKILL-HOOK-01_Stop门禁首批Hook接入测试记录`；frontmatter 字段与既有测试文档一致，`doc_type` 为 `test`，`source_ids` 为 `[REQ-SKILL-HOOK-01, CYCLE-SKILL-HOOK-01]`，其中 `REQ-SKILL-HOOK-01` 为本周期需求标识，来源为审计文档 `SKILL-HOOK-AUDIT-002`；H1 之后写单段八标签白话契约；正文依次写 `## 文档信息`、图片资产决策 N/A 行（原因写只含文本与命令证据且不含位图，证据写正文无图片语法）、`## 测试环境与基线`、`## 测试用例与真实结果`、`## 验收追踪矩阵`、`## 未覆盖项与环境边界`、`## 验证结论`、`## 完成标准`。真实测试记录按 `TEST-01` 至 `TEST-08` 逐组写命令、cwd、退出码、输出摘要、执行时间与证据来源，禁止写入未实际执行的命令或结果。
3. 更新 `PROJECT_CURRENT.md`：仅在顶部当天日期小节内追加本周期交接段，内容包含周期目标、五个任务状态、三项文档校验结果、同步前与同步后哈希、用户级配置备份路径、待用户确认的提交动作与下一步建议；不新增日期小节，文件字节数不超过 51200。
4. 依次运行下表的收口校验命令，逐项记录退出码与输出摘要；任一项失败先修复对应文档再整表重跑。
5. 收口状态复核：确认 `git status --short` 只列四个新文件、计划文档、测试主文档与 `PROJECT_CURRENT.md`；`git diff --cached --name-only` 输出为空；`git rev-parse HEAD` 仍为基线提交；不执行提交与推送。

可验收完成条件与验证步骤：

| 序号 | cwd | 命令 | 预期退出码 | 输出摘要 |
| --- | --- | --- | --- | --- |
| 1 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B delivery-rules/scripts/validate_engineering_docs.py --root . --doc doc/3-实施/2026-12-15_224004_SKILL-HOOK-AUDIT-002_实施周期01_Stop门禁首批Hook接入与验证.md --profile implementation_cycle` | 0 | 输出 JSON 中 `valid` 为真，`status` 为 `PASS`，`errors` 为空 |
| 2 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B delivery-rules/scripts/check_punctuation.py --lang zh doc/3-实施/2026-12-15_224004_SKILL-HOOK-AUDIT-002_实施周期01_Stop门禁首批Hook接入与验证.md` | 0 | 输出 `punctuation: ok` |
| 3 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B planning-rules/scripts/check_plan_readiness.py doc/3-实施/2026-12-15_224004_SKILL-HOOK-AUDIT-002_实施周期01_Stop门禁首批Hook接入与验证.md --explain` | 0 | 结论含 `READY`，无阻断项 |
| 4 | `F:/luode-skills` | 对测试主文档执行 `validate_engineering_docs.py` 的 `test` profile | 0 | 输出 JSON 中 `valid` 为真，`status` 为 `PASS`，`errors` 为空 |
| 5 | `F:/luode-skills` | 对测试主文档执行 `check_punctuation.py --lang zh` | 0 | 输出 `punctuation: ok` |
| 6 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B context-recovery-rules/scripts/archive_project_current.py --check` | 0 | 输出 `ARCHIVE: PASS` 且字节数与日期小节数在阈值内 |
| 7 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/run_python_tests.py` | 记录真实退出码 | 记录末段汇总；凡非 0 的失败项逐项写入测试主文档未覆盖项，并标明是否属于既有范围外基线 |
| 8 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | 0 | 末行 `[code-rules-gate] CODE RULES GATE: PASS` |
| 9 | `F:/luode-skills` | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | 0 | 末行 `POLLUTION: PASS` |
| 10 | `F:/luode-skills` | `git diff --check` 与 `git status --short` 与 `git rev-parse HEAD` | 0 | `git diff --check` 无输出；状态只含预期七个路径；`HEAD` 仍为基线提交 |

第 4 项与第 5 项命令里的测试主文档路径替换为第 2 步实际创建的文件名，profile 取 `test`，`--root` 取 `.`。

验证方式：第 1 至第 3 项复核计划文档格式、标点与开工就绪度；第 4 至第 5 项复核测试主文档；第 6 项复核项目状态文件体积与日期小节；第 7 至第 10 项复核代码规则、污染扫描、空白字符与收口状态。所有退出码与摘要原样写入测试主文档并作为最终交付说明依据。

回滚方案：执行 `ROLLBACK-05`，删除新建测试主文档，并用 `D:/tmp/project_current_before_t05.md` 的原始内容仅还原本次追加的交接段，保留 `PROJECT_CURRENT.md` 其余内容。

停止条件：测试主文档校验或标点校验失败且修正两轮仍不通过；`PROJECT_CURRENT.md` 新增了日期小节或字节数超过 51200；`git diff --cached --name-only` 非空；`HEAD` 偏离基线提交；`git status --short` 出现预期七个路径之外的文件；`run_python_tests.py` 出现无法归因于既有范围外基线的新失败。触发后停止并报告失败输出，不以口头说明替代文档修复。

## 文件/符号操作契约

| 文件 | 符号或结构 | 操作 | 契约要点 | 约束 |
| --- | --- | --- | --- | --- |
| `hook-framework-rules/scripts/hooks/repo_stop_gate.py` | 模块常量 `REPO_ROOT`、`CHECK_SCRIPTS`、`GIT_STATUS_TIMEOUT_SECONDS`、`MAX_STDERR_BYTES`、`MAX_CHILD_OUTPUT_BYTES`、`EXIT_ALLOW`、`EXIT_WARN`、`EXIT_BLOCK` 与固定文案常量 | 新建 | `CHECK_SCRIPTS` 映射检查名到脚本相对路径、内部超时与阻断标记；`REPO_ROOT` 由脚本路径向上三级解析；每条固定文案只定义一次 | 只读脚本；零位置参数；只接受 `--check code-rules` 与 `--check test-pollution` |
| `hook-framework-rules/scripts/hooks/repo_stop_gate.py` | 函数 `parse_check`、`read_stdin_context`、`resolve_cwd`、`is_inside_repo`、`repo_has_changes`、`run_gate`、`build_excerpt`、`emit_block`、`emit_warning`、`main` | 新建 | 每个函数均由 `main` 生产路径调用；每个函数与模块写中文函数头并含最近修改时间；禁止缺省参数用于测试注入 | 不新增测试专用函数、参数、字段或第二入口 |
| `test/hook-framework-rules/repo_stop_gate_test.py` | 类 `RepoStopGateBehaviorTest` 十一个方法与类 `RepoStopGateDeclarationTest` | 新建并追加 | 仅以 `subprocess.run` 调用包装脚本与装载器，不导入生产模块；临时目录由 `tempfile.TemporaryDirectory()` 管理 | 文件名为后缀式 `_test.py`；不写死用户目录；不出现禁止词字面量 |
| `hook-framework-rules/references/hooks/repo-diff-gate.hook.json` | 顶层 `spec_version`、`hooks`；处理器 `id`、`event`、`handler`；`handler` 内 `name`、`command`、`command_windows`、`timeout_seconds` | 新建 | `id` 为 `repo-diff-gate`；`event` 为 `stop`；无 `matcher`；超时 6；命令含 `--check code-rules` | UTF-8 无 BOM、LF；禁止词零命中 |
| `hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json` | 同上结构 | 新建 | `id` 为 `repo-test-pollution-gate`；`event` 为 `stop`；无 `matcher`；超时 8；命令含 `--check test-pollution` | UTF-8 无 BOM、LF；禁止词零命中 |
| `C:/Users/luode/.minimax/hooks.json` | 顶层 `enabled` 与事件分组；每个处理器由装载器按宿主格式生成 | 经装载器写入 | 由 1 个处理器变为 3 个；新增两条命令已替换占位符为仓库绝对路径；总字节数不超过 262144 | 仅经 `hook_loader.py --apply` 写入；写入前须有哈希一致的备份；禁止手工编辑 |
| `doc/5-tests/<时间戳>_TEST-SKILL-HOOK-01_Stop门禁首批Hook接入测试记录.md` | frontmatter、单段八标签契约、`TEST-01` 至 `TEST-08` 真实结果 | 新建 | 与既有测试文档模板字段一致；每组含命令、cwd、退出码、输出摘要与执行时间 | 只写实际执行过的命令与结果 |
| `PROJECT_CURRENT.md` | 顶部当天小节内的周期交接段 | 修改 | 只追加交接段，不新增日期小节 | 字节数不超过 51200；修改前备份，回滚只还原追加段 |

## 当前周期验证矩阵

| 编号 | 验证目标 | 对应验收 | 执行任务 | 真实测试入口与验证步骤 | 通过标准 | 证据落点 |
| --- | --- | --- | --- | --- | --- | --- |
| `TEST-01` | 包装脚本退出码三态、静默、截断与不回显行为 | `AC-03`、`AC-04`、`AC-05`、`AC-06` | `TASK-01` | 运行 `test/hook-framework-rules/repo_stop_gate_test.py`，cwd 为仓库根，覆盖十一个行为方法与两个检查名子用例 | 退出码 0，末行 `OK`，失败数 0 | 命令输出摘要写入测试主文档 `TEST-01` 行 |
| `TEST-02` | 公共层中性与自举链路不受影响 | `AC-09`、`AC-10` | `TASK-03` | 运行 `test/hook-framework-rules/public_neutrality_test.py` 与 `bootstrap_sync_test.py`，前者同时校验禁止词 | 两项均退出码 0，末行 `OK` | 命令输出摘要写入测试主文档 `TEST-02` 行 |
| `TEST-03` | 代码规则聚合门禁对新增资产通过 | `AC-10` | `TASK-03`、`TASK-05` | 运行 `git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | 退出码 0，末行 `[code-rules-gate] CODE RULES GATE: PASS` | 命令输出摘要写入测试主文档 `TEST-03` 行 |
| `TEST-04` | 测试不污染生产 | `AC-10` | `TASK-03`、`TASK-05` | 运行 `test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | 退出码 0，末行 `POLLUTION: PASS` | 命令输出摘要写入测试主文档 `TEST-04` 行 |
| `TEST-05` | 声明可装载为三处理器、只读校验不写盘、显式同步后回读与幂等 | `AC-02`、`AC-06`、`AC-07` | `TASK-02`、`TASK-04` | 项目级临时目录只读校验与写入演练；用户级只读校验；用户级显式同步；回读三条托管名与超时；第二次同步比对哈希 | 项目级输出含 `处理器数量：0 -> 3`；用户级只读输出含 `结果：校验模式，未写入`；回读三条托管名各一次且超时为 5、6、8；第二次同步哈希一致 | 输出摘要与三个哈希写入测试主文档 `TEST-05` 行 |
| `TEST-06` | 真实会话正例阻断、反例放行、跨项目静默 | `AC-03`、`AC-07`、`AC-08` | `TASK-04` | 真实测试采用本机桌面独立会话：探针文件正例一轮；无探针反例一轮；仓库外目录跨项目会话一轮 | 正例出现阻断文案与 `HEADER` 摘要各一次并续跑放行；反例与跨项目会话无 `[repo-stop-gate]` 文本；跨项目会话后用户级配置仍为 3 个处理器 | 会话标识、时间、输入、阻断文本与观察结论写入测试主文档 `TEST-06` 行 |
| `TEST-07` | 全量 Python 测试回归 | `AC-12` | `TASK-05` | 运行 `test/run_python_tests.py` | 记录真实退出码；既有范围外失败逐项列明且与基线一致；不出现新增失败 | 输出末段汇总写入测试主文档 `TEST-07` 行 |
| `TEST-08` | 文档格式、标点、开工就绪、项目状态体积与收口状态 | `AC-01`、`AC-11`、`AC-12` | `TASK-05` | 对计划文档与测试主文档运行文档校验与标点校验；对计划文档运行就绪度检查；运行 `archive_project_current.py --check`、`git diff --check`、编码检查、`git status --short`、`git diff --cached --name-only` 与 `git rev-parse HEAD` | 两项文档校验均退出码 0 且 `status` 为 `PASS`；标点校验输出 `punctuation: ok`；就绪度检查含 `READY`；归档检查 `ARCHIVE: PASS`；空白检查无输出；状态只列七个预期路径；暂存区为空；`HEAD` 为基线提交 | 命令输出摘要写入测试主文档 `TEST-08` 行与交付说明 |

### 验证与回滚时序

图形目的：把备份、只读校验、显式同步、宿主触发包装脚本的三条分支与失败回滚串成一条时序，避免执行者漏掉先备份后声明或先删声明再恢复的顺序约束。
关联 ID：TASK-01 至 TASK-05、TEST-05、TEST-06、ROLLBACK-04。

```mermaid
sequenceDiagram
    participant EX as 执行者
    participant LD as 装载器
    participant CFG as 用户级配置
    participant HOST as 桌面宿主
    participant SG as 包装脚本
    participant CK as 检查脚本
    EX->>CFG: TASK-01 备份并记录字节与 SHA-256
    EX->>LD: TASK-02 只读校验 --scope user
    LD-->>EX: 结果：校验模式，未写入
    EX->>LD: TASK-04 显式同步 --scope user --apply
    LD->>CFG: 写入三个处理器并保留原处理器
    LD-->>EX: 输出处理器数量前后值与写入结果
    EX->>CFG: 回读三条托管名并记录应用后哈希
    HOST->>SG: Stop 事件触发并传入上下文 JSON
    SG->>SG: 校验 stop_hook_active 与 cwd 归属
    alt 仓库内且工作树有改动
        SG->>CK: 以 --root 与 --diff-only 运行检查
        CK-->>SG: 返回退出码与输出文本
        alt 退出码 0
            SG-->>HOST: 静默退出码 0，放行
        else 退出码 1 且含阻断标记
            SG-->>HOST: 退出码 2，标准错误回传原因并截断
            HOST->>HOST: 续跑并把 stop_hook_active 置真
        else 其他失败
            SG-->>HOST: 退出码 1，标准错误单行告警
        end
    else 仓库外或无改动或续跑
        SG-->>HOST: 静默退出码 0，放行
    end
    EX->>CFG: 失败时先删声明与包装脚本，再整文件恢复备份
```

## 周期阻断、停止与回滚

### 开工前起始复核条件

| 复核项 | 命令 | 通过条件 | 不通过处置 |
| --- | --- | --- | --- |
| 基线提交 | `git rev-parse HEAD`，cwd 为 `F:/luode-skills` | 等于 `ff249eb64af1958770d2a31505b853f46a0d6616`，或其后仅有本计划文档相关的 `doc/` 提交 | 停止并报告实际提交与差异文件列表 |
| 工作树状态 | `git status --short` | 为空，或仅出现本计划文档一行未跟踪记录 | 停止，不清理也不覆盖其他改动 |
| 声明目录 | `ls hook-framework-rules/references/hooks` | 仅 `bootstrap-sync.hook.json` 一个文件 | 停止，登记多出的文件名后报告 |
| 目标文件不存在 | `ls hook-framework-rules/scripts/hooks/repo_stop_gate.py test/hook-framework-rules/repo_stop_gate_test.py hook-framework-rules/references/hooks/repo-diff-gate.hook.json hook-framework-rules/references/hooks/repo-test-pollution-gate.hook.json` | 四项均提示不存在 | 停止，说明同名文件来源后由用户决定 |
| 用户级配置 | `sha256sum "C:/Users/luode/.minimax/hooks.json"` 与 `wc -c "C:/Users/luode/.minimax/hooks.json"`，并备份到 `D:/tmp/hooks_user_backup_<时间戳>.json` | 配置存在、哈希已记录、处理器数为 1（`hook-framework:bootstrap-sync`）、字节数不超过 262144、备份哈希一致 | 停止，不创建任何文件 |
| 只读基线 | `code_rules_gate.py --root . --diff-only`、`scan_test_pollution.py --root . --diff-only`、`archive_project_current.py --check` | 三项退出码 0 | 停止并报告失败输出 |
| 装载器只读 | `hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope project --workspace <临时目录>`，不带 `--apply` | 退出码 0，输出含 `处理器数量：0 -> 1` 与 `结果：校验模式，未写入`，临时目录未生成配置文件 | 停止并报告 |
| 项目状态文件 | `wc -c PROJECT_CURRENT.md` 与 `archive_project_current.py --check` | 字节数不超过 51200，输出含 `ARCHIVE: PASS` | 停止并报告阈值告警 |

### 停止条件

1. 任一进入条件或起始复核条件不满足且不属于允许继续的文档追加提交。
2. 用户级配置备份未完成、备份哈希不一致，或统一同步前配置已被其他进程改动。
3. 任一小任务的两轮修复后验收命令仍失败，或失败原因超出该任务允许改动的文件范围。
4. 声明内容无法在不触碰禁止词表与闭集字段的前提下满足校验。
5. 显式同步后回读处理器数不等于 3、超时不是 5、6、8，或第二次同步的哈希与第一次不一致。
6. 真实会话正例未出现阻断文案，反例或跨项目会话出现 `[repo-stop-gate]` 文本，或跨项目会话目录出现任何文件写入。
7. `git status --short` 出现本计划、四个新文件、测试主文档与 `PROJECT_CURRENT.md` 之外的任何路径，或 `HEAD` 偏离基线，或暂存区非空。
8. 用户明确要求停止或调整范围。

### 回滚任务

| 编号 | 适用任务 | 触发条件 | 操作步骤 | 回滚后验证 | 遗留处置 |
| --- | --- | --- | --- | --- | --- |
| `ROLLBACK-01` | `TASK-01` | 包装脚本或行为测试两轮修复失败 | 删除 `hook-framework-rules/scripts/hooks/repo_stop_gate.py` 与 `test/hook-framework-rules/repo_stop_gate_test.py`（存在才删） | `git status --short` 仅计划文档一行；两个文件不存在 | 备份文件保留在 `D:/tmp` 并在报告中登记路径 |
| `ROLLBACK-02` | `TASK-02` | 声明测试或只读装载校验两轮修复失败 | 删除两份 Stop 声明；从测试文件移除 `RepoStopGateDeclarationTest`，保留行为测试 | `ls hook-framework-rules/references/hooks` 仅含自举声明；只读装载校验恢复输出 `处理器数量：0 -> 1` | 记录被删声明的内容摘要 |
| `ROLLBACK-03` | `TASK-03` | 复核命令失败且修复两轮不通过 | 本任务无自有文件，不单独回滚，按失败来源转 `ROLLBACK-01` 或 `ROLLBACK-02` | 对应回滚后的验证项通过 | 失败输出摘录写入报告 |
| `ROLLBACK-04` | `TASK-04` | 同步后回读失败、幂等哈希不一致或真实会话验证未达预期 | 第一步删除两份 Stop 声明与包装脚本；第二步比对当前用户级配置哈希与记录的应用后哈希；第三步一致时用 `D:/tmp/hooks_user_backup_<时间戳>.json` 整文件恢复并执行 `sha256sum`；第四步不一致时停止，不覆盖 | 声明目录仅自举声明；用户级配置哈希等于备份哈希；回读处理器总数为 1 且自举处理器命令与备份一致 | 备份文件保留至用户验收；若 `TASK-05` 已落盘，先后执行 `ROLLBACK-05` |
| `ROLLBACK-05` | `TASK-05` | 测试主文档校验失败或项目状态更新越界 | 删除新建测试主文档；比对当前 `PROJECT_CURRENT.md` 与 `D:/tmp/project_current_before_t05.md`，确认仅含本周期追加内容时整文件还原，否则仅移除追加的交接段 | `archive_project_current.py --check` 输出 `ARCHIVE: PASS`；`git status --short` 只含计划文档与回滚后保留的资产 | 校验输出写入报告 |

回滚通用约束：禁止使用 `git reset --hard`、`git checkout --`、`git clean` 与任何写 Git 历史的命令；只回滚本周期产生的文件与段落，不覆盖其他未提交内容；每次回滚后重跑受影响校验并记录退出码；回滚完成后保持未提交状态并把回滚范围、验证输出与遗留文件路径写入交接；备份文件与测试临时产物在用户验收前不删除。

## 周期可行性假设与探针

以下可行性判断来自撰写本计划之前会话中真实工具调用留下的只读输出记录，包含入口耗时、输出规模、路径解析与装载器只读校验；本轮编写计划期间只读取文件与运行只读检索，未重复运行写盘脚本与真实会话。每条给出证据编号、实测数据与失效处置，真实会话的端到端行为安排在 `TASK-04` 的 `TEST-06` 由执行者现场确证。

### FEAS-01 首批入口只读实测与耗时预算

实测条件：cwd 为仓库根 `F:/luode-skills`，解释器为 `C:/Python314/python.exe -B`，同一入口执行三次取最短耗时；实测前后 `git status --porcelain` 均为空，证明入口只读。另以 `D:/tmp` 为 cwd、使用绝对脚本路径与 `--root F:/luode-skills` 复测七个入口，耗时与仓库根 cwd 同量级（`code_rules_gate` 0.724 秒、`scan_test_pollution` 4.086 秒、`check_function_header` 0.271 秒、`check_hardcode_constants` 0.282 秒、`check_credential_placement` 0.218 秒、`description_audit` 0.221 秒、`archive_project_current --check` 0.087 秒）。路径别名实测：`Path("F:/luode-skills").resolve()` 与 `Path("D:/谷歌云盘/luode-skills").resolve()` 均解析为 `D:\谷歌云盘\luode-skills`，且 `os.path.samefile` 返回真，故 `{repo_root}` 替换出的绝对路径与当前工作目录指向同一物理仓库。

| 编号 | 入口命令 | 退出码 | 最短耗时（秒） | 标准输出字节 | 输出摘要 |
| --- | --- | --- | --- | --- | --- |
| M01 | `code_rules_gate.py --root . --diff-only` | 0 | 0.735 | 282 | 11 行，含 `[code-rules-gate] 子门禁结论：` 开头的摘要行与通过末行 |
| M02 | `scan_test_pollution.py --root . --diff-only` | 0 | 2.918 | 63 | 3 行，首行 `扫描生产文件 0 个，命中 0 条。` |
| M03 | `check_function_header.py --root . --diff-only` | 0 | 0.146 | 63 | 2 行通过摘要 |
| M04 | `check_hardcode_constants.py --root . --diff-only` | 0 | 0.217 | 51 | 通过摘要，无违例项 |
| M05 | `check_credential_placement.py --root . --diff-only` | 0 | 0.132 | 65 | 通过摘要，无凭据命中项 |
| M06 | `description_audit.py --root .` | 0 | 0.104 | 211 | 7 行统计摘要，只读返回 0，不代表审计结论清零 |
| M07 | `archive_project_current.py --check` | 0 | 0.047 | 68 | 1 行 `ARCHIVE: PASS（10275 字节 / 3 个日期小节，未超阈值）` |

装载器只读校验实测：项目级作用域在仓库根运行输出 3 行、91 字节、退出码 0，含 `结果：校验模式，未写入`；用户级作用域输出目标 `C:\Users\luode\.minimax\hooks.json`、3 行、109 字节、退出码 0，且未改动该文件。

预算推断：Stop 两条声明超时取 6 与 8，对应包装脚本内部子进程超时取 5 与 7；M01 最短 0.735 秒相对内部 5 秒留有约 4.2 秒余量，M02 最短 2.918 秒相对内部 7 秒留有约 4.0 秒余量，内部超时比声明超时各少 1 秒以保证包装脚本先按退出码 1 或 2 返回，而不是被宿主超时终止；两条声明合计 14 秒不超过同事件共享的 15 秒预算。失效处置：若 `TASK-04` 实测耗时接近内部超时，按停止条件触发 `ROLLBACK-04`，并回到 `TASK-02` 重新评估超时再走同步流程。

### FEAS-02 全量基线不支持直接挂载

| 编号 | 全量入口命令 | 退出码 | 耗时（秒） | 标准输出字节 | 输出摘要 |
| --- | --- | --- | --- | --- | --- |
| F01 | `check_function_header.py --root .`（全量） | 1 | 1.000 | 9099 | 84 行，`扫描文件 223 个；PASS=1073 INVALID=82 MISSING=699` |
| F02 | `check_hardcode_constants.py --root .`（全量） | 1 | 5.522 | 354451 | 936 行，`扫描文件 1498 个；违例 934 处` |
| F03 | `check_credential_placement.py --root .`（全量） | 0 | 7.493 | 68 | 通过摘要一行 |
| F04 | `scan_test_pollution.py --root .`（全量） | 0 | 3.321 | 10697 | 147 行，`扫描生产文件 245 个，命中 69 条。` |

推断与结论：全量扫描存在 82 处 INVALID、699 处 MISSING 与 934 处违例的既有基线，且 F02 输出 354451 字节、F03 耗时 7.493 秒，挂到 Stop 会带来持续阻断与刷屏，因此两条 Stop 入口只以 `--diff-only` 与 `--root` 调用；聚合门禁本身亦包含 `--diff-only` 选项且默认开启，包装脚本显式传入该参数。失效处置：若执行时发现入口不再支持 `--diff-only`，按停止条件在 `TASK-01` 阶段停止并报告命令输出。

### FEAS-03 宿主上下文与装载器契约依据

只读依据包括产品 Hook 文档记录、`hook-framework-rules/references/hook-spec.md`、`hook-spec.schema.json`、`reference-agent.profile.json` 与 `hook_loader.py`、`spec_merger.py`、`bootstrap_sync.py` 源码。要点：用户级配置对所有本地会话生效；项目级配置需手动开启且项目文件忽略 `enabled` 字段；处理器上限 64、配置上限 262144 字节；同事件处理器共享 15 秒；`timeout_seconds` 取 1 至 10 的整数；退出码 0 为成功、非 0 且非 2 视为 Hook 失败后继续、退出码 2 为阻断且标准错误作为原因回传；Stop 阻断触发续跑后上下文含 `stop_hook_active` 为真，此时处理器以退出码 0 放行，避免循环阻断；声明文件放在声明目录后，下一次任意项目会话启动会由自举脚本自动同步到用户级配置。

失效处置：若真实宿主对 Stop 退出码 2 或 `stop_hook_active` 的行为与文档记录不符，`TEST-06` 会观察到阻断文本缺失或重复阻断，按停止条件执行 `ROLLBACK-04` 并在测试主文档记录实际观察，不改写文档记录以迁就结果。

## 反方批判与开工前裁决事项

反方批判一：Stop 阻断只在每次回复结束时触发，且 `stop_hook_active` 为真时处理器必须以退出码 0 放行，因此模型在续跑中只修复部分文件后再次结束回复时不会被第二次拦截，存在带病结束的残余缺口。缓解：阻断首行固定要求修复后重新结束回复，检查摘要包含违规文件名，执行者在 `TEST-06` 记录阻断文本并在交接中说明该残余风险；节点阻断的补齐方式留给后续周期评估，不在本周期扩大范围。

反方批判二：用户级配置对所有项目生效，其他项目每次结束回复都会启动一次 Python 解释器解析标准输入 JSON。缓解：包装脚本把 `stop_hook_active` 判定、`cwd` 归属判定与 `git status` 放在子进程之前，仓库外会话只付出一次解释器启动与一次 JSON 解析成本；宿主侧没有按项目过滤的字段，该成本属于用户级作用域的固有代价，`TEST-06` 的跨项目会话会记录观察结果。把作用域改为项目级的备选方案被否决，原因是需要手动开启、项目级文件忽略 `enabled` 字段、修改项目文件会关闭开关、`.minimax/` 未在 `.gitignore` 中易被误提交。

反方批判三：声明落入声明目录后，下一次任意项目会话启动都会自动把两条新处理器同步进用户级配置，绕开显式同步与回读记录。缓解：`TASK-01` 第一步先备份并记录哈希，备份未完成禁止创建声明；`TASK-02` 与 `TASK-04` 之间禁止开启新的桌面会话；若仍被自动写入，则以 `TASK-04` 回读结果与备份哈希对照，必要时按 `ROLLBACK-04` 恢复。

反方批判四：行为测试依赖子进程、临时目录与假脚本，若对主机路径风格或换行敏感会在真实环境失败。缓解：测试全部在 `tempfile.TemporaryDirectory()` 内构造，临时仓库经 `git init` 与 `.git/info/exclude` 制造干净树，断言只比对退出码、字节上限、固定文案与标记字符串，不断言完整路径大小写；失败时只允许在测试文件内最多修复两轮。

开工前裁决事项：无，无需用户裁决。

已收敛假设：

- 假设一：宿主对 Stop 事件退出码 2 阻断、续跑上下文 `stop_hook_active` 为真的事实按产品文档与 `hook-spec.md` 成立，由 `TASK-04` 真实会话现场确证，出现偏差即按 `ROLLBACK-04` 回滚。
- 假设二：`hook_loader.py` 不带 `--apply` 不写盘，写入只发生在显式 `--apply`；此前只读校验输出中的处理器数量前值以实际命令输出原样记录，本计划不预设该数值。
- 假设三：两条声明的单次耗时在实测范围内，超时取 6 与 8、内部超时取 5 与 7 均落在宿主合法区间 1 至 10 且合计 14 秒不超过 15 秒共享预算；若执行时耗时超出余量则停止并按回滚处理。
- 假设四：备份文件与临时测试产物存放于 `D:/tmp`，不在仓库内产生未跟踪残留；仓库提交动作由用户在本周期收口后决定，执行者保持未提交状态。

## 周期追踪矩阵

| 验收编号 | 验收条款 | 需求 | 任务 | 测试 | 证据 |
| --- | --- | --- | --- | --- | --- |
| `AC-01` | 全部 33 个 skill 的分批、纳入与排除结论明确且覆盖无遗漏 | `REQ-01` | `TASK-02`、`TASK-05` | `TEST-01`、`TEST-08` | `EVIDENCE-02`、`EVIDENCE-04` |
| `AC-02` | 两条 Stop 声明字段合规、可被装载器识别为三个处理器，超时 6 与 8 合计 14 秒不超过 15 秒 | `REQ-02` | `TASK-02` | `TEST-01`、`TEST-05`、`TEST-08` | `EVIDENCE-01`、`EVIDENCE-02` |
| `AC-03` | 包装脚本具备 `cwd` 归属守卫，仓库外会话静默放行，续跑状态静默退出码 0 | `REQ-03` | `TASK-01` | `TEST-01`、`TEST-06` | `EVIDENCE-01`、`EVIDENCE-02` |
| `AC-04` | 干净工作树不启动检查子进程，有改动时才调用，标准输出恒为空 | `REQ-02` | `TASK-01` | `TEST-01` | `EVIDENCE-01` |
| `AC-05` | 退出码语义清晰，阻断时标准错误截断不超过 1600 字节且不回显标准输入内容与凭据 | `REQ-02` | `TASK-01` | `TEST-01` | `EVIDENCE-01` |
| `AC-06` | 重复执行幂等，只读入口并发无锁且顺序无关，第二次同步文件哈希不变 | `REQ-03` | `TASK-01`、`TASK-04` | `TEST-01`、`TEST-05` | `EVIDENCE-01`、`EVIDENCE-04` |
| `AC-07` | 用户级配置具备备份、显式同步、回读三个处理器与整文件恢复流程 | `REQ-04` | `TASK-01`、`TASK-02`、`TASK-04` | `TEST-05` | `EVIDENCE-04` |
| `AC-08` | 真实会话正例出现阻断文案、反例零输出放行、跨项目会话无影响 | `REQ-06` | `TASK-04` | `TEST-06` | `EVIDENCE-04` |
| `AC-09` | 包装脚本、声明与测试不含禁止词，公共性测试与自举测试通过 | `REQ-07` | `TASK-02`、`TASK-03` | `TEST-02` | `EVIDENCE-02` |
| `AC-10` | 规则对齐：函数头与中文注释完整、测试位于 `test/hook-framework-rules/`、测试不污染生产、声明目录为唯一真源、不手工编辑用户级配置 | `REQ-07` | `TASK-01`、`TASK-02`、`TASK-03` | `TEST-01`、`TEST-03`、`TEST-04` | `EVIDENCE-01`、`EVIDENCE-02` |
| `AC-11` | 计划文档与测试主文档落盘并通过格式、标点与开工就绪校验 | `REQ-08` | `TASK-05` | `TEST-08` | `EVIDENCE-04` |
| `AC-12` | 工作树只含预期改动、无临时文件残留、未提交未推送且回滚可执行 | `REQ-04`、`REQ-08` | `TASK-05` | `TEST-07`、`TEST-08` | `EVIDENCE-04` |

需求与证据索引：`REQ-01` 分批与范围；`REQ-02` 逐条接入规格；`REQ-03` 作用域与跨项目隔离；`REQ-04` 备份同步与回滚；`REQ-05` 任务拆分与验收命令（落点为 `TASK-01` 至 `TASK-05` 各自的可验收完成条件表）；`REQ-06` 只读实测与真实会话验证；`REQ-07` 规则对齐与公共性约束；`REQ-08` 文档校验与收口状态。`EVIDENCE-01` 为 FEAS-01 只读实测数据与 `TEST-01` 输出；`EVIDENCE-02` 为分批表、声明断言、`TEST-02` 与 `TEST-03`、`TEST-04` 输出；`EVIDENCE-03` 为备份路径、应用前后哈希、回读摘要与幂等比对；`EVIDENCE-04` 为 `TEST-05` 至 `TEST-08` 的命令输出、真实会话记录、文档校验与收口状态。

## 自审结论

- 结论：本计划已把首批 Stop 门禁 Hook 接入拆成五个顺序最小任务，每个任务具备唯一文件位置、前置依赖、验收命令、cwd、预期退出码、输出摘要、回滚编号与停止条件，独立执行者无需重新做设计决策即可按顺序开工。
- 范围自洽：只覆盖首批两条 Stop 入口的接入规格、作用域取舍、备份同步、回滚与验证，不包含任何实施写入、不修改既有 skill 与脚本、不触碰 Git 历史；第二期（后续周期）只写边界与规格口径，不落实现。
- 风险闭环：自动同步风险由备份前置与先删声明再恢复的顺序控制；跨项目污染由 `cwd` 归属守卫与跨项目真实会话验证控制；刷屏由标准输出恒空与标准错误 1600 字节上限控制；全量基线过大由只读实测数据 F01 至 F04 证明只能 `--diff-only`。
- 校验口径：本计划落盘后按 `TASK-05` 验收表中的命令运行 `implementation_cycle` 文档校验、`check_punctuation.py --lang zh` 与 `check_plan_readiness.py --explain`，实际命令与退出码记录在交付说明；测试主文档、真实会话与用户级配置写入属后续任务，本计划不代称其已完成。
