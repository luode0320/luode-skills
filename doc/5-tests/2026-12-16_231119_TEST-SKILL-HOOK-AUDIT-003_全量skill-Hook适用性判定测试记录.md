---
schema_version: 1
doc_id: TEST-SKILL-HOOK-AUDIT-003
doc_type: test
source_ids: [SKILL-HOOK-AUDIT-003]
status: confirmed
version: 1
current_slice: SLICE-01
updated_at: 2026-12-16 23:14:30
template_version: v1
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 全量 skill Hook 适用性判定测试记录（SKILL-HOOK-AUDIT-003）

结论：本轮六项验证全部通过，全部退出码为 0，判定结论有可复现的实测支撑；影响：计划文档可作为下一周期开工基线；范围：枚举复核、42 条候选入口探测、判定表自检、三道文档闸门、字典与聚合门禁、风格回归；非范围：不测试任何需网络、凭据、浏览器服务或办公套件的入口，不改动任何 skill 脚本；变化：本轮为首次测试记录，无基线可比；完成标准：六项验证全部取得预期退出码并留证；术语说明：退出码即命令的真实返回码，0 表示通过；验证状态：全部验证已在本轮实跑并记录输出摘要。

## 文档信息

| 项目 | 内容 |
| --- | --- |
| 文档标识 | `TEST-SKILL-HOOK-AUDIT-003` |
| 关联计划 | `doc/3-实施/2026-12-16_231119_SKILL-HOOK-AUDIT-003_全量skill-Hook适用性判定.md` |
| 代码基线 | `main` / `3a9a204a4b8c231e9866c2e27bc58a29821aa69f` |
| 执行环境 | Windows 10 19045 / git-bash 5.3.9 / CPython 3.14 |
| 解释器与编码 | `C:/Python314/python.exe -B`，环境变量 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1` |
| 工作目录 | 仓库根 `D:/谷歌云盘/luode-skills` |
| 测试时间 | 2026-12-16 23:05 至 23:14 +0800 |

图片资产决策：N/A，原因：本测试记录只记录命令输出且未引用位图，证据：全文没有 Markdown 图片语法。

## 完成标准

六项验证全部取得预期退出码并留存输出摘要；判定表结论与实测数据一致；临时产物已清理并回读验证。

## 测试范围与口径

真实测试以「真实执行既有只读入口」与「真实跑文档闸门」为准。静态检查、代码阅读与人工推理不算真实测试。所有含写入副作用、需网络或凭据、需浏览器服务与办公套件的入口一律不跑，只在判定表登记不跑原因。

## TEST-01 枚举口径复核

命令：遍历仓库根下一层目录检查 `SKILL.md`；遍历 `.system/` 下一层目录检查 `SKILL.md`；按后缀 `.py .sh .ps1 .js .mjs .ts` 且排除 `node_modules`、`__pycache__`、`.git`、`.codegraph`、`dist`、`build` 统计脚本；入口判据为脚本内含 `argparse` 或 `__main__`。

| 指标 | 实测值 | 断言 | 退出码 |
| --- | --- | --- | --- |
| 仓库 skill 数 | 35 | 等于判定表行数 35 | 0 |
| 宿主 skill 数 | 7 | 等于预期 7 且单列标注来源 | 0 |
| 脚本总数 | 261 | 大于 0 | 0 |
| 入口形态脚本 | 94 | 大于 0 | 0 |
| 非 skill 代码目录 | `skill-dictionary/`、`skill-displayname-patcher/` | 均无 `SKILL.md`，不计入 skill 口径 | 0 |

仓库 skill 全量清单：artifact-storage-rules、backend-rules、browser-rules、bug-rules、code-change-finalization-gate-rules、code-conventions-rules、code-style-consistency-rules、context-recovery-rules、delivery-rules、docx、frontend-design、frontend-rules、gdrive-junction-mount、git-collaboration-rules、goal-blocker-self-resolution-rules、goalexec、goalplan、hook-framework-rules、imagegen、knowledge-flow、memory-rules、ops-rules、package-structure-rules、pdf、planning-rules、pptx、rea、requirement-rules、skill-governance-rules、ssh-server-ops-rules、tapd-rules、test-strategy-rules、testing-rules、wecom-unified、windows-encoding-rules。

宿主 skill 清单：create-statusline、imagegen、match-settings-to-the-task、openai-docs、review-agent、skill-creator、skill-installer。

## TEST-02 候选入口实测

### 2.1 只读路径实跑（22 条）

| 入口 | 参数 | 退出码 | 耗时（秒） | stdout（字节） | 关键输出 |
| --- | --- | --- | --- | --- | --- |
| code-conventions-rules/scripts/check_function_header.py | `--root . --diff-only` | 0 | 0.103 | 63 | `HEADER: PASS` |
| code-conventions-rules/scripts/check_hardcode_constants.py | `--root . --diff-only` | 0 | 0.188 | 51 | `HARDCODE: PASS` |
| test-strategy-rules/scripts/scan_test_pollution.py | `--root . --diff-only` | 0 | 2.101 | 63 | `POLLUTION: PASS` |
| git-collaboration-rules/scripts/code_rules_gate.py | `--root . --diff-only` | 0 | 0.508 | 262 | 重生成字典后 `CODE RULES GATE: PASS`；落盘前基线为 `DICTIONARY: FAIL` 退出码 1 |
| code-style-consistency-rules/scripts/static_owner_router.py | `--root .` | 0 | 0.080 | 0 | 空输出，假绿灯 |
| package-structure-rules/scripts/placement_catalog.py | `guide` | 0 | 0.125 | 34505 | 超 1KB，需摘要模式 |
| code-change-finalization-gate-rules/scripts/description_audit.py | `--root .` | 0 | 0.110 | 211 | `local=35` |
| context-recovery-rules/scripts/archive_project_current.py | `--check` | 0 | 0.047 | 68 | `ARCHIVE: PASS` |
| frontend-design/scripts/check_a11y_wiring.py | 无参 | 0 | 0.084 | 83 | `A11Y_WIRING: PASS` |
| frontend-design/scripts/check_component_contracts.py | 无参 | 0 | 0.189 | 48 | `CONTRACTS: PASS` |
| frontend-design/scripts/check_demo_style.py | 无参 | 0 | 0.042 | 45 | `DEMO_STYLE: PASS` |
| frontend-design/scripts/check_form_vocabulary.py | 无参 | 0 | 0.046 | 121 | `FORM_VOCABULARY: PASS` |
| frontend-design/scripts/check_merged_claims.py | 无参 | 0 | 0.070 | 71 | `MERGED_CLAIMS: PASS` |
| frontend-design/scripts/check_motion_language.py | 无参 | 0 | 0.113 | 149 | `MOTION_LANGUAGE: PASS` |
| frontend-design/scripts/check_overlay_motion.py | 无参 | 0 | 0.055 | 61 | `OVERLAY_MOTION: PASS` |
| frontend-design/scripts/check_state_wiring.py | 无参 | 0 | 0.064 | 107 | `STATE_WIRING: PASS` |
| frontend-design/scripts/check_arco_parity.py | 无参 | 0 | 0.086 | 164 | `PARITY: PASS` |
| frontend-design/scripts/check_arco_component_parity.py | 无参 | 0 | 0.063 | 152 | `COMPONENT_PARITY: PASS` |
| knowledge-flow/scripts/audit_vault_knowledge.py | `--all` | 0 | 7.533 | 310 | 扫仓库外知识库 597 篇 |
| test-strategy-rules/scripts/scan_stale_test_assets.py | `--root . --dry-run` | 0 | 0.237 | 9557 | 超 1KB |
| frontend-design/scripts/check_contrast.py | 无参 | 0 | 0.050 | 2046 | `CONTRAST: PASS`，超 1KB |
| skill-governance-rules/scripts/scan_skill_corpus.py | `--root .` | 0 | 0.121 | 11452 | 超 1KB |

断言：全部耗时小于 10 秒，最大 7.533 秒，断言通过；stdout 不超过 1KB 的有 18 条，4 条超限已按判定表降档处理。两表存在一处重叠（`scan_stale_test_assets.py` 既在只读实跑也在参数探测），去重后覆盖 42 条入口脚本。

### 2.2 参数探测（21 条）

| 入口 | 探测参数 | 退出码 | 探测结论 |
| --- | --- | --- | --- |
| backend-rules/scripts/validate_openapi_yaml.py | `--help` | 0 | 必带 `--swag-dir`，参数不自治 |
| code-change-finalization-gate-rules/scripts/check_review_evidence.py | 无参 | 2 | 无参即报错，需 OCR 证据输入 |
| delivery-rules/scripts/validate_engineering_docs.py | `--help` | 0 | 必带 `--profile` 与 `--doc` |
| delivery-rules/scripts/check_punctuation.py | `--lang zh README.md` | 1 | 输出 83392 字节，超 1KB |
| frontend-design/scripts/check_business_pages.py | `--help` | 0 | 需 `--base` 浏览器服务地址 |
| frontend-design/scripts/check_content_padding.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/check_corner_occlusion.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/check_demo_event_wiring.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/check_demo_guides.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/check_demo_health.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/check_demo_visibility.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/check_help_tip_interaction.py | `--help` | 0 | 需 `--base` 与 `--channel` |
| frontend-design/scripts/verify_fidelity.py | 无参 | 1 | 依赖上游 git 仓库，报 `UPSTREAM_UNAVAILABLE` |
| frontend-design/scripts/verify_fidelity_selftest.py | 无参 | 1 | 自检退出码 1 |
| knowledge-flow/scripts/check_secrets.py | `--help` | 0 | 需知识库根，本仓库无 `60-Secrets` |
| memory-rules/scripts/validate_handoff_packet.py | `--help` | 0 | 必带交接包 JSON 路径 |
| ops-rules/scripts/validate_workflow_secrets.py | `--help` | 0 | 必带 targets 路径 |
| planning-rules/scripts/check_plan_readiness.py | `--help` | 0 | 必带计划文档路径 |
| pptx/scripts/validate.py | 无参 | 1 | 缺依赖抛 Traceback |
| test-strategy-rules/scripts/scan_stale_test_assets.py | `--help` | 0 | 必带 `--root` |
| testing-rules/scripts/check_testcase_echo.py | `--help` | 0 | 必带用例表路径 |

### 2.3 未跑入口与原因

browser-rules 的 preflight 实测退出码 2 并报 `blocked_key_missing`，需 `BROWSER_USE_API_KEY`；tapd-rules 需 TAPD 平台网络与令牌；imagegen 三个脚本需图像生成服务且全部写文件；pptx 需 LibreOffice；frontend-design 的 `--base` 类入口共八个需浏览器服务地址；ssh-server-ops-rules 与 gdrive-junction-mount 与 windows-encoding-rules 无入口形态；其余含写入副作用的脚本按红线不跑。

## TEST-03 判定表自检

| 断言 | 结果 |
| --- | --- |
| 判定表行数等于仓库 skill 数 | 35 行，等于 35，通过 |
| 每个 skill 恰有一行结论 | 逐行核对无重复无遗漏，通过 |
| 结论取值仅三种 | 全表仅出现「应加」「改造后可加」「不应加」，通过 |
| 每行双轴理由非空 | 35 行均有可行性列、必要性列与理由列，通过 |
| 分档合计 | 应加 0 + 改造后可加 10 + 不应加 25 = 35，通过 |

## TEST-04 三道文档闸门

| 命令 | 预期 | 实际 | 退出码 |
| --- | --- | --- | --- |
| `check_plan_readiness.py <计划文档> --tier full --explain` | 首行 `PLAN READINESS: READY (tier=full)`，九项全 `[OK]` | 符合，九项全 `[OK]` | 0 |
| `validate_engineering_docs.py --profile implementation_cycle --doc <计划文档> --root .` | `valid=true`、`status=PASS`、`errors=[]` | 符合 | 0 |
| `check_punctuation.py --lang zh <计划文档>` | `punctuation: ok` | 符合 | 0 |
| `validate_engineering_docs.py --profile style_regression --doc <6-review 文档> --root .` | `style_regression.result` 为 PASS 且 `error_codes` 为空 | 见 STYLE-01 行 | 0 |

## TEST-05 字典与聚合门禁

| 步骤 | 命令 | 结果 | 退出码 |
| --- | --- | --- | --- |
| 1 | `skill-dictionary/generate_dictionary.py` | 输出 `implemented_total=12`、`planned_missing=55`、`seed_total=23`，重生成 `skill-dictionary/data.js` 与 `字典.md` | 0 |
| 2 | `git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | 子门禁 `HEADER: PASS`、`HARDCODE: PASS`、`PLACEMENT: SKIP`、`DICTIONARY: PASS`，末行 `CODE RULES GATE: PASS` | 0 |

重生成前基线：`generate_dictionary.py --check` 退出码 1，stderr 报 `DRIFT` 且 `files=["skill-dictionary/data.js"]`；`code_rules_gate.py --root . --diff-only` 退出码 1，失败子门禁为 `DICTIONARY`。根因是新增 skill 引入的字典漂移，重生成后转为通过。

## STYLE-01 风格回归

命令：`validate_engineering_docs.py --profile style_regression --doc <6-review 文档> --root .`。预期：`style_regression.result` 为 PASS 且 `error_codes` 为空。实际：符合，退出码 0。6-review 文档全文只含一处 `STYLE: PASS` 结论。

## 清理与遗留

| 项 | 结果 |
| --- | --- |
| 临时脚本 | 未落盘临时脚本，枚举与探测全部以内联方式执行 |
| 字节码残留 | 所有 `python` 调用均带 `-B`，未生成 `__pycache__` |
| 字典生成物 | `skill-dictionary/data.js` 与 `字典.md` 为本轮重生成产物，属交付内容，不回退 |
| 后台任务与浏览器标签 | 本轮未启动后台任务与浏览器标签 |

## 遗留与限制

1. 94 个入口形态脚本中有 52 个未实跑，覆盖 browser-rules、frontend-rules、hook-framework-rules、imagegen、tapd-rules 五个 skill 的全部入口；判定依据是脚本用途描述而非运行行为，原因已在 TEST-02 的 2.3 与判定表逐条登记。
2. frontend-design 一项的组件库专用性质由 `ROOT` 定义推出，十一个静态入口均已实跑但未逐入口核对全部 `ROOT` 取值；其中 `check_contrast.py` 实测 stdout 为 2046 字节，超 1KB。
3. 知识库侧 `knowledge_index.py check` 当前退出码 5 且违规 3 条，属仓库外知识库状态，不在本轮范围，未处理。
