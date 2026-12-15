---
schema_version: 1
doc_id: SKILL-HOOK-AUDIT-002
doc_type: work_report
source_ids: [SKILL-HOOK-AUDIT-001, SKILL-HOOK-AUDIT-002]
status: confirmed
version: 1
current_slice: SLICE-01
updated_at: 2026-12-15 21:28
template_version: v1
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 33 个 skill 脚本入口盘点与 Hook 可装载分档（SKILL-HOOK-AUDIT-002）

结论：瘦身后仓库共 33 个 skill，其中 25 个含脚本（448 个脚本文件、153 个 .py），具备入口形态的脚本 94 个，能被 Hook 直接驱动的只有 A 档 7 个、补齐参数来源后可装载的 B 档 10 个、不具备装载条件的 C 档 16 个；影响：Hook 化率从瘦身前 5.7% 提高到 A 档 7/33 的 21.2%，但真正开箱即用的仍是带 --diff-only 的 4 个扫描门禁；范围：仓库根一层含 SKILL.md 的 33 个 skill 目录、其下 448 个脚本的静态扫描、28 条只读入口的真实耗时实测与三档分档；非范围：审计阶段不改造任何 skill、不新增 Hook 声明、不修改 hooks.json、不执行任何 Git 写历史动作（审计后的授权处置见第十三节）；变化：本轮为瘦身后重新盘点，新增本盘点文档，旧盘点 SKILL-HOOK-AUDIT-001 已由他人清理不在工作树；完成标准：33 个 skill 全量入册、94 个入口静态分类、28 条入口实测命令与退出码可复现、文档通过 validate_engineering_docs 与 check_punctuation 校验；术语说明：A 档指只读且参数可由 --root 或命令行常量决定并实测不超过十秒的入口档位，B 档指只读但参数依赖运行时上下文或输出超量的入口档位，C 档指需网络凭据、必然写文件、属 AI 判断类或无脚本入口的档位；验证状态：扫描、实测与文档校验均已有真实命令与返回码；审计后经用户授权完成字典刷新与项目状态归档，处置记录见第十三节。

## 文档信息

| 项 | 值 |
| --- | --- |
| 文档 ID | SKILL-HOOK-AUDIT-002 |
| 文档性质 | 现状盘点清单（非需求、非实施计划、非测试报告） |
| 来源请求 | 我们更新了 skills，缩减了很多，重新分析。 |
| 前序文档 | SKILL-HOOK-AUDIT-001（瘦身前 175 skill 盘点，commit 5bd97969 入库、14c1f95e 删除） |
| 基线提交 | 4e99d8db（分支 main） |
| 盘点时间 | 2026-12-15 21:28 +0800 |
| 执行环境 | Windows 10 19045 / git-bash 5.3.9 / CPython 3.14.6 |
| 工作树状态 | 审计时为 2 项既有改动（PROJECT_CURRENT.md、PROJECT_HISTORY.md，来自上一会话同一归档动作）；审计后按用户授权完成归档并随盘点文档提交，见第十三节 |
| 状态 | 审计阶段完成扫描、实测与文档校验；后续处置与提交记录见第十三节 |

图片资产决策：N/A，原因：本盘点只记录文本与命令证据且未引用位图，证据：正文没有 Markdown 图片语法

**范围外**：审计阶段不改造任何 skill、不新增 Hook 声明、不修改 hooks.json、不提交；审计后的授权处置见第十三节。

## 一、结论

### 1.1 规模

| 指标 | 实测值 | 说明 |
| --- | --- | --- |
| skill 总数 | **33** | 根下一层目录含 SKILL.md |
| 其中本地 skill | 33 | hub 型 0 个，嵌套型 0 个 |
| **含脚本的 skill** | **25** | 占 75.8%；其余 8 个只有 SKILL.md 与参考文档 |
| 脚本文件总数 | **448** | 含 .py .sh .ps1 .js .mjs .ts |
| 其中 .py | **153** | 34.2% |
| 具备入口形态的脚本（argparse 或 __main__） | **94** | 静态只读 44、含写入线索 50（含 2 处误报，复核后约 48） |
| 含脚本但无入口的 skill | 3 | gdrive-junction-mount 1 个 ps1、ssh-server-ops-rules 2 个 sh/js、windows-encoding-rules 1 个 ps1 |
| 完全无脚本的 skill | 8 | artifact-storage-rules、bug-rules、docx、goal-blocker-self-resolution-rules、pdf、rea、requirement-rules、wecom-unified |

### 1.2 三档分布

| 档位 | 数量 | 含义 |
| --- | --- | --- |
| **A 档：可直接装载** | **7** | 只读、参数可由 --root {repo_root} 或纯命令行常量决定、实测不超过 10 秒、stdout 不超过 1KB、退出码即结论 |
| **B 档：改造后可装** | **10** | 有入口且只读，但参数依赖运行时上下文（变更集、具体文件、知识库根、项目形态），或输出体量过大 |
| **C 档：不具备装载条件** | **16** | 无入口、需网络/凭据/浏览器/办公套件、必然写文件、或属 AI 判断类 |

### 1.3 三个最有价值的量化发现

1. **瘦身砍掉 81% 的 skill，但脚本只减少 15%**：skill 从 175 降到 33，脚本从 530 降到 448。原因是保留的 frontend-design 一家就带了 318 个脚本（占 448 的 71.0%），入口 31 个（占 94 的 33.0%）。分档不能看 skill 数量，要看入口的只读性与参数自治性。

2. **--diff-only 仍是 Hook 场景的关键开关，耗时差 18-48 倍**：

| 入口 | 全量模式 | --diff-only 模式 |
| --- | --- | --- |
| code-conventions-rules/scripts/check_function_header.py | 1.256s / 9015B / rc=1 | **0.133s / 61B / rc=0** |
| code-conventions-rules/scripts/check_hardcode_constants.py | 4.856s / 353515B / rc=1 | **0.269s / 49B / rc=0** |
| knowledge-flow/scripts/check_credential_placement.py | 6.152s / 66B / rc=0 | **0.129s / 63B / rc=0** |
| test-strategy-rules/scripts/scan_test_pollution.py | 3.412s / 10550B / rc=0 | 3.013s / 60B / rc=0 |

   全量模式下的两条门禁基线未清零（HEADER 82 处 INVALID + 699 处 MISSING；HARDCODE 934 处违例），装进 Hook 会每轮常态红灯，且 353KB 的 stdout 会直接污染模型上下文。

3. **Hook 处理器配额 64 个当前只用 1 个**：现役处理器仍是 SessionStart → hook-framework:bootstrap-sync（timeout 5）。A 档 7 个入口中，除 bootstrap_sync 外最快的只有 0.048s、最慢 3.013s，集中挂聚合 Hook 仍有风险，需按入口拆分。

## 二、盘点口径与方法

### 2.1 判定规则（可复现）

| 项 | 规则 |
| --- | --- |
| skill 识别 | 仓库根下一层目录内存在 SKILL.md；目录名以 __skillhub 结尾归为 hub，其余为 local |
| 脚本扩展名 | .py .sh .ps1 .js .mjs .ts（大小写不敏感） |
| 排除目录 | __pycache__、.git、node_modules、.codegraph |
| 入口判定 | 脚本内含 argparse 或 __main__ |
| 只读/写险判定 | 静态检索写入线索：open(...w/a/wb/ab)、write_text/write_bytes、json.dump、shutil.*、os.replace/remove/unlink/rename、--apply/--write/--fix/--force/--in-place、mkdir |
| 误报复核 | 命中行人工复读确认真实语义，本轮复核出 2 处误报（见 2.3） |

### 2.2 实测方法

- 解释器：C:/Python314/python.exe -B（禁止生成 __pycache__）；编码：PYTHONIOENCODING=utf-8；工作目录：仓库根。
- 每条入口连续执行 3 次，取最短耗时（min）；同时记录退出码 rc、stdout 字节数、stdout 行数与首行结论。
- 只实测静态确认只读的入口与入口的只读参数组合；含写入副作用的脚本一律不跑。

### 2.3 2 处静态误报

| skill | 脚本 | 命中线索 | 复核结论 |
| --- | --- | --- | --- |
| test-strategy-rules | scripts/scan_test_pollution.py | --fix | 实为内部调用 rg --fixed-strings，脚本无 --fix 参数 |
| code-change-finalization-gate-rules | scripts/check_review_evidence.py | shutil. | 实为 shutil.which("bash") 探测解释器，不写文件 |

## 三、Hook 运行时约束（分档判据的来源）

| 约束 | 内容 | 对分档的影响 |
| --- | --- | --- |
| 超时预算 | 1-10 秒，现役处理器 timeout 5 | 超过 3 秒的入口不进 A 档 |
| 可见上下文 | 只有 cwd、MINIMAX_PROJECT_DIR、CLAUDE_PROJECT_DIR、MINIMAX_HOOKS_DIR、MINIMAX_HOOKS_DATA | 参数必须能由 --root {repo_root} 或命令行常量决定 |
| 结论通道 | 退出码是唯一结论 | 无参空转 rc=0 的入口不可直接装（会把未检查误报为通过） |
| stdout | 注入模型上下文，自举处理器必须为空 | 输出超过 1KB 的入口需裁剪或改写 |
| 处理器配额 | 上限 64，当前 1 个（SessionStart → hook-framework:bootstrap-sync，timeout 5） | 瓶颈不在配额，在入口只读性与参数自治性 |

## 四、实测耗时总表（28 条入口，真实执行）

| ID | 入口与参数 | rc | 最短耗时（秒） | stdout（字节） | 实测结论 |
| --- | --- | --- | --- | --- | --- |
| N01 | code-conventions-rules/scripts/check_function_header.py --root . | 1 | 1.256 | 9015 | 扫描 223 文件，PASS 1073 / INVALID 82 / MISSING 699 |
| N02 | 同 N01 --root . --diff-only | 0 | 0.133 | 61 | 扫描 0 文件，HEADER: PASS |
| N03 | code-conventions-rules/scripts/check_hardcode_constants.py --root . | 1 | 4.856 | 353515 | 扫描 1497 文件，违例 934 处 |
| N04 | 同 N03 --root . --diff-only | 0 | 0.269 | 49 | 扫描 2 文件，违例 0 处，HARDCODE: PASS |
| N05 | 同 N03 --selftest | 0 | 0.100 | 26 | [selftest] HARDCODE: PASS |
| N06 | knowledge-flow/scripts/check_credential_placement.py --root . | 0 | 6.152 | 66 | 扫描 1496 文件，疑似凭据落点 0 处 |
| N07 | 同 N06 --root . --diff-only | 0 | 0.129 | 63 | 扫描 2 文件，疑似凭据落点 0 处 |
| N08 | 同 N06 --selftest | 0 | 0.098 | 28 | [selftest] CREDENTIAL: PASS |
| N09 | knowledge-flow/scripts/check_secrets.py --root . | 1 | 0.089 | 120 | 60-Secrets 目录不存在，需传知识库根 |
| N10 | code-change-finalization-gate-rules/scripts/description_audit.py --root . | 0 | 0.099 | 204 | local=33 excluded=0 average=97，boundary strong=33 weak=0 |
| N11 | 同 N10 --selftest | 0 | 0.088 | 137 | 三组 selftest 全部 failures=0 |
| N12 | git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only | 1 | 0.650 | 377 | HEADER/CREDENTIAL/HARDCODE PASS，PLACEMENT SKIP，DICTIONARY FAIL |
| N13 | 同 N12 --selftest | 0 | 0.109 | 33 | [selftest] CODE-RULES-GATE: PASS |
| N14 | test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only | 0 | 3.013 | 60 | 扫描生产文件 0 个，命中 0 条，POLLUTION: PASS |
| N15 | 同 N14 --root . 全量 | 0 | 3.412 | 10550 | 扫描生产文件 245 个，命中 69 条（SUSPECT 1、ORPHAN 61 等） |
| N16 | context-recovery-rules/scripts/archive_project_current.py --check | 1 | 0.048 | 173 | ARCHIVE: FAIL，PROJECT_CURRENT.md 40962 字节 / 8 个日期小节，阈值 40000/3，上限 51200 |
| N17 | code-style-consistency-rules/scripts/static_owner_router.py --root . | 0 | 0.087 | 0 | 空转：0 字节输出且 rc=0 |
| N18 | delivery-rules/scripts/validate_engineering_docs.py --root . --doc doc/5-tests/<test-doc>.md --profile test | 0 | 0.225 | 2145 | JSON valid=true，status=PASS |
| N19 | delivery-rules/scripts/check_punctuation.py --lang zh 同 N18 文档 | 0 | 0.090 | 16 | punctuation: ok |
| N20 | package-structure-rules/scripts/placement_catalog.py guide | 0 | 0.122 | 33459 | 只读 JSON 目录说明，体量 33KB |
| N21 | package-structure-rules/scripts/placement_catalog.py render --all | 0 | 0.114 | 37777 | 只读目录树，体量 37KB |
| N22 | backend-rules/scripts/validate_openapi_yaml.py --swag-dir . | 1 | 0.110 | 174 | missing swag/openapi.yaml（本仓库无该文件） |
| N23 | planning-rules/scripts/check_plan_readiness.py --tier lite doc/3-实施/<plan>.md | 2 | 0.089 | 173 | PLAN READINESS: BLOCKED（tier=lite，2 条 MISS） |
| N24 | memory-rules/scripts/validate_handoff_packet.py 同一文档路径 | 1 | 0.089 | 54 | INVALID：交接包不是有效 JSON |
| N25 | knowledge-flow/scripts/audit_vault_knowledge.py --all | 0 | 7.785 | 302 | 扫描笔记 595，冲突候选组 44，网盘同步冲突副本 15，孤儿笔记 22 |
| N26 | skill-dictionary/generate_dictionary.py --check（非 skill 目录，对照组） | 1 | 0.123 | 0 | stderr 输出 DRIFT，files=[skill-dictionary/data.js] |
| N27 | ops-rules/scripts/set_repo_secret.py --dry-run | 2 | 0.100 | 0 | 缺少位置参数 repo/name，usage 报错 |
| N28 | browser-rules/scripts/browser_use_cloud_preflight.py | 2 | 0.109 | 298 | blocked_key_missing，缺 BROWSER_USE_API_KEY |

### 4.1 耗时分布解读

- 除 N01/N03/N06/N14/N15/N25 外，其余 22 条入口耗时均在 0.1 秒量级，说明 A/B 档的真实门槛是参数自治性与输出体量，不是性能。
- 超过 3 秒的 4 条：N03 全量 4.856s、N06 全量 6.152s、N14 3.013s、N25 7.785s。其中 N25 的 audit_vault_knowledge 扫的是外部知识库 595 篇笔记，不是本仓库文件，属 A 档外的只读巡检入口。
- N16 的 0.048s 是最快入口，但当前 rc=1，A 档落地的硬前置是先归档 PROJECT_CURRENT.md。

## 五、三档判据

| 档 | 硬条件 | 排除条件 |
| --- | --- | --- |
| A | 只读；参数可由 --root {repo_root} 或命令行常量决定；无网络凭据；不超过 10 秒；stdout 不超过 1KB；退出码即结论 | 参数依赖运行时上下文、输出超量、空转假绿灯 |
| B | 有只读入口，但参数依赖运行时上下文或输出体量大 | 必然写文件、需网络凭据 |
| C | 无入口、无脚本、需网络/凭据/浏览器/办公套件、必然写文件、AI 判断类 | 无 |

## 六、A 档：7 个可直接装载的 skill

| # | skill | 可用入口 | 建议命令（{repo_root} 为项目根） | 实测 |
| --- | --- | --- | --- | --- |
| 1 | code-conventions-rules | scripts/check_function_header.py | --root {repo_root} --diff-only | 0.133s / 61B / rc0（N02） |
| 2 | code-conventions-rules | scripts/check_hardcode_constants.py | --root {repo_root} --diff-only | 0.269s / 49B / rc0（N04） |
| 3 | knowledge-flow | scripts/check_credential_placement.py | --root {repo_root} --diff-only | 0.129s / 63B / rc0（N07） |
| 4 | code-change-finalization-gate-rules | scripts/description_audit.py | --root {repo_root} | 0.099s / 204B / rc0（N10） |
| 5 | git-collaboration-rules | scripts/code_rules_gate.py | --root {repo_root} --diff-only | 0.650s / 377B / rc1（N12，DICTIONARY FAIL） |
| 6 | test-strategy-rules | scripts/scan_test_pollution.py | --root {repo_root} --diff-only | 3.013s / 60B / rc0（N14） |
| 7 | context-recovery-rules | scripts/archive_project_current.py | --check | 0.048s / 173B / rc1（N16，ARCHIVE FAIL） |
| 8 | hook-framework-rules | scripts/hooks/bootstrap_sync.py | 现役 SessionStart 处理器，已在生产运行 | 未复测（见九） |

注：skill 列为 7 个 skill，入口行为 8 行（code-conventions-rules 有 2 个独立入口）。

### 6.1 落地前置条件（A 档不等于可以立刻装）

| skill | 前置条件 | 依据 |
| --- | --- | --- |
| code-conventions-rules | 必须带 --diff-only。全量基线未清零：HEADER PASS 1073 / INVALID 82 / MISSING 699；HARDCODE 934 处违例、353KB 输出 | N01 vs N02、N03 vs N04 |
| knowledge-flow | 必须带 --diff-only。全量 6.152s 已吃 61% 的 10 秒预算；check_secrets 需传知识库根，不传 rc=1 | N06 vs N07、N09 |
| code-change-finalization-gate-rules | description_audit 可在仓库根直接跑；load_review_rules 无参直跑会因审核范围未完成而报错退出；check_review_evidence 依赖审核证据输入 | N10、N11 |
| git-collaboration-rules | 聚合门禁内含 HEADER/CREDENTIAL/HARDCODE/PLACEMENT/DICTIONARY 子门禁；当前 DICTIONARY FAIL 致 rc=1，先修 skill-dictionary/data.js 漂移 | N12 |
| test-strategy-rules | A 档中最慢（3.013s）。全量模式 69 条命中（10.5KB 输出），只可用 --diff-only | N14 vs N15 |
| context-recovery-rules | 当前 rc=1：PROJECT_CURRENT.md 40962 字节 / 8 个日期小节超过阈值 40000/3，应先归档再装 | N16 |
| hook-framework-rules | 已占用唯一处理器位；新增处理器须遵守自举处理器 stdout 必须为空的硬约束；hook_loader.py 的 --apply 会改写 hooks.json，禁止自动跑 | hooks 声明 |

**这 7 个里当前 rc=0 且可直接挂的是 5 个**（去掉 DICTIONARY FAIL 的 git-collaboration-rules、ARCHIVE FAIL 的 context-recovery-rules；hook-framework-rules 已是现役不算新增）。

## 七、B 档：10 个改造后可装的 skill

| # | skill | 入口 | 阻塞点 | 改造方向 |
| --- | --- | --- | --- | --- |
| 1 | delivery-rules | validate_engineering_docs.py、check_punctuation.py | 需要 --doc 具体文档 + --profile 档位；build_report_docx.py 与 generate_git_report.py 会写文件 | 改为 --diff-only 语义，或在 MINIMAX_HOOKS_DATA 约定待校验文档清单文件 |
| 2 | planning-rules | check_plan_readiness.py | 需要计划文档路径与 --tier lite/full；对现有计划实测 rc=2 BLOCKED | 约定固定计划文件名，或按 --explain 输出裁剪 |
| 3 | memory-rules | validate_handoff_packet.py | 需要交接包 JSON 路径；sync_recent_project_sessions.py 会写文件 | 在 MINIMAX_HOOKS_DATA 侧约定固定交接包文件名 |
| 4 | backend-rules | validate_openapi_yaml.py、metersphere_client.py | validate 需 --swag-dir 且本仓库无 swag/openapi.yaml（rc=1）；metersphere_client 需网络与平台凭据 | 按项目类型条件装载，业务仓库专用 |
| 5 | code-style-consistency-rules | static_owner_router.py | 依赖 --changed 变更集；无参数时 0 字节输出且 rc=0，会把没检查误报成通过 | 无变更集时 SKIP 并给非 0 退出码，或直接接 git diff |
| 6 | package-structure-rules | placement_catalog.py | 只读子命令 guide 输出 33KB、render --all 输出 37KB，远超上下文可接受量 | 用 query --artifact 精确查询，或增加摘要模式 |
| 7 | ops-rules | validate_workflow_secrets.py、set_repo_secret.py | set_repo_secret 缺位置参数会 rc=2，且真实执行需 token 文件与网络；generate_catalog/recovery_state 写文件 | 只接 validate_workflow_secrets 的 --mapping 只读路径，并约定 mapping 文件位置 |
| 8 | testing-rules | check_testcase_echo.py | 需要 path 位置参数与 --contract | 约定文件位置后可作为只读校验 |
| 9 | frontend-rules | search.py、design_system.py | 依赖 data 知识库且 --persist 会写文件，design_system 命中 open(...w) 与 mkdir | 去掉 persist 后作为只读查询，需实测确认 |
| 10 | skill-governance-rules | env-bootstrap-check.py、ralph-stop.py | env-bootstrap-check 有 --check/--dry-run 只读路径但同含 shutil 与写文件语句，本轮未实测；ralph-stop 是 stop 事件钩子模板，写文件 | 先逐分支复核 --check 路径是否真的不落盘 |

## 八、C 档：16 个不具备装载条件的 skill

### 8.1 含脚本但入口不具备条件（8 个）

| # | skill | 脚本数 | 入口数 | 原因 |
| --- | --- | --- | --- | --- |
| 1 | frontend-design | 318 | 31 | 多数检查脚本需 --base 浏览器服务地址或目标页面；写险 7 个；入口与输出体量均不可控 |
| 2 | pptx | 15 | 9 | 依赖 python-pptx 与 LibreOffice（soffice.py），写文件与创建目录，办公套件类 |
| 3 | imagegen | 3 | 3 | 依赖图像生成服务与 --api-key，三个脚本全部写文件 |
| 4 | tapd-rules | 5 | 5 | 依赖 TAPD 平台网络与 --api-token，写排查产物 |
| 5 | browser-rules | 5 | 1 | 实测 rc=2 blocked_key_missing，缺 BROWSER_USE_API_KEY，需浏览器云服务 |
| 6 | gdrive-junction-mount | 1 | 0 | 只有 PowerShell 挂载验证脚本，无 python 入口，涉及盘符挂载副作用 |
| 7 | ssh-server-ops-rules | 2 | 0 | 只有备份脚本与推送公钥脚本（Node），需 SSH 连接与远端写操作 |
| 8 | windows-encoding-rules | 1 | 0 | 只有 PowerShell 编码初始化脚本，无入口形态 |

### 8.2 无脚本 skill（8 个）

| # | skill | 原因 |
| --- | --- | --- |
| 1 | artifact-storage-rules | 纯规则文档，无脚本目录 |
| 2 | bug-rules | 纯规则文档，无脚本目录 |
| 3 | docx | 纯文档技能，无脚本目录 |
| 4 | goal-blocker-self-resolution-rules | 纯规则文档，无脚本目录（本轮瘦身后新增） |
| 5 | pdf | 纯文档技能，无脚本目录 |
| 6 | rea | 纯参考文档技能，无脚本目录 |
| 7 | requirement-rules | 纯规则文档，无脚本目录 |
| 8 | wecom-unified | 纯规则文档，无脚本目录 |

## 九、33 个 skill 全量清单（含脚本与入口计数）

| # | skill | 脚本数 | 入口数 | 写险数 | 档位 |
| --- | --- | --- | --- | --- | --- |
| 1 | frontend-design | 318 | 31 | 7 | C |
| 2 | pptx | 15 | 9 | 7 | C |
| 3 | knowledge-flow | 8 | 6 | 4 | A |
| 4 | skill-governance-rules | 7 | 5 | 5 | B |
| 5 | tapd-rules | 5 | 5 | 4 | C |
| 6 | code-change-finalization-gate-rules | 15 | 4 | 3 | A |
| 7 | delivery-rules | 7 | 4 | 3 | B |
| 8 | ops-rules | 7 | 4 | 2 | B |
| 9 | test-strategy-rules | 4 | 4 | 4 | A |
| 10 | frontend-rules | 4 | 3 | 2 | B |
| 11 | imagegen | 3 | 3 | 3 | C |
| 12 | backend-rules | 4 | 2 | 0 | B |
| 13 | code-conventions-rules | 6 | 2 | 1 | A |
| 14 | git-collaboration-rules | 13 | 2 | 1 | A |
| 15 | hook-framework-rules | 14 | 2 | 1 | A |
| 16 | memory-rules | 2 | 2 | 1 | B |
| 17 | browser-rules | 5 | 1 | 0 | C |
| 18 | code-style-consistency-rules | 1 | 1 | 0 | B |
| 19 | context-recovery-rules | 2 | 1 | 1 | A |
| 20 | package-structure-rules | 1 | 1 | 1 | B |
| 21 | planning-rules | 1 | 1 | 0 | B |
| 22 | testing-rules | 2 | 1 | 0 | B |
| 23 | gdrive-junction-mount | 1 | 0 | 0 | C |
| 24 | ssh-server-ops-rules | 2 | 0 | 0 | C |
| 25 | windows-encoding-rules | 1 | 0 | 0 | C |
| 26 | artifact-storage-rules | 0 | 0 | 0 | C |
| 27 | bug-rules | 0 | 0 | 0 | C |
| 28 | docx | 0 | 0 | 0 | C |
| 29 | goal-blocker-self-resolution-rules | 0 | 0 | 0 | C |
| 30 | pdf | 0 | 0 | 0 | C |
| 31 | rea | 0 | 0 | 0 | C |
| 32 | requirement-rules | 0 | 0 | 0 | C |
| 33 | wecom-unified | 0 | 0 | 0 | C |

合计校验：脚本 448，入口 94，写险 50，只读 44；A 7 + B 10 + C 16 = 33。

## 十、审计时基线红灯（4 处，如实记录）

| # | 现象 | 证据 | 影响 |
| --- | --- | --- | --- |
| R1 | skill-dictionary 字典漂移 | N26：generate_dictionary.py --check rc=1，stderr DRIFT，files=[skill-dictionary/data.js]；N12：code_rules_gate --diff-only 因此 DICTIONARY FAIL rc=1 | 提交前聚合门禁会阻断，且 git-collaboration-rules 无法进 A 档可用态 |
| R2 | PROJECT_CURRENT.md 超阈值 | N16：archive_project_current.py --check rc=1，40962 字节 / 8 个日期小节，阈值 40000/3，上限 51200，应归档 5 个 | context-recovery-rules 无法进 A 档可用态 |
| R3 | check_function_header 全量基线未清零 | N01：rc=1，PASS 1073 / INVALID 82 / MISSING 699 | 只能带 --diff-only 使用 |
| R4 | check_hardcode_constants 全量基线未清零 | N03：rc=1，1497 文件 934 处违例，353KB 输出 | 只能带 --diff-only 使用 |

另：test-strategy-rules/scripts/scan_test_pollution.py --root . 全量虽 rc=0，但命中 69 条（SUSPECT 1、ORPHAN 61 等），只可带 --diff-only 使用。

截至审计结束，R1、R2 为当前红灯；审计后经用户授权已分别处置（见第十三节）。R3、R4 仍为开放基线，未在本次处置范围内。

## 十一、未实测与风险声明

### 11.1 只做静态分档、未实测的入口

- 所有含写入线索且未提供只读开关的脚本（如 cleanup_pycache.py、apply_skill_descriptions.py、install_precommit_hook.py、hook_loader.py、_apply_motion_language.py）本轮不执行。
- code-change-finalization-gate-rules 的 load_review_rules.py 无参直跑实测输出「错误：审核范围收集未完成，无法加载 OCR 规则。」，未进一步构造审核上下文。
- 网络类入口（tapd-client、metersphere_client、imagegen、browser preflight）只读参数路径不跑，避免触达外部平台。

### 11.2 明确的禁用清单（本轮与后续都不得盲跑）

- test-strategy-rules/scripts/cleanup_pycache.py（删除 __pycache__）
- context-recovery-rules/scripts/archive_project_current.py --apply（改写 PROJECT_CURRENT.md 与 PROJECT_HISTORY.md）
- hook-framework-rules/scripts/hook_loader.py --apply（改写 hooks.json）
- delivery-rules/scripts/check_punctuation.py --fix（原地改文件）
- skill-governance-rules/scripts/env-bootstrap-check.py --fix 与 apply_skill_descriptions.py --apply
- frontend-design/scripts/_apply_motion_language.py --apply

### 11.3 未复测的 A 档入口

hook-framework-rules/scripts/hooks/bootstrap_sync.py 是唯一现役 Hook 处理器，运行会同步 hooks.json，属写入行为，本轮只读盘点不执行它。它进 A 档的依据是已在生产运行这一事实证据。

### 11.4 与 SKILL-HOOK-AUDIT-001 的对比

| 指标 | 001（瘦身前） | 002（瘦身后） | 变化 |
| --- | --- | --- | --- |
| skill 总数 | 175 | 33 | -81.1% |
| 含脚本 skill | 64 | 25 | -60.9% |
| 脚本文件 | 530 | 448 | -15.5% |
| 其中 .py | 218 | 153 | -29.8% |
| 入口数 | 142 | 94 | -33.8% |
| 只读 / 写险 | 67 / 75 | 44 / 50 | 写险均约一半 |
| A 档 | 10 | 7 | -3 |
| B 档 | 13 | 10 | -3 |
| C 档 | 41 | 16 | -25 |

## 完成标准

本盘点达到以下条件即完成：33 个 skill 全部入册且合计校验一致（448 脚本 / 94 入口 / A 7 + B 10 + C 16）；每条实测记录带命令、退出码、最短耗时与 stdout 字节数；4 处基线红灯有证据；文档通过 validate_engineering_docs.py --profile test 与 check_punctuation.py --lang zh；审计阶段未执行 Git 写历史动作，工作树停在未提交状态；审计后的授权处置见第十三节。

## 十二、遗留项

| ID | 事项 | 依据 | 建议下一步 |
| --- | --- | --- | --- |
| F1 | skill-dictionary 字典已刷新，但 repo_root 仍写入本机绝对路径 | R1（N26、N12） | 审计后已处置并复核 PASS，残留跨路径漂移风险，见第十三节 |
| F2 | PROJECT_CURRENT.md 超阈值已归档 | R2（N16） | 审计后已执行归档并复核 PASS，见第十三节 |
| F3 | static_owner_router 无参空转 rc=0 且 0 字节输出 | N17 | 空转应与通过区分，否则接入 Hook 会产生假绿灯 |
| F4 | placement_catalog 只读输出 33-37KB | N20、N21 | 增加摘要查询模式后再进 B 档落地 |
| F5 | deploy 前未做真实 Hook 装载验证 | 本轮只盘点不新增声明 | 真要新增 Hook 时先读 hook-framework-rules 的 spec 再改 hooks.json |

## 十三、审计后续处置（2026-12-15）

用户经问卷确认本轮处置范围为「修字典漂移、归档 PROJECT_CURRENT.md、提交盘点文档，不接 Hook」；以下处置均在该授权内执行，未新增或修改任何 Hook 声明与 hooks.json。

### 13.1 R1 字典漂移处置

- 刷新命令：`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B skill-dictionary/generate_dictionary.py`，退出码 0。
- 复核命令：`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B skill-dictionary/generate_dictionary.py --check`，输出 `check: PASS`、`implemented_total: 12`、`planned_missing: 55`、`seed_total: 21`，退出码 0。
- 差异范围：`skill-dictionary/data.js` 仅 `generated_at` 与 `repo_root` 两行变化，`字典.md` 仅「生成时间」一行变化；技能条目与统计内容无变化。
- 残留风险：生成器将 `str(ROOT)` 写入 `repo_root` 且 `--check` 只忽略时间戳，换机器或换挂载路径后 `--check` 会再次报漂移；本轮不改生成器脚本（改动会触发整文件函数头门禁），已登记为 F1 的后续项。

### 13.2 R2 项目状态归档处置

- 执行命令：`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B context-recovery-rules/scripts/archive_project_current.py --apply`，输出 `ARCHIVE_APPLIED: 迁出 5 个日期小节；PROJECT_CURRENT 40962 → 10275 字节；PROJECT_HISTORY 档案区保留 20 条，丢弃最旧 5 条`，退出码 0。十一节 11.2 将该脚本 `--apply` 列为禁用盲跑项，本次执行来自用户当轮显式选择，不属于盲跑。
- 复核命令：`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B context-recovery-rules/scripts/archive_project_current.py --check`，输出 `ARCHIVE: PASS（10275 字节 / 3 个日期小节，未超阈值）`，退出码 0。
- 文件变化：`PROJECT_CURRENT.md` 由 40962 字节降至 10275 字节；`PROJECT_HISTORY.md` 置顶迁入 5 条日期小节并保留最近 20 条。审计开始时工作树已有的 2 条归档差异属于同一归档动作，最终以本次 `--apply` 结果为准。

### 13.3 未处置项

- R3（check_function_header 全量基线）与 R4（check_hardcode_constants 全量基线）不在本轮授权范围，维持只带 `--diff-only` 使用的口径。
- F3、F4、F5 维持开放，未做任何 Hook 声明或 hooks.json 改动。

## 附：可复现命令

```bash
# 盘点扫描（脚本落在 D:/tmp，收口后清理）
cd '/d/谷歌云盘/luode-skills'
PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/hook_audit_scan.py > D:/tmp/hook_audit_scan2.json
PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/hook_audit_re2.py

# 28 条入口实测（3 次取 min）
PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/hook_audit_run3.py > D:/tmp/hook_audit_run3.log 2>&1

# 文档校验
PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B delivery-rules/scripts/validate_engineering_docs.py --root . --doc <本文件> --profile test
PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B delivery-rules/scripts/check_punctuation.py --lang zh <本文件>
```
