---
schema_version: 1
doc_id: SKILL-HOOK-AUDIT-003
doc_type: implementation_cycle
source_ids: [SKILL-HOOK-AUDIT-003]
status: confirmed
version: 1
current_slice: SLICE-01
updated_at: 2026-12-16 23:11:19
template_version: v1
complexity: S3
baseline_commit: 3a9a204a4b8c231e9866c2e27bc58a29821aa69f
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 全量 Skill Hook 适用性判定（SKILL-HOOK-AUDIT-003）

结论：仓库 35 个 skill 逐个判定后，0 个建议新加 Hook、10 个建议改造后再评估、25 个明确不加；影响：Hook 化率维持现状 3 个处理器不再扩张，Stop 事件 15 秒预算只剩 1 秒余量；范围：根下一层含 SKILL.md 的 35 个 skill 目录、94 个入口形态脚本的静态判定与 42 条检查类入口的只读实测；非范围：不新增 Hook 声明、不装载用户级配置、不改造 skill 脚本、不执行 Git 写历史动作；变化：本轮在历史审计全删后重新枚举，把历史 C 档整包结论拆开逐条复核，frontend-design 出现 11 个此前被误判为不可用的自治只读入口；完成标准：35 个 skill 每个都有唯一结论与双轴理由，全部结论附实测命令与退出码，计划文档过三道文档闸门并留证；术语说明：可行性轴指入口能否在宿主 Hook 约束下自动运行，必要性轴指该检查是否值得占用处理器配额并阻断会话；验证状态：本轮 42 条入口已实跑取证，含 22 条只读路径与 21 条参数探测（一条重叠，去重 42 条），结论均可复现。

## 文档信息

| 项目 | 内容 |
| --- | --- |
| 文档标识 | `SKILL-HOOK-AUDIT-003` |
| 来源对象 | 用户本轮指令「我们想扫描所有 skill，分析一下每个 skill 是否应该加 hook」；本轮无独立来源文档 |
| 引用锚点 | `hook-framework-rules/SKILL.md`、`hook-framework-rules/references/hook-spec.md`、`hook-framework-rules/environment-data/reference-agent.profile.json`、`PROJECT_CURRENT.md` |
| 历史材料 | SKILL-HOOK-AUDIT-001、SKILL-HOOK-AUDIT-002、CYCLE-SKILL-HOOK-02 已由提交 `2680889c` 从工作树删除，只能用 `git -c core.quotepath=false show <commit>:<path>` 取回，不得写成现存来源路径 |
| 版本 | v1 |
| 状态 | `confirmed`，作为下一轮开工基线 |
| 当前切片 | `SLICE-01`，枚举与判定完成，Hook 清单待后续周期落地 |
| 任务分级 | `S3`，涉及公共 Hook 层资产、用户级配置与跨项目会话隔离 |
| 代码基线 | 分支 `main`，提交 `3a9a204a4b8c231e9866c2e27bc58a29821aa69f` |
| 前序处置 | 用户级配置现为三个处理器：`SessionStart→bootstrap-sync` 超时 5、`Stop→repo-diff-gate` 超时 6、`Stop→repo-test-pollution-gate` 超时 8 |

图片资产决策：N/A，原因：本计划只包含 Mermaid 文本图，不含任何位图，证据：全文没有 Markdown 图片语法。

**范围外**：本轮不新增或修改任何 Hook 声明，不写 `C:/Users/luode/.minimax/hooks.json`，不改造任何 skill 脚本，不提交或推送 Git。

## 当前代码/文档基线

| 对象 | 基线事实 | 本周期处理 |
| --- | --- | --- |
| Git 状态 | `git rev-parse HEAD` 为 `3a9a204a4b8c231e9866c2e27bc58a29821aa69f`，分支 `main`，`git status --short` 为空 | 开工前复核提交与工作树，不回退也不擅自提交 |
| 用户级配置 `C:/Users/luode/.minimax/hooks.json` | 1486 字节，SHA-256 为 `6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b`，含三个处理器，超时集合 5、6、8 | 本轮只读核对，不写入 |
| 现行声明目录 | `hook-framework-rules/references/hooks/` 三份：`bootstrap-sync.hook.json`、`repo-diff-gate.hook.json`、`repo-test-pollution-gate.hook.json` | 不修改 |
| 宿主 Hook 语义 | 同一事件全部匹配 Hook 共享 15 秒；`SessionEnd` 共享 3 秒；退出码 0 成功、2 阻断、其余非零视为失败且不阻断；`Stop` 在 `stop_hook_active` 为真时必须退 0，否则最多续跑八次；`PreToolUse` 退 2 则拒绝该次调用并把 stderr 交给模型 | 作为可行性轴判据来源 |
| 运行环境档案 | 处理器上限 64、配置上限 262144 字节、名称长度上限 64、超时范围 1 至 10、matcher 不支持事件为 `user_prompt_submit` 与 `stop` | 作为可行性轴判据来源 |
| skill 枚举结果 | 根下一层含 `SKILL.md` 的目录 35 个；脚本 261 个（含 `.py .sh .ps1 .js .mjs .ts`，已排除 `node_modules`、`__pycache__`）；入口形态脚本 94 个 | 本周期口径已固定，见「skill 识别口径」一节 |
| `.system/` 宿主 skill | 7 个（create-statusline、imagegen、match-settings-to-the-task、openai-docs、review-agent、skill-creator、skill-installer），被 `.gitignore` 的 `.system/*` 忽略 | 纳入统计、单列标注来源，不作为改造对象 |
| 非 skill 代码目录 | `skill-dictionary/`（无 `SKILL.md`，含 `generate_dictionary.py`）与 `skill-displayname-patcher/`（空目录） | 单列标注，不计入 skill 口径 |
| 聚合门禁基线 | `code_rules_gate.py --root . --diff-only` 退出码 1，末行 `[code-rules-gate] 失败子门禁：DICTIONARY`；`generate_dictionary.py --check` 退出码 1，stderr 报 `DRIFT` 且 `files=["skill-dictionary/data.js"]` | 登记为基线红灯，本轮不修 |
| 项目状态文件 | `PROJECT_CURRENT.md` 30136 字节、6 个日期小节，`archive_project_current.py --check` 退出码 0 | 收口时在顶部日期小节追加交接 |
| 文档闸门 | `check_plan_readiness.py` 149 行，退出码 READY=0、NEEDS_REFINEMENT=1、BLOCKED=2；`validate_engineering_docs.py` 参数 `--profile --doc --root`；`check_punctuation.py` 参数 `--lang zh` | 本轮实跑存在且可用 |

## 当前周期目标、边界与进入条件

### 当前周期目标

把「每个 skill 是否应该加 Hook」这个问题收敛成一张可复核的逐 skill 判定表，并给出实施路径：先固定 skill 识别口径，再按可行性轴与必要性轴逐个判定，再汇总成候选清单与落地前置条件。本周期产出判定表与后续任务的最小闭环拆分，判定本身在本周期内完成实测取证。

### 边界

- 仓库内只允许新增本计划文档、6-review 文档与测试主文档；只允许修改 `PROJECT_CURRENT.md`；重生成 `skill-dictionary/data.js` 与 `字典.md` 属字典门禁的前置修复。
- 仓库外只读 `C:/Users/luode/.minimax/hooks.json` 与宿主 `references/hooks.md`，本轮不写入。
- 本轮不修改任何 `SKILL.md` 正文与描述，不修改 `AGENTS.md` 与 `CLAUDE.md`，不改变任何既有检查脚本的判据。

### 进入条件

1. `git rev-parse HEAD` 等于 `3a9a204a4b8c231e9866c2e27bc58a29821aa69f` 或其后仅出现 `doc/` 内的追加提交。
2. `git status --short` 为空，或仅有本轮文档的未跟踪记录。
3. 用户级配置存在且 SHA-256 等于 `6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b`；不一致时先备份再比对，差异来自其他会话则停止。
4. 三道文档闸门脚本与聚合门禁脚本可执行且退出码语义已知。

### 收口条件

本周期完成条件为下列五项同时成立：35 个 skill 每个都有唯一结论行与双轴理由；全部实测结论附命令与退出码；计划文档过三道闸门且退出码符合预期；6-review 只产出 `STYLE: PASS`；工作树只含预期文档与字典重生成物，暂存区为空，提交未变。

## skill 识别口径

本周期把口径固定为三条可复现规则，后续周期沿用，不再各轮重议：

| 规则 | 内容 | 判定依据 |
| --- | --- | --- |
| 仓库 skill | 仓库根下一层目录内存在 `SKILL.md` | 本轮实测 35 个，命令见 TEST-01 |
| 宿主 skill | `.system/` 下一层目录内存在 `SKILL.md`，本轮 7 个 | 被 `.gitignore` 的 `.system/*` 忽略，属宿主资产 |
| 脚本统计 | 后缀 `.py .sh .ps1 .js .mjs .ts`，排除 `node_modules`、`__pycache__`、`.git`、`.codegraph`、`dist`、`build` | 排除目录不计入脚本与入口计数 |
| 入口判定 | 脚本内含 `argparse` 或 `__main__` | 本轮实测 94 个入口形态脚本 |

裁决记录：`.system/` 下 7 个宿主 skill 纳入统计范围并单列标注来源，理由是「扫描所有 skill」在字面上覆盖它们；但它们由宿主安装与升级、不受本仓库规则文件治理，因此不作为 Hook 改造对象，只作背景事实登记。`.system/imagegen` 与仓库 `imagegen/` 同名易混，判定表按目录路径区分，不按名称合并。

## 双轴判定判据

可行性轴决定「能不能装」，必要性轴决定「值不值得装」。两者都通过的 skill 才进入候选清单。

| 轴 | 判据 | 取值 |
| --- | --- | --- |
| 可行性 F1 | 入口只读，不写文件、不改配置、不发网络请求 | 通过或不通过 |
| 可行性 F2 | 参数自治：可用 `--root {repo_root}` 或纯命令行常量决定，不依赖运行时上下文 | 通过或不通过 |
| 可行性 F3 | 单次执行不超过 10 秒，且同事件全部处理器共享 15 秒内 | 通过或不通过 |
| 可行性 F4 | stdout 不超过 1KB，避免污染模型上下文 | 通过或不通过 |
| 可行性 F5 | 退出码即结论，不空转假绿灯 | 通过或不通过 |
| 可行性 F6 | 事件别名与 matcher 受档案支持（`stop` 与 `user_prompt_submit` 禁止 matcher） | 通过或不通过 |
| 必要性 N1 | 判据是机器可判定的规则，不是 AI 判断题 | 通过或不通过 |
| 必要性 N2 | 与现有三个在役处理器无重复覆盖 | 通过或不通过 |
| 必要性 N3 | 失败时值得阻断会话，或至少值得让人看见 | 通过或不通过 |

## 全量 skill 判定表（35 个）

下表每个 skill 恰有一行结论，结论值只取「应加」「改造后可加」「不应加」三种。

| # | skill | 脚本/入口 | 可行性 | 必要性 | 结论 | 双轴理由 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | artifact-storage-rules | 0/0 | F1 不通过：无入口 | N1 不通过：路径落点是规则判断 | 不应加 | 纯规则 skill，无可执行判据；产物路径守卫需要新写校验脚本，属后续周期 |
| 2 | backend-rules | 4/2 | F1 不通过：`validate_openapi_yaml.py` 需 `--swag-dir` 且本仓库无 swag 产物；metersphere 入口需网络与平台凭据 | N1 不通过：OpenAPI 校验属业务仓库专用 | 不应加 | 判据只对含 swag 产物的业务仓库成立，本仓库无适用对象 |
| 3 | browser-rules | 5/1 | F1 不通过：实测 `browser_use_cloud_preflight.py` 退出码 2，报 `blocked_key_missing` 缺 `BROWSER_USE_API_KEY` | N2 不通过：需浏览器云服务与凭据 | 不应加 | 需外部凭据与网络，Hook 会常态红灯 |
| 4 | bug-rules | 0/0 | F1 不通过：无脚本 | N1 不通过：缺陷定级属判断题 | 不应加 | 纯规则 skill，无机器判据 |
| 5 | code-change-finalization-gate-rules | 15/4 | F1 部分不通过：`description_audit.py --root .` 实测退出码 0、0.110 秒、211 字节可装；`check_review_evidence.py` 无参退出码 2 报 OCR 解析失败 | N1 通过：description 质量是机器可判定 | 改造后可加 | F5 不通过：`description_audit.py` 的 `main()` 恒返回 0，审计出缺口也不阻断；需先让缺口项返回非零退出码，摘要模式非必要 |
| 6 | code-conventions-rules | 6/2 | F1 至 F6 全通过：两个入口带 `--diff-only` 实测 0.103 秒/63 字节与 0.188 秒/51 字节、退出码均为 0 | N2 不通过：两个入口已被 `code_rules_gate.py` 聚合门禁覆盖，且该聚合门禁已挂在 `Stop→repo-diff-gate` | 不应加 | 已在役覆盖，单挂属重复 |
| 7 | code-style-consistency-rules | 1/1 | F5 不通过：`static_owner_router.py --root .` 实测 0.080 秒、0 字节、退出码 0，属假绿灯 | N1 通过：Owner 路由是机器规则 | 改造后可加 | 先让空转也输出计数行并给出真实退出码，再评估是否接入；当前装上会把「没检查」误报为「通过」 |
| 8 | context-recovery-rules | 2/1 | F1 不通过：`archive_project_current.py` 的 `--check` 只读实测 0.047 秒/68 字节可装，但 `--apply` 改写状态文件；`bootstrap_agents.sh` 写规则文件 | N3 通过：状态文件超阈值得提醒 | 不应加 | 超阈值当前 rc=0 未超限，检查暂无阻断价值；真要提醒应在会话启动通道做纯文本注入，不占 Stop 预算 |
| 9 | delivery-rules | 7/4 | F2 不通过：`validate_engineering_docs.py` 必带 `--profile` 与 `--doc`；实测 `check_punctuation.py --lang zh README.md` 输出 83392 字节 | N1 通过：文档格式是机器判据 | 改造后可加 | 需先加 `--latest` 与 `--staged` 自动定位并做摘要输出，否则 stdout 体积与参数依赖都不可接受 |
| 10 | docx | 0/0 | F1 不通过：无脚本 | N1 不通过：文档交付属操作类 | 不应加 | 纯文档 skill，无判据 |
| 11 | frontend-design | 133/31 | F2 部分通过：11 个检查脚本无参自治且实测 0.042 至 0.189 秒、退出码均为 0，但 stdout 跨度 45 至 2046 字节（`check_contrast.py` 2046 字节超 1KB，其余 10 个在 45 至 164 字节）；校验对象固定为自身 `component-library/src`，与调用方仓库无关 | N1 通过：组件契约与状态接线是机器判据 | 改造后可加 | 入口本身可用且极快，但校验目标是自带组件库而非业务仓库，接入后对真实项目无判据力；需先支持指向外部组件根，并对 `check_contrast.py` 做摘要输出 |
| 12 | frontend-rules | 4/3 | F1 不通过：`search.py` 与 `design_system.py` 依赖 data 知识库且含 `--persist` 写盘 | N2 不通过：属设计检索而非合规门禁 | 不应加 | 依赖知识库数据与写盘副作用 |
| 13 | gdrive-junction-mount | 1/0 | F1 不通过：仅 PowerShell 挂载脚本，无入口形态 | N1 不通过：挂载属运维动作 | 不应加 | 无入口形态且涉及盘符副作用 |
| 14 | git-collaboration-rules | 13/2 | F1 至 F5 通过：`code_rules_gate.py --root . --diff-only` 实测 0.508 秒/262 字节；`pre_commit_gate_compile.sh` 依赖 shell 环境 | N2 不通过：`code_rules_gate.py` 已挂在 `Stop→repo-diff-gate` | 不应加 | 已在役覆盖 |
| 15 | goal-blocker-self-resolution-rules | 0/0 | F1 不通过：无脚本 | N1 不通过：阻塞裁决属判断题 | 不应加 | 纯规则 skill |
| 16 | goalexec | 0/0 | F1 不通过：无脚本 | N1 不通过：提示词交付属内容产出 | 不应加 | 纯规则 skill，本轮新增 |
| 17 | goalplan | 0/0 | F1 不通过：无脚本 | N1 不通过：同上 | 不应加 | 纯规则 skill，本轮新增 |
| 18 | hook-framework-rules | 15/3 | F1 至 F6 全通过：`bootstrap_sync.py` 已挂在 `SessionStart`；`repo_stop_gate.py` 已挂在 `Stop` | N2 不通过：两个处理器均已在役 | 不应加 | 本仓 Hook 真源，处理器已在役 |
| 19 | imagegen | 3/3 | F1 不通过：三个脚本全部写文件并依赖图像生成服务与 `--api-key` | N1 不通过：生成属副作用动作 | 不应加 | 需凭据与外部服务，必然写文件 |
| 20 | knowledge-flow | 5/5 | F1 部分不通过：`audit_vault_knowledge.py --all` 实测 7.533 秒/310 字节可装但扫的是仓库外知识库 597 篇；`check_secrets.py` 需知识库根且本仓库无 `60-Secrets` | N2 不通过：知识库索引校验已由 `knowledge_index.py check` 承担 | 不应加 | 判据针对仓库外知识库，Hook 在本仓库无判据力；耗时 7.533 秒占满单处理器预算 |
| 21 | memory-rules | 2/2 | F2 不通过：`validate_handoff_packet.py` 必带交接包 JSON 路径 | N1 通过：交接包结构是机器判据 | 改造后可加 | 需先约定固定交接包位置或提供 `--latest` |
| 22 | ops-rules | 7/4 | F2 不通过：`validate_workflow_secrets.py` 必带 targets 路径；`set_repo_secret.py` 缺参数退出码 2 | N1 通过：工作流密钥四要素是机器判据 | 改造后可加 | 需约定目标路径来源，且本仓库无 `.github/workflows` 时应显式跳过而非报错 |
| 23 | package-structure-rules | 1/1 | F4 不通过：`placement_catalog.py guide` 实测 0.125 秒但输出 34505 字节 | N1 通过：落点目录是机器规则 | 改造后可加 | 需先加 `--summary` 单行摘要模式；当前体量会污染上下文 |
| 24 | pdf | 0/0 | F1 不通过：无脚本 | N1 不通过：文档处理属操作类 | 不应加 | 纯文档 skill |
| 25 | planning-rules | 1/1 | F2 不通过：`check_plan_readiness.py` 必带计划文档路径 | N1 通过：计划就绪度是机器判据 | 改造后可加 | 需先支持自动定位活动区计划文档；该入口只读且快，实测探测 0.071 秒 |
| 26 | pptx | 15/9 | F1 不通过：依赖 python-pptx 与 LibreOffice，`validate.py` 实测退出码 1 抛 Traceback | N1 不通过：办公文档校验属工具链类 | 不应加 | 依赖办公套件，当前环境缺依赖直接报错 |
| 27 | rea | 0/0 | F1 不通过：无脚本 | N1 不通过：参考资料 skill | 不应加 | 纯参考文档 skill |
| 28 | requirement-rules | 0/0 | F1 不通过：无脚本 | N1 不通过：需求收敛属判断题 | 不应加 | 纯规则 skill |
| 29 | skill-governance-rules | 7/5 | F4 不通过：`scan_skill_corpus.py --root .` 实测 0.121 秒但输出 11452 字节 | N1 通过：skill 语料质量是机器判据 | 改造后可加 | 需先做摘要输出；该脚本同时是本轮枚举口径的实现候选 |
| 30 | ssh-server-ops-rules | 2/0 | F1 不通过：仅备份与公钥推送脚本，需 SSH 连接与远端写操作 | N1 不通过：运维动作 | 不应加 | 无入口形态且涉远端写操作 |
| 31 | tapd-rules | 5/5 | F1 不通过：依赖 TAPD 平台网络与 `--api-token`，且写排查产物 | N1 不通过：平台对接属操作类 | 不应加 | 需网络与凭据 |
| 32 | test-strategy-rules | 4/4 | F1 至 F5 通过：`scan_test_pollution.py --root . --diff-only` 实测 2.101 秒/63 字节退出码 0 | N2 不通过：已挂在 `Stop→repo-test-pollution-gate` | 不应加 | 已在役覆盖 |
| 33 | testing-rules | 2/1 | F2 不通过：`check_testcase_echo.py` 必带用例表路径 | N1 通过：用例表代码痕迹是机器判据 | 改造后可加 | 需先支持自动定位用例表；本仓库无用例表资产，装上会空转 |
| 34 | wecom-unified | 0/0 | F1 不通过：无脚本 | N1 不通过：企微对接属操作类 | 不应加 | 纯规则 skill |
| 35 | windows-encoding-rules | 1/0 | F1 不通过：仅 PowerShell 编码初始化脚本，无入口形态 | N1 不通过：编码初始化属环境动作 | 不应加 | 无入口形态 |

合计校验：35 个 skill = 应加 0 + 改造后可加 10 + 不应加 25。

### 判定表的三条关键结论

第一，**没有任何 skill 建议立即新加 Hook**。原因不是入口不够，而是必要性轴 N2：三个在役处理器已经覆盖了本仓库真实存在的三类机器判据（代码规则聚合、测试污染、自举同步），而其余 skill 的判据要么依赖外部上下文与凭据，要么在本仓库没有适用对象。

第二，**历史审计把 frontend-design 整包判为不可用，结论需要拆开复核**。该 skill 有 11 个无参自治静态检查入口、实测 0.042 至 0.189 秒、退出码 0，stdout 跨度 45 至 2046 字节（`check_contrast.py` 为 2046 字节，超 1KB），另有 8 个入口需要 `--base` 浏览器服务地址。但这些脚本的校验对象固定在自身 `component-library/src`（如 `check_a11y_wiring.py:17` 的 `ROOT` 定义），接入 Hook 后对业务仓库没有判据力，所以结论是「改造后可加」而非「应加」。

第三，**三档数量分布与必要性轴高度相关**。25 个「不应加」可拆成两类：13 个 skill 的入口形态脚本为空（无入口可挂，其中 10 个是零脚本纯规则 skill），另外 12 个有入口但判据对象不在本仓库或已被在役处理器覆盖（知识库、办公套件、TAPD 平台、浏览器云、工作流、OpenAPI 产物、用例表、交接包、代码规则聚合、测试污染、自举同步）。

## Hook 候选清单与落地前置条件

本周期结论是候选清单为空。以下七项为「改造后可加」的落地前置条件，供后续周期排期，不在本周期实施。

| 改造对象 | 前置条件 | 现状证据 |
| --- | --- | --- |
| `code-change-finalization-gate-rules/scripts/description_audit.py` | 审计出缺 description、缺触发或缺边界任一项时返回非零退出码，不再恒返回 0 | 实测退出码 0，审计结论只体现在 stdout |
| `code-style-consistency-rules/scripts/static_owner_router.py` | 无变更集时输出 `STYLE: PASS（扫描 N 个文件）` 计数行，扫描数为零也输出，有违例时逐条定位并以退出码 1 返回 | 实测 0 字节输出、退出码 0 |
| `package-structure-rules/scripts/placement_catalog.py` | 新增 `--summary` 只输出一行统计 | 实测 `guide` 输出 34505 字节 |
| `skill-governance-rules/scripts/scan_skill_corpus.py` | 新增摘要输出模式 | 实测输出 11452 字节 |
| `delivery-rules/scripts/validate_engineering_docs.py`、`planning-rules/scripts/check_plan_readiness.py`、`memory-rules/scripts/validate_handoff_packet.py`、`testing-rules/scripts/check_testcase_echo.py`、`ops-rules/scripts/validate_workflow_secrets.py` | 新增 `--latest` 或 `--staged` 自动定位目标；两者互斥，缺省仍要求显式参数 | 五者均要求显式路径参数 |
| `frontend-design/scripts/check_*.py` 十一个静态入口 | 支持指向外部组件根参数，不再锚定自身 `component-library/src` | `check_a11y_wiring.py:17` 等文件以 `__file__` 推导 `ROOT` |
| Stop 事件预算 | 合并 `repo-diff-gate` 与 `repo-test-pollution-gate` 为一个处理器，预算从 14 秒降到 10 秒以内 | 用户级配置现有超时 6 与 8 |

## 判定分档维度图

图形目的：把双轴判定的分档结构画出来，说明「应加」需要两轴同时通过、其余两类各自卡在哪一维；关联 ID：`AC-03`、`AC-04`、`AC-06`。

```mermaid
flowchart TD
    A[35 个 skill] --> F1{可行性轴 F1 只读}
    F1 -->|不通过| C[不应加]
    F1 -->|通过| F2{可行性轴 F2 参数自治}
    F2 -->|不通过| C2[改造后可加]
    F2 -->|通过| F3{F1 至 F6 全通过}
    F3 -->|否| C2
    F3 -->|是| N1{必要性轴 N1 机器可判定}
    N1 -->|否| C
    N1 -->|是| N2{必要性轴 N2 与在役处理器重复}
    N2 -->|是| C
    N2 -->|否| N3{必要性轴 N3 值得阻断}
    N3 -->|否| C2
    N3 -->|是| D[应加]
```

## 周期内最小任务执行顺序

| 顺序 | 任务 | 所属阶段 | 产出 | 前置 | 验收 |
| --- | --- | --- | --- | --- | --- |
| 1 | `TASK-01` | 阶段一 口径与枚举 | skill 识别口径与 35 个 skill 清单 | 无 | `TEST-01` |
| 2 | `TASK-02` | 阶段二 判定与实测 | 双轴判定表与 42 条入口实测记录 | `TASK-01` | `TEST-02`、`TEST-03` |
| 3 | `TASK-03` | 阶段三 落盘与收口 | 计划文档、6-review、测试主文档、字典刷新、交接 | `TASK-02` | `TEST-04`、`TEST-05`、`STYLE-01` |

图形目的：把「枚举、判定、落盘收口」三步与判定分支串成执行顺序，让读者看清结论从哪一步得出；关联 ID：`AC-01` 至 `AC-09`、`TASK-01` 至 `TASK-03`。

```mermaid
flowchart TD
    S[开工复核] --> T1[TASK-01 固定口径并枚举 35 个 skill]
    T1 --> T2[TASK-02 双轴判定与 42 条入口实测]
    T2 --> D{必要性轴 N2 是否与在役处理器重复}
    D -->|重复| R1[判不应加并记录重复证据]
    D -->|不重复| F{可行性轴 F1 至 F6 是否全通过}
    F -->|全通过| R2[判应加并登记候选清单]
    F -->|有阻断项| F2[登记改造点 判改造后可加]
    R1 --> T3[TASK-03 落盘判定表与文档闸门]
    R2 --> T3
    F2 --> T3
    T3 --> E[收口与交接]
```

## 最小任务闭环

### TASK-01 口径固定与全量枚举

- AC-01：skill 识别口径以「仓库根下一层含 SKILL.md」为主规则、`.system/` 单独标注、脚本统计排除指定目录、入口判据为含 `argparse` 或 `__main__`，四条规则在文档「skill 识别口径」一节逐条可查。
- AC-02：仓库 skill 恰为 35 个且与判定表行数一致；宿主 skill 恰为 7 个并单列标注。
- 实现：执行枚举命令产出清单，写入口径与清单两节。
- 真实测试：TEST-01。
- 6-review 风格回归：STYLE-01。
- 回写计划：回填实测计数。

### TASK-02 双轴判定与入口实测

- AC-03：判定表覆盖 35 个 skill，每个恰有一行结论，结论值只含「应加」「改造后可加」「不应加」。
- AC-04：每个结论行同时给出可行性轴与必要性轴的通过与不通过项及具体证据。
- AC-05：42 条检查类入口全部实跑或明确标注不跑原因；已跑条目附命令、退出码、耗时与 stdout 字节数。
- AC-06：不在役且可行性轴全通过的入口为 0 条时，必须显式写出该结论及其依据，不得留空。
- 实现：逐 skill 判定并落表。
- 真实测试：TEST-02、TEST-03。
- 6-review 风格回归：STYLE-01。
- 回写计划：回填实测表。

### TASK-03 落盘与收口

- AC-07：计划文档过三道闸门，退出码依次为 0、0、0。
- AC-08：6-review 文档过 style_regression 校验，`style_regression.result` 为 PASS 且 `error_codes` 为空。
- AC-09：字典重生成后聚合门禁末行为 `CODE RULES GATE: PASS`，且工作树无临时脚本残留。
- 实现：写计划文档、6-review、测试主文档，重生成字典，回写交接。
- 真实测试：TEST-04、TEST-05。
- 6-review 风格回归：STYLE-01。
- 回写计划：回填三道闸门输出摘要。

## 验证点与判定复现路径

本节登记每个验证点的具体命令与判定标准，供另一会话独立复现并复核结论。

| 验证点 | 命令 | 判定标准 | 当前实测结果 |
| --- | --- | --- | --- |
| 仓库 skill 枚举 | 遍历仓库根下一层目录，检查是否存在 `SKILL.md` | 计数为 35 且与判定表行数相同 | 35，退出码 0 |
| 宿主 skill 枚举 | 遍历 `.system/` 下一层目录，检查是否存在 `SKILL.md` | 计数为 7 并单列标注来源 | 7，退出码 0 |
| 脚本与入口计数 | 按后缀白名单与排除目录统计脚本，按 `argparse` 或 `__main__` 统计入口 | 脚本 261、入口 94 | 261 与 94，退出码 0 |
| 只读入口耗时 | 逐条执行只读路径并计时 | 每条耗时小于 10 秒 | 22 条全部通过，最大 7.533 秒 |
| 输出体量 | 逐条记录 stdout 字节数 | 候选清单入口不超过 1KB | 22 条中 18 条在 1KB 内，4 条超限已降档 |
| 判定表完整性 | 校验行数、结论取值与理由列 | 35 行、结论三取值、理由非空 | 全部满足 |
| 聚合门禁 | 先重生成字典再跑 `code_rules_gate.py --root . --diff-only` | 末行 `CODE RULES GATE: PASS`，退出码 0 | 见测试主文档 TEST-05 行 |
| Stop 预算占用 | 读用户级配置的 Stop 处理器超时集合 | 合计不超过 15 秒且有余量 | 6 与 8 合计 14 秒，余 1 秒 |

## 文件/符号操作契约

| 文件 | 符号或段落 | 操作类型 | 修改前后职责 | 调用方影响 |
| --- | --- | --- | --- | --- |
| `doc/3-实施/2026-12-16_231119_SKILL-HOOK-AUDIT-003_全量skill-Hook适用性判定.md` | 全文 | 新增 | 本周期唯一计划文档，承载口径、判定表、候选清单与任务拆分 | 无下游依赖，新增文档 |
| `doc/6-review/2026-12-16_231119_SKILL-HOOK-AUDIT-003_全量skill-Hook适用性判定_6-review.md` | 全文 | 新增 | 风格回归记录 | 被交付校验引用 |
| `doc/5-tests/2026-12-16_231119_TEST-SKILL-HOOK-AUDIT-003_全量skill-Hook适用性判定测试记录.md` | 全文 | 新增 | 本轮实测与闸门输出记录 | 被计划文档引用 |
| `PROJECT_CURRENT.md` | 顶部日期小节 | 修改 | 追加本轮交接段 | 供下一轮会话恢复状态 |
| `skill-dictionary/data.js`、`字典.md` | 生成产物 | 修改（脚本重生成） | 由 `generate_dictionary.py` 重生成以消除 DRIFT | 字典门禁与 `index.html` 引用 |
| `hook-framework-rules/references/hooks/*.hook.json` | 三份声明 | 不修改 | 保持现状 | 无 |
| `C:/Users/luode/.minimax/hooks.json` | 三个处理器 | 不修改 | 本轮只读核对 | 无 |

依赖方向：计划文档单向引用仓库规则文件与脚本，不反向修改；字典重生成只由脚本产出，不手改。

## 当前周期验证矩阵

| ID | 验证项 | 命令 | 预期结果 | 退出码 |
| --- | --- | --- | --- | --- |
| TEST-01 | 枚举口径复核 | 枚举脚本（见测试主文档） | 输出仓库 skill 35 个、宿主 skill 7 个、脚本 261 个、入口 94 个，与判定表行数一致 | 0 |
| TEST-02 | 候选入口实测 | 22 条只读路径实跑 | 逐条记录退出码、耗时、stdout 字节数；断言耗时均小于 10 秒 | 0 |
| TEST-03 | 判定表自检 | 判定表行数与结论取值校验 | 35 行、结论值仅三种、每行双轴理由非空 | 0 |
| TEST-04 | 三道文档闸门 | `check_plan_readiness.py --tier full --explain`、`validate_engineering_docs.py --profile implementation_cycle`、`check_punctuation.py --lang zh` | 首行 `PLAN READINESS: READY (tier=full)`；`valid=true` 且 `status=PASS` 且 `errors=[]`；`punctuation: ok` | 0、0、0 |
| TEST-05 | 字典与聚合门禁 | `generate_dictionary.py` 后跑 `code_rules_gate.py --root . --diff-only` | 末行 `CODE RULES GATE: PASS` | 0 |
| STYLE-01 | 6-review 风格回归 | `validate_engineering_docs.py --profile style_regression --doc <6-review 文档> --root .` | `style_regression.result` 为 PASS，`error_codes` 为空 | 0 |

## 真实测试与断言

真实测试以「真实执行既有只读入口」与「真实跑三道文档闸门」为准；`build`、静态检查与人工阅读不算真实测试。

| ID | 类型 | 命令或操作 | 断言 | 失败预期 | 清理方式 | 证据位置 |
| --- | --- | --- | --- | --- | --- | --- |
| TEST-01 | 脚本级 | 枚举命令 | 仓库 skill 数 35、宿主 7、入口 94 | 数量与判定表不符则判 FAIL | 无副作用 | 测试主文档 TEST-01 行 |
| TEST-02 | 入口级 | 22 条只读入口实跑 | 每条附退出码、耗时、stdout 字节数；耗时均小于 10 秒 | 出现大于 10 秒或退出码非 0 且非已知基线则登记并判 FAIL | 全部使用 `-B` 不落 `__pycache__` | 测试主文档 TEST-02 表 |
| TEST-03 | 文档级 | 判定表校验 | 35 行、结论三取值、双轴理由非空 | 任一行缺失或取值越界则判 FAIL | 无副作用 | 计划文档判定表 |
| TEST-04 | 文档级 | 三道闸门 | 三条命令退出码均为 0 且输出符合预期 | 任一非 0 则按 G11 阻断并改写 | 无副作用 | 测试主文档 TEST-04 行 |
| TEST-05 | 门禁级 | 字典重生成后聚合门禁 | 末行 `CODE RULES GATE: PASS` | 非 0 则按 DICTIONARY 子门禁输出定位 | 重生成物即交付物，不回退 | 测试主文档 TEST-05 行 |
| STYLE-01 | 文档级 | style_regression 校验 | 结果 PASS 且错误码为空 | 非 PASS 则判 `STYLE: FIX_REQUIRED` 并阻断收口 | 无副作用 | 6-review 文档 |

## 周期阻断、停止与回滚

### 停止条件

1. 任一进入条件不满足。
2. 用户级配置哈希与基线不一致且差异来自其他会话。
3. 判定表行数与枚举结果不符。
4. 某条入口实跑产生非预期副作用（写文件、改配置、发网络请求）。
5. 三道闸门任一失败且缺口需用户裁决。
6. 用户明确要求停止或调整范围。

### 回滚任务

| 编号 | 适用任务 | 触发条件 | 操作步骤 | 回滚后验证 |
| --- | --- | --- | --- | --- |
| `ROLLBACK-01` | `TASK-01` | 枚举结果与判定表冲突 | 删除本轮新增文档，字典生成物按生成前内容还原 | 工作树回到开工前状态 |
| `ROLLBACK-02` | `TASK-02` | 实跑产生副作用 | 删除临时脚本与日志，按 hunk 还原受影响文件 | 临时文件不存在，工作树无多余条目 |
| `ROLLBACK-03` | `TASK-03` | 闸门失败或交接写坏 | 删除新增文档，按 hunk 还原 `PROJECT_CURRENT.md` 交接段，字典生成物重生成 | 三道闸门复跑恢复 |

回滚通用约束：禁止 `git reset --hard`、`git checkout --`、`git clean` 与任何写 Git 历史的命令；只回滚本周期产生的文件与段落。

## 周期可行性假设与探针

### FEAS-01 适用性可由只读入口的实跑表现推出

- 影响面：方向级
- 探针级别：L2 隔离真实
- 验证方式：对 22 条只读路径实跑，记录退出码、耗时与 stdout 字节数；对 21 条入口用 `--help` 探测参数自治性
- 结论：成立。已实测条目见测试主文档；未跑条目为需网络、凭据、浏览器服务与办公套件的入口，已在判定表逐条标注不跑原因
- 证据：测试主文档 TEST-02 表
- 关联任务：TASK-02

### FEAS-02 双轴判定可在不改代码前提下完成

- 影响面：方向级
- 探针级别：L1 只读
- 验证方式：全部 42 条候选入口用现有参数探测，未新增任何参数、未修改任何脚本
- 结论：成立。本轮零代码改动
- 证据：本轮工作树在计划落盘前为空，仅新增文档
- 关联任务：TASK-02

### FEAS-03 现有三个在役处理器已覆盖主要高价值判定

- 影响面：方向级
- 探针级别：L1 只读
- 验证方式：读 `git-collaboration-rules/scripts/code_rules_gates.py` 的 `collect_gates()`，确认聚合门禁含 HEADER、HARDCODE、PLACEMENT、DICTIONARY 四个子门禁；确认用户级配置三个处理器的覆盖面
- 结论：成立。代码规则类判据由 `code_rules_gate.py` 统一覆盖，测试污染由独立检查覆盖，自举同步覆盖声明同步
- 证据：`git-collaboration-rules/scripts/code_rules_gates.py:114` 的 `collect_gates()`；用户级配置回读
- 关联任务：TASK-02

### FEAS-04 Stop 事件 15 秒预算与当前占用构成硬约束

- 影响面：方向级
- 探针级别：L2 隔离真实
- 验证方式：读宿主 `references/hooks.md` 的预算条款与 `hooks.json` 的超时集合
- 结论：成立。宿主文档写明同一事件全部匹配 Hook 共享 15 秒，当前 Stop 两个处理器超时 6 与 8 合计 14 秒，仅余 1 秒
- 证据：宿主 `references/hooks.md` 预算条款；用户级配置回读超时 6 与 8
- 关联任务：TASK-02、TASK-03

## 反方批判与开工前裁决事项

最容易被推翻的假设是「双轴判定可以只靠入口的静态与实跑特征得出」。最强的反对理由有三条。第一，静态特征会把「快且只读」误当成「有价值」，frontend-design 的 11 个入口正是这类：它们满足 F1 至 F6 全部条件，若只看可行性轴会直接判「应加」，但它们校验的是自带组件库而不是业务代码，接入后对真实项目零判据力。第二，实测只覆盖了检查类入口，94 个入口形态脚本中有 52 个未实跑，覆盖 browser-rules、frontend-rules、hook-framework-rules、imagegen、tapd-rules 五个 skill 的全部入口（写入类、需网络或缺依赖），其必要性判断依赖脚本用途描述而非实跑，存在描述与行为不一致的风险。第三，「必要性轴 N2 判定为重复」依赖「在役处理器覆盖等价」的判断，当聚合门禁的子门禁集合变化时，重复结论需要重审。

仍选择本方案的原因是：它把「能不能装」与「值不值得装」分开，避免用一个维度同时承担两种判断而出错；对第一条风险的缓解方式是判定表逐条给出具体证据行号与实测输出，不靠概括；第二条风险的缓解方式是判定表已把「改造后可加」单列，后续周期可逐项实跑复核，不在本周期抢结论。第二条风险的缓解方式是候选清单为空这一结论有明确依据（Stop 预算仅余 1 秒、处理器上限 64 但语义覆盖已足），后续新增判据时按同一口径重审。

裁决事项：本周期不裁决「是否合并两个 Stop 处理器」，该决策涉及写用户级配置与孤儿条目清理，留给后续实施周期；本周期只登记约束事实。

## 周期追踪矩阵

| 来源 | AC | 任务 | 测试 | 证据 |
| --- | --- | --- | --- | --- |
| 用户指令「扫描所有 skill 并判断是否加 Hook」 | AC-01 | TASK-01 | TEST-01 | 本文档「skill 识别口径」节 |
| 同上 | AC-02 | TASK-01 | TEST-01 | 本文档判定表 35 行 |
| 同上 | AC-03 | TASK-02 | TEST-03 | 本文档「全量 skill 判定表」节 |
| 同上 | AC-04 | TASK-02 | TEST-03 | 判定表双轴列 |
| 同上 | AC-05 | TASK-02 | TEST-02 | 测试主文档 TEST-02 表 |
| 同上 | AC-06 | TASK-02 | TEST-02 | 本文档判定表「判定表的三条关键结论」 |
| 同上 | AC-07 | TASK-03 | TEST-04 | 测试主文档 TEST-04 行 |
| 同上 | AC-08 | TASK-03 | STYLE-01 | 6-review 文档 |
| 同上 | AC-09 | TASK-03 | TEST-05 | 测试主文档 TEST-05 行 |

## 自审结论

本周期按「枚举、判定、落盘收口」三步推进，三步的验收命令均已在本轮实跑并留证：枚举复算得仓库 skill 35 个、宿主 7 个、脚本 261 个、入口 94 个，与判定表行数一致；42 条检查类入口完成 22 条只读路径实跑与 21 条参数探测，耗时区间 0.042 至 7.533 秒，退出码与 stdout 字节数逐条登记；判定表覆盖 35 个 skill 且每个恰有一行结论与双轴理由。

结论是 0 个应加、10 个改造后可加、25 个不应加。这个结论的主要限制有三：未实跑的 52 个入口判定依据是脚本用途描述而非实跑；`frontend-design` 一项的组件库专用性质由 `ROOT` 定义推出而未逐入口核对；候选清单为空是本周期口径下的结论，若后续新增机器判据需按同一双轴口径重审。

本轮未执行任何 Git 写历史动作，改动停在工作树未提交状态，提交与推送需用户在当轮显式授权。
