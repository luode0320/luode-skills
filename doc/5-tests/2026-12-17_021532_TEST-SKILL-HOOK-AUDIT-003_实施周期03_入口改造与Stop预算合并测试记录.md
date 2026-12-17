---
schema_version: 1
doc_id: TEST-SKILL-HOOK-AUDIT-003-CYCLE-03
doc_type: test
source_ids: [SKILL-HOOK-AUDIT-003]
status: confirmed
version: v1.0
current_slice: SLICE-CYCLE-03
updated_at: 2026-12-17 03:05:00
template_version: v1
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 实施周期 03 入口改造与 Stop 预算合并测试记录（SKILL-HOOK-AUDIT-003）

结论：本轮七项验证全部通过，全部退出码为 0，七项落地前置条件逐条留有实测证据；影响：十个「改造后可加」技能的入口达到可装状态，计划文档可作为收口基线；范围：入口单测层、脚本实跑层、门禁聚合层与文档闸门层；非范围：不测试任何需网络、凭据、浏览器服务或办公套件的入口，不测试并发会话的改动；变化：新增五个测试文件并扩写两个既有测试文件；完成标准：七项验证全部取得预期退出码并留存输出摘要；术语说明：退出码即命令的真实返回码，0 表示通过；验证状态：全部验证已在本轮实跑并记录输出摘要。

## 文档信息

| 项目 | 内容 |
| --- | --- |
| 文档标识 | `TEST-SKILL-HOOK-AUDIT-003-CYCLE-03` |
| 关联计划 | `doc/3-实施/2026-12-17_021532_SKILL-HOOK-AUDIT-003_实施周期03_入口改造与Stop预算合并.md` |
| 代码基线 | `main` / `3a9a204a4b8c231e9866c2e27bc58a29821aa69f` |
| 执行环境 | Windows 10 19045 / git-bash 5.3.9 / CPython 3.14 |
| 解释器与编码 | `C:/Python314/python.exe -B`，环境变量 `PYTHONIOENCODING=utf-8` |
| 工作目录 | 仓库根 `D:/谷歌云盘/luode-skills` |
| 测试时间 | 2026-12-16 23:58 至 2026-12-17 03:05 +0800 |

图片资产决策：N/A，原因：本测试记录只记录命令输出且未引用位图，证据：全文没有 Markdown 图片语法。

## 完成标准

七项验证全部取得预期退出码并留存输出摘要；新增与改动的用例全部通过且无跳过；四道代码门禁与三道文档闸门全部通过；临时产物已清理并回读验证。

## 测试范围与口径

真实测试以「真实执行仓库内既有入口与既有门禁脚本」为准。静态检查、代码阅读与人工推理不算真实测试。需真实凭据、网络、浏览器服务或办公套件的入口一律不跑，只在遗留与限制一节登记原因。

每层记录命令、退出码、用例计数与关键输出摘要，不以其他层的结论顶替本层。

## TEST-01 备份与副本演练

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| 用户级配置 SHA-256 比对 | 1486 字节文件哈希为 `6cee0287…12ce5b`，与备份文件一致 | 0 |
| 以当前真实用户级配置为基点副本演练，按名删除两条孤儿条目 | 处理器由四个变为两个，Stop 预算由 24 秒变为 10 秒，副本 999 字节；重复执行删除数为 0，幂等成立 | 0 |

说明：本轮未获当轮显式授权，用户级配置文件未被写入；证据来自备份文件与副本演练，演练后已回读断言。

## TEST-02 退出码语义

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B -m unittest discover -s test/code-change-finalization-gate-rules -p '*_test.py'` | Ran 7 tests、OK | 0 |
| `python -B -m unittest discover -s test/code-style-consistency-rules -p '*_test.py'` | Ran 24 tests、OK | 0 |
| `python -B code-change-finalization-gate-rules/scripts/description_audit.py --root .` | 退出码 0、211 字节；口径内 37 个 skill 无缺口 | 0 |
| `python -B code-style-consistency-rules/scripts/static_owner_router.py --root . --changed '<三个变更文件>'` | 退出码 0、1959 字节、末行 `STYLE: PASS（扫描 3 个文件）` | 0 |

口径说明：路由器是 6-review 步骤路由器，退出码只取 0 与 2，本轮未引入「违例返回 1」语义；越界路径不改变退出码。

## TEST-03 摘要输出模式

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B package-structure-rules/scripts/placement_catalog.py guide --summary` | 52 字节、单行 `PLACEMENT_GUIDE: OK（命中 86 条目录用法）` | 0 |
| `python -B skill-governance-rules/scripts/scan_skill_corpus.py --summary --root .` | 42 字节、单行 `SCAN OK skills=37 total_desc_chars=10011` | 0 |
| `python -B -m unittest discover -s test/skill-governance-rules -p '*_test.py'` | Ran 14 tests、OK | 0 |

体积对比：目录用法全量输出 34505 字节、语料扫描全量输出 11977 字节，摘要模式均压到 1KB 以内。

## TEST-04 参数自治

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B -m unittest discover -s test/shared -p '*_test.py'` | Ran 23 tests、OK | 0 |
| `python -B -m unittest discover -s test/git-collaboration-rules -p '*_test.py'` | Ran 33 tests、OK | 0 |
| `python -B delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --staged --root .` | `status=SKIP`、零候选、退出码 0 | 0 |
| `python -B delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --latest --root .` | 正确定位到本周期计划文档 | 0 |

语义说明：`--latest` 按修改时间取最新，一秒内同刻判歧义并失败关闭；`--staged` 只认暂存区变更，取不到候选时输出 `SKIP` 且退出码为 0。

## TEST-05 外部组件根

十一个静态入口在缺省组件根下实跑，全部退出码 0：

| 入口 | 退出码 | 输出字节数 |
| --- | --- | --- |
| `check_a11y_wiring.py` | 0 | 83 |
| `check_component_contracts.py` | 0 | 48 |
| `check_demo_style.py` | 0 | 45 |
| `check_form_vocabulary.py` | 0 | 121 |
| `check_merged_claims.py` | 0 | 71 |
| `check_motion_language.py` | 0 | 161 |
| `check_overlay_motion.py` | 0 | 61 |
| `check_state_wiring.py` | 0 | 107 |
| `check_arco_parity.py` | 0 | 164 |
| `check_arco_component_parity.py` | 0 | 152 |
| `check_contrast.py` | 0 | 2046 |

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B -m unittest discover -s test/frontend-design -p '*_test.py'` | Ran 7 tests、OK | 0 |
| `python -B frontend-design/scripts/check_contrast.py --summary` | 67 字节，单行 `CONTRAST: PASS …` | 0 |
| `python -B frontend-design/scripts/check_contrast.py --component-root D:/tmp/nonexistent` | `CONTRAST: FAIL（组件根不可用：路径不存在或缺少 src 目录）` | 2 |

体积说明：明细模式 2046 字节超过 1KB 判据，摘要模式 67 字节满足判据；其余十个入口均在 1KB 以内。

## TEST-06 Stop 预算合并

| 路径 | 输入 | 实际结果 | 退出码 |
| --- | --- | --- | --- |
| 干净树 | `{"cwd":"F:/luode-skills","stop_hook_active":false}` | 零输出 | 0 |
| 仓库外目录 | `{"cwd":"F:/tmp","stop_hook_active":false}` | 零输出 | 0 |
| 续跑标志 | `{"cwd":"F:/luode-skills","stop_hook_active":true}` | 零输出 | 0 |
| 脏树 | 含未提交改动的仓库 | 标准错误首行含 `[repo-stop-gate]` | 2 |

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B -m unittest discover -s test/hook-framework-rules -p '*_test.py'` | Ran 75 tests、OK | 0 |

预算说明：合并后声明超时 10 秒，内部两项子检查超时 3 秒与 4 秒合计 7 秒，留 3 秒余量给改动状态读取与进程启动；声明目录现存一份 Stop 声明。

## TEST-07 收口闸门

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | 末行 `POLLUTION: PASS` | 0 |
| `python -B code-conventions-rules/scripts/check_function_header.py --root . --diff-only` | 末行 `HEADER: PASS` | 0 |
| `python -B code-conventions-rules/scripts/check_hardcode_constants.py --root . --diff-only` | 末行 `HARDCODE: PASS` | 0 |
| `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | 末行 `CODE RULES GATE: PASS` | 0 |
| `python -B skill-dictionary/generate_dictionary.py` | `implemented_total=12`、`planned_missing=55`、`seed_total=25` | 0 |
| `python -B skill-dictionary/generate_dictionary.py --check` | 无 DRIFT | 0 |
| `python -B delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --doc <计划文档> --root .` | `valid=true`、`status=PASS`、`errors=[]` | 0 |
| `python -B delivery-rules/scripts/validate_engineering_docs.py --profile style_regression --doc <6-review 文档> --root .` | `valid=true`、`status=PASS`、`errors=[]` | 0 |
| `python -B delivery-rules/scripts/validate_engineering_docs.py --profile test --doc <本文档> --root .` | `valid=true`、`status=PASS`、`errors=[]` | 0 |
| `python -B delivery-rules/scripts/check_punctuation.py --lang zh <三份文档>` | 三份均 `punctuation: ok` | 0 |
| `python -B planning-rules/scripts/check_plan_readiness.py <计划文档> --tier full --explain` | 首行 `PLAN READINESS: READY (tier=full)`，九项全 `[OK]` | 0 |
| `python -B context-recovery-rules/scripts/archive_project_current.py --check` | 归档检查通过 | 0 |
| `python -B test/run_python_tests.py` | 末行 `OK` | 0 |

## TEST-08 收口复核与改动清单分区

本节记录收口阶段对本轮全部证据的重测结果，以及工作树差异的三区归属核对。

| 验证点 | 命令 | 实际结果 | 退出码 |
| --- | --- | --- | --- |
| 退出码与体积重测 | `description_audit.py --root .`、`placement_catalog.py guide --summary`、`scan_skill_corpus.py --summary --root .`、`static_owner_router.py --root . --changed '<三个变更文件>'` | 退出码均为 0；字节数分别为 211、52、42、1959；耗时分别为 112、130、104、106 毫秒；路由器末行 `STYLE: PASS（扫描 3 个文件）` | 0 |
| 其余入口重测 | `validate_engineering_docs.py --profile implementation_cycle --latest --root .`、`validate_handoff_packet.py --latest`、`validate_workflow_secrets.py --latest`、`check_testcase_echo.py --latest`、`check_plan_readiness.py --latest --tier full` | 退出码均为 0；字节数分别为 2690、26、26、26、35；耗时分别为 210、105、102、110、107 毫秒；三个零候选入口输出 `SKIP` | 0 |
| 前端入口重测 | 十一个静态入口缺省根实跑 | 退出码全部为 0；字节数 83、48、45、121、71、161、61、107、164、152、2046；`check_contrast.py --summary` 为 67 字节、耗时 95 毫秒 | 0 |
| 权威副本演练 | `python -B D:/tmp/prune_orphan_drill_cycle03.py` | 以真实用户级配置 1967 字节为基点，处理器由四个变为两个，删除数 2，副本 999 字节，重复执行删除数为 0 | 0 |
| 改动清单分区 | `git status --short` 与审计轮契约节对照 | 工作树差异 69 条，全部落入审计轮遗留 6 项、本周期产物或并发会话产物三区，无未登记条目 | 0 |
| 占位扫描 | 本轮十个新增文件逐文件扫描三类占位模式（未办结标记、未完结标记、模板占位标记） | 十个文件命中数均为 0 | 0 |

数字口径修正记录：本轮收口复核发现测试主文档中四处字节数为早期测量的旧值，已按本轮实测统一为 211、1959、52、42，语料扫描全量输出由 11452 修正为 11977；计划文档 AC-03 与 AC-04 的字节数同步修正，AC 表其余条目与实测一致。

缺陷计数口径修正记录：计划文档头部结论段原写「七处此前未暴露的真实缺陷」，与自审结论按代码事实核实的「五类真实缺陷」不一致，已统一为五类，并按五类逐条列明。

## STYLE-01 风格回归

| 命令 | 实际结果 | 退出码 |
| --- | --- | --- |
| `python -B delivery-rules/scripts/validate_engineering_docs.py --profile style_regression --doc <6-review 文档> --root .` | `valid=true`、`status=PASS`、`errors=[]`，全文恰一处 `STYLE: PASS` | 0 |

## 清理与遗留

| 项目 | 状态 |
| --- | --- |
| 用户级 `C:/Users/luode/.minimax/hooks.json` | 本会话未写入；但宿主装载器在 2026-12-17 02:18:26 已自动同步为四个处理器（超时 5 与 6 与 8 与 10），当前 1967 字节、SHA-256 `34b71b91…f1f0939`，其中 `repo-diff-gate` 与 `repo-test-pollution-gate` 为孤儿条目 |
| 临时备份 | `D:/tmp/hooks_user_backup_cycle03_20261216_235843.json` 保留，供回滚使用 |
| 副本演练产物 | `D:/tmp/hooks_user_drill_cycle03_20261217_030613.json`（999 字节），由本轮权威演练生成，保留供复核 |
| 临时脚本与中间文件 | 本轮生成的拼接脚本与临时输出已清理并回读确认 |
| `__pycache__` | 已清理并回读确认 |
| Git 历史 | 未执行任何写历史动作，改动停在工作树未提交状态，暂存区为空 |

## 遗留与限制

| 项 | 状态 | 原因与人工验证步骤 |
| --- | --- | --- |
| 用户级配置同步与孤儿条目清理 | 未验证 | 未获当轮显式授权，本会话未写入真实文件；副本演练已验证删除路径可行（删两条孤儿后剩 `bootstrap-sync` 与 `repo-closeout` 两个处理器、副本 999 字节、重复执行删除数为 0）。人工步骤：备份后按名删除 `hook-framework:repo-diff-gate` 与 `hook-framework:repo-test-pollution-gate` 两条条目，回读断言剩两个处理器且 Stop 预算为 10 秒 |
| 公共工具索引登记 | 未验证 | `doc/1-架构/3-模块职责.md` 在库内不可达，本轮不新建目录。人工步骤：目录恢复后补登 `target_locator.py`、`component_root.py` 与 `repo_stop_gate.py` |
| 单测通过不代表功能已验证 | 说明 | 本仓库无编译闸门标记，改动为 Python 脚本与 JSON 声明；本记录只证明用例与门禁退出码符合预期，不证明宿主装载后的端到端行为 |

验证状态标注：TEST-01 至 TEST-07 与 STYLE-01 均为真实运行验证；上表三项为未验证，已写明原因与人工验证步骤。
