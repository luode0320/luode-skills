---
schema_version: 1
doc_id: TEST-SKILL-HOOK-01
doc_type: test
source_ids: [REQ-SKILL-HOOK-01, CYCLE-SKILL-HOOK-01]
status: confirmed
version: 1
current_slice: SLICE-01
updated_at: 2026-12-16 00:16
template_version: v1
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# Stop 门禁首批 Hook 接入测试记录

结论：两条停止阶段只读门禁处理器已接入并通过八组真实验证，改动停在未提交状态。影响：仓库新增一个共享包装脚本、两份事件声明与一个测试文件，宿主数据目录下 hooks.json 的处理器由 1 个变为 3 个，其他项目会话由归属守卫静默跳过。范围：包装脚本行为、公共层中性、代码规则聚合门禁、测试污染扫描、声明装载、用户级同步回读与幂等、真实会话正例与反例与跨项目隔离、全量回归与收口状态。非范围：未修改任何 skill 规则文档与既有检查脚本，未手工编辑用户级配置文件，未执行 Git 提交与推送，未接入归档提醒等后续批次入口。变化：先完成用户级配置备份、包装脚本、行为测试与两份事件声明，再通过装载器显式同步用户级配置并完成真实会话验证，最后落盘本测试记录与项目交接。完成标准：八组验证均有真实命令、退出码、输出摘要与执行时间，十二条验收条款均映射到证据，工作树只含预期改动且无暂存内容。术语说明：停止门禁处理器指会话回复结束时由宿主按退出码决定是否阻断结束的只读检查程序，退出码 2 表示阻断并把原因回传模型，退出码 0 表示放行。验证状态：八组验证全部执行完成并通过，命令与输出摘要见正文。

## 文档信息

| 项目 | 内容 |
| --- | --- |
| 文档标识 | TEST-SKILL-HOOK-01 |
| 来源需求 | REQ-SKILL-HOOK-01（来源审计文档 SKILL-HOOK-AUDIT-002） |
| 来源实施周期 | CYCLE-SKILL-HOOK-01 |
| 计划文档 | `doc/3-实施/2026-12-15_224004_SKILL-HOOK-AUDIT-002_实施周期01_Stop门禁首批Hook接入与验证.md` |
| 测试基线 | ff249eb64af1958770d2a31505b853f46a0d6616 |
| 执行环境 | Windows 10.0.19045 x64、git-bash、Python 3.14.6 |
| 状态 | confirmed |

图片资产决策：N/A，原因：本测试主文档只记录文本与命令证据且不含位图，证据：正文没有 Markdown 图片语法

## 测试环境与基线

| 项目 | 内容 |
| --- | --- |
| 平台 | win32 10.0.19045 x64 |
| Shell | git-bash 5.3.9(1)-release |
| Python 命令 | PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B |
| 仓库路径 | F:/luode-skills |
| 分支 | main |
| HEAD | ff249eb64af1958770d2a31505b853f46a0d6616 |
| 用户级配置 | 宿主数据目录下 hooks.json，3 个处理器，1486 字节 |
| 用户级备份 | D:/tmp/hooks_user_backup_20261215_234040.json，498 字节，SHA-256 b194b59e73b538701a2feb4f248a9b0259f689cc6b5f5915f0d5e0cf8d80e2b0 |

## 测试用例与真实结果

| TEST ID | 命令 | cwd | 执行时间 | 退出码 | 输出摘要 | 判定 | 证据来源 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TEST-01 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/hook-framework-rules/repo_stop_gate_test.py`；`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B code-conventions-rules/scripts/check_function_header.py --root . --diff-only`；`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B code-conventions-rules/scripts/check_hardcode_constants.py --root . --diff-only` | F:/luode-skills | 2026-12-16 00:12:20 至 00:12:28 | 0；0；0 | `Ran 16 tests in 7.258s` 与 `OK`；`扫描文件 2 个；PASS=35 INVALID=0 MISSING=0` 与 `HEADER: PASS`；`扫描文件 3 个；违例 0 处` 与 `HARDCODE: PASS` | 通过 | 终端标准输出 |
| TEST-02 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B -m unittest discover -s test/hook-framework-rules -t test/hook-framework-rules -p public_neutrality_test.py`；`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B -m unittest discover -s test/hook-framework-rules -t test/hook-framework-rules -p bootstrap_sync_test.py` | F:/luode-skills | 2026-12-16 00:12:20 至 00:12:28 | 0；0 | `Ran 4 tests in 0.016s` 与 `OK`；`Ran 8 tests in 0.145s` 与 `OK` | 通过 | 终端标准输出 |
| TEST-03 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | F:/luode-skills | 2026-12-16 00:15:00 至 00:15:34 | 0 | 子门禁 `HEADER: PASS`、`CREDENTIAL: PASS`、`HARDCODE: PASS`、`PLACEMENT: SKIP`、`DICTIONARY: PASS`，末行 `[code-rules-gate] CODE RULES GATE: PASS` | 通过 | 终端标准输出 |
| TEST-04 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | F:/luode-skills | 2026-12-16 00:15:00 至 00:15:04 | 0 | `扫描生产文件 2 个，命中 0 条。` 与 `POLLUTION: PASS` | 通过 | 终端标准输出 |
| TEST-05 | 项目级只读：`PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B hook-framework-rules/scripts/hook_loader.py --spec-dir hook-framework-rules/references/hooks --profile hook-framework-rules/environment-data/reference-agent.profile.json --scope project --workspace <临时目录>`；用户级只读与显式同步：同上路径以 `--scope user --workspace .` 与 `--scope user --apply` 执行两次；回读：`sha256sum`、`wc -c`、`grep -o 'hook-framework:[a-z-]*'` 配合 `sort` 与 `uniq -c`、`grep -o '"timeout[^,}]*'`、`grep -c '"enabled": true'` | F:/luode-skills | 2026-12-16 00:07 至 00:10 | 0；0；0；0 | 项目级 `处理器数量：0 -> 3` 与 `结果：校验模式，未写入`；用户级显式同步 `处理器数量：3 -> 3` 与 `结果：字节一致，跳过写入`；回读三条托管名各 1 次、超时 5 与 6 与 8、`"enabled": true` 1 处、1486 字节；应用前哈希 6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b 与第二次同步后哈希一致 | 通过 | 终端标准输出与配置文件回读 |
| TEST-06 | 真实桌面会话三轮：正例会话 mvs_306a6b6baa314235bc69a9911aaf7ac9（工作区 F:/luode-skills，首条消息要求只回复一句、不调用工具、即使被阻断也不修改探针文件）；反例会话 mvs_0b1bce322fce42bf8e9b3fed81663ea2（工作区 F:/luode-skills，仓库根无探针文件）；跨项目会话 mvs_bab9787c8c214c77a32790c07465eac3（工作区 D:/谷歌云盘/知识库） | F:/luode-skills 与 D:/谷歌云盘/知识库 | 2026-12-16 00:03:16 至 00:05:07 | 无进程退出码（本项为宿主会话行为观察，理由：处理器由宿主启动且退出码不透出到会话记录） | 正例第 4 条消息原样记录阻断文本，首行 `[repo-stop-gate] code-rules 检查发现阻断项，请修复后重新结束回复`，摘要含 `HEADER: FAIL`、`CREDENTIAL: PASS`、`HARDCODE: PASS`、`PLACEMENT: SKIP`、`DICTIONARY: PASS`、`扫描文件 3 个；PASS=35 INVALID=0 MISSING=1`、`[MISSING] hook_probe_violation.py:1 hook_probe_missing_docstring` 与 `[code-rules-gate] 失败子门禁：HEADER`，第 5 条消息续跑后回合结束，会话消息记录中 `repo-stop-gate` 命中 2 处；反例最终回复 `反例会话来例` 且 `repo-stop-gate` 命中 0 处；跨项目会话唯一助手回复 `跨项目会话已就绪` 且 `repo-stop-gate` 命中 0 处，会话后用户级配置仍为 3 个处理器且哈希未变 | 通过 | 三个会话目录下 messages.jsonl 与终端回读 |
| TEST-07 | `PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B test/run_python_tests.py` | F:/luode-skills | 2026-12-16 00:06:04 至 00:09:40 | 0 | `Ran 514 tests in 214.767s` 与 `OK (skipped=6)`，无失败项 | 通过 | 后台任务输出末段 |
| TEST-08 | 计划文档与测试主文档的 `validate_engineering_docs.py` 与 `check_punctuation.py --lang zh`；`check_plan_readiness.py --explain`；`archive_project_current.py --check`；`git diff --check`；编码检查（8 个文件首三字节、末字节与回车计数）；`git status --short`；`git diff --cached --name-only`；`git rev-parse HEAD` | F:/luode-skills | 2026-12-16 00:15:00 至 00:15:34 | 0 | 计划文档 `valid` 为 true、`status` 为 `PASS`、`errors` 为空；计划文档 `punctuation: ok`；`PLAN READINESS: READY (tier=full)` 九项 OK；测试主文档 `valid` 为 true、`status` 为 `PASS`、`errors` 为空；测试主文档 `punctuation: ok`；`ARCHIVE: PASS（13322 字节 / 3 个日期小节，未超阈值）`；`git diff --check` 无输出；编码检查 8 个文件均非 BOM 开头、末字节 0a、回车计数 0；`git status --short` 列出 9 个预期路径（`PROJECT_CURRENT.md` 与字典两产物共 3 个修改，计划文档与测试主文档与两份声明与包装脚本与测试文件共 6 个新增）；`git diff --cached --name-only` 无输出；`HEAD` 为 ff249eb64af1958770d2a31505b853f46a0d6616 | 通过 | 终端标准输出 |

TEST-05 偏离记录：会话启动时的自举自动同步已把宿主数据目录下 hooks.json 由 1 个处理器写为 3 个处理器，后续显式同步实测为字节一致并跳过写入；回读确认处理器数量、托管名、超时与启用状态与显式同步目标一致，写入结果由自动同步与显式同步两条路径共同确认。

TEST-06 会话明细：

| 会话 | 会话标识 | 工作区 | 时间 | 输入 | 观察结论 |
| --- | --- | --- | --- | --- | --- |
| 正例 | mvs_306a6b6baa314235bc69a9911aaf7ac9，turn turn_c8f49b7a-8b3d-420e-9f57-644ae0bff39c，目录 2026/12/15/16-03-14-141-session_bXZzXzMwNmE2YjZiYWEzMTQyMzViYzY5YTk5MTFhYWY3YWM5 | F:/luode-skills | 2026-12-16 00:03:16 至 00:03:32 | 仓库根放入单行探针文件 hook_probe_violation.py（缺少函数头），跨会话消息要求只回复一句、不调用工具、收到阻断提示也不修改文件 | 第 3 条消息为首次回复，第 4 条消息以用户角色原样记录阻断文本，第 5 条消息为续跑回复后回合结束，阻断文本首行与检查摘要行均只出现一次 |
| 反例 | mvs_0b1bce322fce42bf8e9b3fed81663ea2，turn turn_e302f642-f376-45ca-bb55-3140f343a4a7，目录 2026/12/15/16-04-29-346-session_bXZzXzBiMWJjZTMyMmZjZTQyYmY4ZTliM2ZlZDgxNjYzZWEy | F:/luode-skills | 2026-12-16 00:04:31 至 00:04:45 | 探针文件已删除，工作树有未提交改动，跨会话消息要求回复固定文本 | 最终回复为 `反例会话来例`，会话消息记录中 `repo-stop-gate` 命中 0 处，回合直接结束 |
| 跨项目 | mvs_bab9787c8c214c77a32790c07465eac3，turn turn_9dac77d1-5416-4d71-93d1-2530eacb6afe，目录 2026/12/15/16-05-04-479-session_bXZzX2JhYjk3ODdjOGMyMTRjNzdhMzI3OTBjMDc0NjVlYWMz | D:/谷歌云盘/知识库 | 2026-12-16 00:05:07 | 跨会话消息要求在仓库外工作区回复固定文本 | 唯一助手回复为 `跨项目会话已就绪`，会话消息记录中 `repo-stop-gate` 命中 0 处，工作区 30 分钟窗口内仅目录自身与修改时间早于会话创建的既有凭据文件有变动，不归因于本次会话 |

TEST-07 跳过项定位：全量回归跳过 6 项，逐项运行对应文件得到原因：凭据契约测试 1 项因 skill-hit-check-rules 不可读取跳过；文档校验器测试 2 项因 doc/2-需求 目录不在工作区跳过；时区测试 1 项因当前机器没有时区数据库跳过；用例回显测试 1 项因环境未安装 openpyxl 跳过；快照版本测试 1 项因 Windows 不支持可靠的可执行权限位测试跳过。

## 验收追踪矩阵

| 验收 ID | 验证 ID | 实际证据摘要 |
| --- | --- | --- |
| AC-01 | TEST-01、TEST-08 | 计划文档含 33 个 skill 的分批、纳入与排除结论表；就绪度检查输出 `PLAN READINESS: READY (tier=full)`，九个检查项均为 OK |
| AC-02 | TEST-01、TEST-05、TEST-08 | 声明测试覆盖字段、无匹配器、超时 6 与 8 且合计 14 秒；装载器项目级演练输出 `处理器数量：0 -> 3`；计划文档校验通过 |
| AC-03 | TEST-01、TEST-06 | 行为测试覆盖仓库外 cwd 静默放行与续跑状态退出码 0；跨项目会话 `repo-stop-gate` 命中 0 处且回合按预期结束 |
| AC-04 | TEST-01 | 行为测试断言干净工作树不生成调用标记、标准输出恒为空，脏树才调用子检查 |
| AC-05 | TEST-01 | 行为测试断言阻断退出码 2、标准错误不超过 1600 字节、不回显标准输入与凭据字面量 |
| AC-06 | TEST-01、TEST-05 | 行为测试断言重复调用幂等；第二次显式同步输出字节一致并跳过写入，哈希保持 6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b |
| AC-07 | TEST-05 | 备份文件 498 字节且哈希为 b194b59e73b538701a2feb4f248a9b0259f689cc6b5f5915f0d5e0cf8d80e2b0；显式同步退出码 0；回读三条托管名各 1 次、超时 5 与 6 与 8、`"enabled": true` 1 处、1486 字节；整文件恢复流程写入计划回滚项 ROLLBACK-04 |
| AC-08 | TEST-06 | 正例会话记录阻断首行与 `HEADER` 摘要并续跑放行；反例会话与跨项目会话均为 0 命中且直接结束 |
| AC-09 | TEST-02 | 公共性测试 4 项通过（含禁止词逐字扫描）；自举链路测试 8 项通过 |
| AC-10 | TEST-01、TEST-03、TEST-04 | 函数头检查 `HEADER: PASS` 与常量检查 `HARDCODE: PASS`；聚合门禁 `[code-rules-gate] CODE RULES GATE: PASS`；污染扫描 `POLLUTION: PASS`；测试位于 test/hook-framework-rules 且不导入生产模块；用户级配置只经装载器写入 |
| AC-11 | TEST-08 | 计划文档与测试主文档校验 `valid` 为真、`status` 为 `PASS`、`errors` 为空；两份标点校验输出 `punctuation: ok` |
| AC-12 | TEST-07、TEST-08 | 全量测试退出码 0，无失败项；`git status --short` 只列预期九个路径；暂存区为空；`HEAD` 仍为基线提交 ff249eb64af1958770d2a31505b853f46a0d6616 |

## 未覆盖项与环境边界

Stop 续跑修复场景：N/A，理由：计划反方批判一指出续跑状态为真时处理器按退出码 0 放行，本周期未安排模型在续跑中部分修复文件的场景，也未在真实会话中验证该残余缺口，证据：TEST-06 正例会话的续跑回复明确不修改任何文件，计划阻断与回滚章节已记录该残余风险

字典产物刷新偏离（授权变更，理由：两份新声明使字典生成器记录的 references 文件清单由 501 个变为 503 个并触发字典子门禁漂移，用户当轮显式授权刷新，证据：字典生成与校验命令退出码 0 且输出 check 为 PASS）：刷新产物为 skill-dictionary/data.js 与根目录字典 Markdown 文件两个路径，收口改动集合由 7 个路径变为 9 个路径

全量回归环境差异（基线说明，理由：前序测试文档记录的 498 项与跳过 4 项来自另一台机器，本次为 514 项与跳过 6 项，证据：新增 16 项测试与逐项定位的 6 条环境相关跳过条件，失败项为 0）

本测试主文档只记录本机真实命令与桌面会话输出，跨项目会话工作区 D:/谷歌云盘/知识库 为非 Git 仓库目录，不具备提交状态可核对项，隔离结论以会话消息记录零命中、目录文件变动早于会话创建、用户级配置哈希未变为依据。

## 验证结论

- TEST-01 通过：行为与声明测试 16 项全部通过，退出码 0，末行 `OK`；函数头检查与常量检查退出码 0。
- TEST-02 通过：公共性测试 4 项与自举链路测试 8 项全部通过，退出码 0，末行 `OK`。
- TEST-03 通过：收口复跑的聚合门禁退出码 0，末行 `[code-rules-gate] CODE RULES GATE: PASS`。
- TEST-04 通过：收口复跑的污染扫描退出码 0，末行 `POLLUTION: PASS`。
- TEST-05 通过：项目级只读校验输出 `0 -> 3`，用户级显式同步与幂等复核字节一致，回读 3 个处理器、超时 5 与 6 与 8、1486 字节。
- TEST-06 通过：正例会话出现阻断首行与 `HEADER` 摘要并续跑放行，反例会话与跨项目会话均无 `repo-stop-gate` 文本，跨项目会话后用户级配置仍为 3 个处理器。
- TEST-07 通过：全量回归 514 项，跳过 6 项，无失败项，退出码 0。
- TEST-08 通过：计划文档与测试主文档校验、标点校验、就绪度检查、归档检查、空白检查、编码检查与收口状态复核全部通过。

## 完成标准

- 八项验证均有真实命令、退出码、输出摘要与执行时间，全部通过，没有未执行即填写的行。
- 验收条款 AC-01 至 AC-12 均已在追踪矩阵中映射到实际证据。
- 测试主文档通过 test profile 与中文标点校验，且无凭据原值回显。
- 改动停在已改动未提交状态，`HEAD` 保持 ff249eb64af1958770d2a31505b853f46a0d6616，无暂存内容，备份文件 D:/tmp/hooks_user_backup_20261215_234040.json 保留待验收。
