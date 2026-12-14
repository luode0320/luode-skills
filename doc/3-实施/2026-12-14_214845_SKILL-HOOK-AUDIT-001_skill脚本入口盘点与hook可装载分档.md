# Skill 脚本入口盘点与 Hook 可装载分档（SKILL-HOOK-AUDIT-001）

> 一句话结论：175 个 skill 中 **64 个含脚本**（530 个脚本文件、218 个 `.py`），能以只读方式被 Hook 直接驱动的只有 **10 个**，另有 **13 个**补齐参数来源后可装载，**41 个**不具备装载条件。关键量化发现：给三个全量扫描型门禁加上 `--diff-only`，耗时从 4.9–6.6 秒降到 0.12–0.22 秒，输出从 9KB–388KB 降到 49–66 字节。

## 文档信息

| 项 | 值 |
| --- | --- |
| 文档 ID | SKILL-HOOK-AUDIT-001 |
| 文档性质 | 现状盘点清单（非需求、非实施计划、非测试报告） |
| 来源请求 | 把「175 个 skill 中 55 个含脚本的扫描清单」落成文档，含耗时实测与三档分类 |
| 前序会话 | `mvs_fcc55fc2ac3a4f2da657163465d90652`（原扫描结论只写在回复里、未落盘） |
| 基线提交 | `d7bde6836cac3c1a47886bffe704d57e3db8a407`（分支 main） |
| 盘点时间 | 2026-12-14 21:48 +0800 |
| 执行环境 | Windows 10 19045 / git-bash 5.3.9 / CPython 3.14.6 |
| 工作树状态 | 9 项改动（含其他并行会话的改动），非干净树 |
| 状态 | 已完成盘点与实测；未执行任何 Git 写历史动作 |

**范围外**：本轮不改造任何 skill、不新增 Hook 声明、不修改 `~/.minimax/hooks.json`、不提交。

## 一、结论

### 1.1 规模

| 指标 | 实测值 | 说明 |
| --- | --- | --- |
| skill 总数 | **175** | 根下一层目录含 `SKILL.md` |
| 其中本地 skill | 130 | |
| 其中 marketplace 型（`*__skillhub`） | 45 | |
| 嵌套型 skill | 0 | 无「目录内再套目录」的 skill |
| **含脚本的 skill** | **64** | 前序会话口径为 55，差异见 2.3 |
| 脚本文件总数 | **530** | 含 `.py .sh .ps1 .js .mjs .ts` |
| 其中 `.py` | **218** | 41.1% |
| 具备入口形态的脚本（argparse 或 `__main__`） | 142 | 其中只读型 67、含写入线索 75 |
| 完全无脚本入口的含脚本 skill | 15 | 只有 assets / 参考资料型脚本 |

### 1.2 三档分布

| 档位 | 数量 | 含义 |
| --- | --- | --- |
| **A 档：可直接装载** | **10** | 只读、参数可由 `--root {repo_root}` 或纯命令行常量决定、实测 ≤ 10 秒、stdout ≤ 1KB、退出码即结论 |
| **B 档：改造后可装** | **13** | 有入口且只读，但参数依赖运行时上下文（变更集、具体文件、知识库根、项目形态），或输出体量过大 |
| **C 档：不具备装载条件** | **41** | 无入口、需网络/凭据/浏览器/办公套件、必然写文件、或属 AI 判断类 |

### 1.3 三个最有价值的量化发现

1. **`--diff-only` 是 Hook 场景的关键开关**。同一批门禁在两种模式下差 20–50 倍：

   | 入口 | 全量模式 | `--diff-only` 模式 |
   | --- | --- | --- |
   | `comment-rules/check_function_header.py` | 1.15s / 9273B / rc=1 | **0.12s / 61B / rc=0** |
   | `common-util-rules/check_hardcode_constants.py` | 5.45s / 388378B / rc=1 | **0.22s / 49B / rc=0** |
   | `knowledge-flow/check_credential_placement.py` | 6.64s / 66B / rc=0 | **0.13s / 63B / rc=0** |

   全量模式的三条结论本身是负面资产：前两条在当前仓库**基线未清零**（HEADER 84 处 INVALID + 1040 处 MISSING；HARDCODE 1053 处违例），装进 Hook 会每轮常态红灯，而 388KB 的 stdout 会直接污染模型上下文。

2. **`check_credential_placement.py` 的全量耗时 6.43–6.64 秒已吃掉 10 秒超时预算的 66%**，是全仓库最接近超时上限的门禁型入口。它扫 2635 个文件，耗时与文件数近似线性（约 2.4 秒/千文件）。

3. **`hook-framework-rules` 自身只有 1 个现役处理器**：`SessionStart → hook-framework:bootstrap-sync`（timeout 5）。175 个 skill 的 Hook 化率约 **5.7%（10/175）**，处理器配额 64 只用了 1 个——瓶颈不在配额，在入口的只读性与参数自治性。

## 二、盘点口径与方法

### 2.1 判定规则（可复现）

| 项 | 规则 |
| --- | --- |
| skill 识别 | 仓库根下一层目录内存在 `SKILL.md`；目录名以 `__skillhub` 结尾归为 hub，其余为 local |
| 脚本扩展名 | `.py .sh .ps1 .js .mjs .ts`（大小写不敏感） |
| 排除目录 | `__pycache__`、`.git`、`node_modules`、`.codegraph` |
| 入口判定 | 脚本内含 `argparse` 或 `__main__` |
| 写入线索（首轮） | `open(...,"w/a/wb/ab")`、`--apply/--write/--fix/--force/--in-place`、`shutil.copy`、`os.replace`、`os.remove` |
| 写入线索（二次复核） | 追加 `write_text`、`write_bytes`、`json.dump`、`shutil.*`、`os.unlink/rename/mkdir`、`codecs.open`、`sed -i`、`tee` |

**二次复核修正了一处首轮误判**：首轮用子串匹配 `--fix` 时，`test-strategy-rules/scan_test_pollution.py` 被误判为写入风险——实际命中来自它内部调用的 `rg --fixed-strings` 参数。该脚本 522 行内**没有任何写入语句**，argparse 只有 `--root / --diff-only / --json` 三个参数。子串匹配必须配合「命中行人工复读」才可信。

### 2.2 实测方法

- 调用形式：`C:/Python314/python.exe -B <脚本> <参数>`，cwd 固定为仓库根，环境变量 `PYTHONIOENCODING=utf-8`。
- 用 `-B` 抑制 `__pycache__` 落盘，避免实测本身污染工作树。
- 每个入口连续跑 **3 次**，记录 min / median / max 与首次的 stdout 字节数、行数、退出码；单例超时 90 秒。
- 只对**静态确认只读**的入口做实测。含写入线索的入口一律不跑，只做静态分档并标注未实测原因。

### 2.3 与前序会话「55 个」的口径差异

前序会话给出的 55 无法复核构成（原会话未保存中间数据），本轮实测为 64。差异可定位为两处口径选择：

| 差异点 | 前序口径（推定） | 本轮口径 |
| --- | --- | --- |
| hub skill | 不计 `*__skillhub` | 计入（45 个 hub 中 **15 个**含脚本） |
| 脚本位置 | 只计 `scripts/` 目录 | 计任意子目录（`references/`、`tests/`、`assets/`、`component-library/`） |

按本轮口径拆分为：本地 49 + hub 15 = 64。若只算 `scripts/` 目录内的 `.py`，数量会回落到 55 附近，与之相符。**本文档以 64 为准**，前序的 55 不再使用。

## 三、Hook 运行时约束（分档判据的来源）

以下约束来自前序会话对 `hook-framework-rules` 的取证，是本轮三档分类的客观依据：

1. Hook 只能**执行命令**，无法影响 AI 的判断过程。
2. 单处理器超时区间 **1–10 秒**（现役 `bootstrap-sync` 取 5 秒）。
3. 处理器可用输入只有宿主注入的环境变量：`cwd`、`MINIMAX_PROJECT_DIR`、`CLAUDE_PROJECT_DIR`、`MINIMAX_HOOKS_DIR`、`MINIMAX_HOOKS_DATA`。**拿不到「本轮改了哪些文件」这类运行时信息**。
4. 退出码是唯一结论通道。
5. stdout 会被当作模型上下文注入，因此自举型处理器**要求 stdout 为空**。
6. 处理器数量上限 64，当前使用 1 个。

由此推出的分档判据（第五节展开）：**参数能否只靠 `{repo_root}` + 常量决定**，比「skill 本身有没有价值」更能决定能否装载。

## 四、实测耗时总表（28 个入口，真实执行）

单位为秒，取 3 次中的最小值；OUT 是 stdout 字节数。

| ID | 入口与参数 | rc | min | med | OUT |
| --- | --- | --- | --- | --- | --- |
| T01 | comment-rules/check_function_header `--root .` | 1 | 1.14 | 1.15 | 9273 |
| T02 | comment-rules/check_function_header `--root . --diff-only` | 0 | **0.12** | 0.12 | **61** |
| T03 | common-util-rules/check_hardcode_constants `--root .` | 1 | 5.11 | 5.45 | 388378 |
| T04 | common-util-rules/check_hardcode_constants `--root . --diff-only` | 0 | **0.22** | 0.22 | **49** |
| T05 | common-util-rules/check_hardcode_constants `--selftest` | 0 | 0.09 | 0.10 | 26 |
| T06 | knowledge-flow/check_credential_placement `--root .` | 0 | 6.43 | 6.64 | 66 |
| T07 | knowledge-flow/check_credential_placement `--root . --diff-only` | 0 | **0.13** | 0.13 | **63** |
| T08 | knowledge-flow/check_credential_placement `--selftest` | 0 | 0.09 | 0.09 | 28 |
| T09 | knowledge-flow/check_secrets `--root .` | 1 | 0.08 | 0.08 | 120 |
| T10 | code-change-finalization-gate-rules/description_audit `--root .` | 0 | 0.12 | 0.12 | 207 |
| T11 | code-change-finalization-gate-rules/description_audit `--selftest` | 0 | 0.08 | 0.08 | 137 |
| T12 | git-collaboration-rules/code_rules_gate `--root . --diff-only` | 0 | 0.81 | 0.82 | 370 |
| T13 | git-collaboration-rules/code_rules_gate `--selftest` | 0 | 0.10 | 0.10 | 33 |
| T14 | test-strategy-rules/scan_test_pollution `--root . --diff-only` | 0 | 2.83 | 2.90 | 60 |
| T15 | test-strategy-rules/scan_test_pollution `--root .` 全量 | 1 | 3.69 | 3.76 | 12500 |
| T16 | context-recovery-rules/archive_project_current `--check` | 0 | **0.04** | 0.04 | 67 |
| T17 | code-style-consistency-rules/static_owner_router `--root .` | 0 | 0.08 | 0.08 | 0（空转） |
| T18 | micro-function-rules/micro_cli `check --root .` | 0 | 0.09 | 0.09 | 0（SKIP） |
| T19 | artifact-delivery-gate-rules/validate_engineering_docs `--doc <6-review> --profile style_regression --root .` | 1 | 0.21 | 0.21 | 1812 |
| T20 | write/check_punctuation `--lang zh <6-review>` | 0 | 0.09 | 0.09 | 16 |
| T21 | goal-loop-rules/check_completion_marker `--text "TASK-001 已完成…" --marker 已完成` | 0 | 0.07 | 0.07 | 113 |
| T22 | pojia/query_index `--stats` | 0 | 0.07 | 0.07 | 406 |
| T23 | package-structure-rules/placement_catalog `guide` | 0 | 0.11 | 0.11 | 33459 |
| T24 | package-structure-rules/placement_catalog `render --all` | 0 | 0.11 | 0.11 | 37777 |
| T25 | swag-openapi-maintainer-rules/validate_openapi_yaml `--swag-dir .` | 1 | 0.13 | 0.13 | 425 |
| T26 | implementation-planning-rules/check_plan_readiness `--tier S2 <6-review>` | 2 | 0.07 | 0.07 | 0（参数误用，见 10.3） |
| T27 | session-handoff-rules/validate_handoff_packet `<6-review>` | 1 | 0.08 | 0.09 | 54 |
| T28 | skill-dictionary/generate_dictionary `--check`（非 skill 目录，对照组） | 0 | 0.26 | 0.26 | 94 |

### 4.1 耗时分布解读

| 区间 | 入口 | 含义 |
| --- | --- | --- |
| ≤ 0.22 秒 | T02 T04 T05 T07 T08 T09 T10 T11 T13 T16 T17 T18 T19 T20 T21 T22 T23 T24 T25 T26 T27 T28 | 解释器启动占主导（约 0.07–0.09 秒），业务耗时接近 0 |
| 0.8–3.8 秒 | T01 T12 T14 T15 | 需要遍历 git 变更集或做符号分析 |
| ≥ 5 秒 | T03 T06 | 全量扫描 2600+ 文件，逼近 10 秒超时上限 |

**解释器启动成本结论**：CPython 3.14 在本机空载启动约 0.07 秒，占 A 档入口耗时的 60%–90%。因此在 10 秒预算内，**决定能不能装的是扫描范围而不是脚本复杂度**。

## 五、三档判据

| 档位 | 硬条件（全部满足才入档） |
| --- | --- |
| **A 档** | ① 入口只读（静态复核无写入路径）；② 参数可完全由 `{repo_root}`（即 `--root {repo_root}` / `--diff-only`）或命令行常量决定，不依赖变更集内容、具体文件路径、知识库根；③ 无网络、无凭据、无交互；④ 实测耗时 ≤ 10 秒且留有余量；⑤ stdout ≤ 1KB；⑥ 退出码即可判定结论 |
| **B 档** | 有只读入口且形态合适，但至少一项不满足：参数需运行时上下文（具体文档、交接包、计划文件、变更集）、需要 `{repo_root}` 以外的路径（知识库根）、输出体量过大（≥ 30KB）、依赖特定项目形态导致空转 |
| **C 档** | 无可装载入口：无入口、需网络/凭据/第三方服务、需浏览器或办公套件、必然写文件、需业务产物作为输入、或结论只能由 AI 判断给出 |

阈值理由：超时上界取约束值 10 秒，A 档额外要求余量；stdout 阈值取 1KB，因为超过该量级的内容会显著挤占上下文，与「自举型 stdout 必须为空」的设计意图冲突。

## 六、A 档：10 个可直接装载的 skill

| # | skill | 可用入口 | 建议命令（{repo_root} 为项目根） | 实测 |
| --- | --- | --- | --- | --- |
| 1 | comment-rules | `scripts/check_function_header.py` | `--root {repo_root} --diff-only` | 0.12s / 61B / rc0 |
| 2 | common-util-rules | `scripts/check_hardcode_constants.py` | `--root {repo_root} --diff-only` | 0.22s / 49B / rc0 |
| 3 | knowledge-flow | `scripts/check_credential_placement.py` | `--root {repo_root} --diff-only` | 0.13s / 63B / rc0 |
| 4 | code-change-finalization-gate-rules | `scripts/description_audit.py` | `--root {repo_root}` | 0.12s / 207B / rc0 |
| 5 | git-collaboration-rules | `scripts/code_rules_gate.py` | `--root {repo_root} --diff-only` | 0.81s / 370B / rc0 |
| 6 | test-strategy-rules | `scripts/scan_test_pollution.py` | `--root {repo_root} --diff-only` | 2.83s / 60B / rc0 |
| 7 | context-recovery-rules | `scripts/archive_project_current.py` | `--check` | 0.04s / 67B / rc0 |
| 8 | goal-loop-rules | `scripts/check_completion_marker.py` | `--text "<worker 输出>" --marker "<标记>"` | 0.07s / 113B / rc0 |
| 9 | hook-framework-rules | `scripts/hooks/bootstrap_sync.py` | 现役 SessionStart 处理器，已在生产运行 | 未复测（见 10.4） |
| 10 | pojia | `scripts/query_index.py` | `--stats` / `--keyword <词>` | 0.07s / 406B / rc0 |

### 6.1 落地前置条件（A 档不等于可以立刻装）

| skill | 前置条件 | 依据 |
| --- | --- | --- |
| comment-rules | 必须带 `--diff-only`。全量模式基线未清零：PASS 1358 / INVALID 84 / MISSING 1040，直接装会常态 rc=1 | T01 vs T02 |
| common-util-rules | 必须带 `--diff-only`。全量 1053 处违例、388KB 输出 | T03 vs T04 |
| knowledge-flow | 必须带 `--diff-only`。全量 6.43 秒已吃 66% 超时预算 | T06 vs T07 |
| git-collaboration-rules | 该入口是**聚合门禁**（内含 HEADER / CREDENTIAL / HARDCODE / MICRO / PLACEMENT / DICTIONARY 六个子门禁），装进 Hook 相当于把提交门禁提前到会话边界；需确认产品意图是否接受 | T12 输出 |
| test-strategy-rules | A 档中耗时最长（2.83 秒）。全量模式 82 条基线违例，不可用 | T14 vs T15 |
| goal-loop-rules | 依赖「worker 输出文本」这一输入，需由 hook 侧把目标文本落到固定位置，或直接由 `--text` 传入 | T21 |
| hook-framework-rules | 已占用唯一处理器位；新增处理器要注意「自举处理器必须 stdout 为空」的硬约束 | hooks.json 现状 |
| pojia | 能力合格但**语义弱**：它是查询工具，Hook 里没有触发它的合理时机，登记前先想清楚用途 | T22 |

**这 10 个里真正「开箱即用」的是 7 个**（去掉需裁剪的 git-collaboration-rules、需产品裁决用途的 pojia、需输入接线的 goal-loop-rules）。

### 6.2 未采用的实现路径

- 未采用「全部入口统一挂一个聚合 Hook」：A 档入口耗时合计约 4.5 秒（不含自检型），已接近 5 秒现有超时；集中挂载会让单个慢入口拖垮整轮。
- 未采用「给每个门禁加 --quiet 抑制输出」：需要改 4–6 个脚本的现有输出契约，属跨 skill 改造，超出本轮盘点范围。

## 七、B 档：13 个改造后可装的 skill

| # | skill | 入口 | 阻塞点 | 改造方向 |
| --- | --- | --- | --- | --- |
| 1 | artifact-delivery-gate-rules | `validate_engineering_docs.py` | 需要 `--doc <具体文档>` + `--profile <档位>`，「本轮改了哪份文档」是 Hook 拿不到的运行时信息 | 改为 `--diff-only` 语义，或在 `MINIMAX_HOOKS_DATA` 约定「待校验文档清单」文件 |
| 2 | code-style-consistency-rules | `static_owner_router.py` | 依赖 `--changed`（变更集）；无参数时静默空转、rc=0、0 字节输出，会把「没检查」误报成「通过」 | 无变更集时应 SKIP 并给非 0 退出码，或直接接 git diff |
| 3 | micro-function-rules | `micro_cli.py` | 当前仓库无 `go.mod`，门禁自判 SKIP 且 0 字节输出，同上风险 | 仅 Go 项目有意义，建议按项目类型条件装载 |
| 4 | package-structure-rules | `placement_catalog.py` | 只读子命令输出 33–37KB（1046 / 377 行），远超上下文可接受量 | 用 `query --artifact` 精确查询，或加 JSON 摘要模式 |
| 5 | swag-openapi-maintainer-rules | `validate_openapi_yaml.py` | 需 `--swag-dir`，本仓库无 `swag/openapi.yaml`，实测 rc=1 且 stderr 有 4 行日志 | 业务仓库专用门禁，按项目条件装载 |
| 6 | implementation-planning-rules | `check_plan_readiness.py` | 需要计划文档路径；`--tier` 只有 `full/lite` 两档 | 用 `--tier lite` + 固定计划文件名约定 |
| 7 | session-handoff-rules | `validate_handoff_packet.py` | 需要交接包 JSON 路径 | 在 `MINIMAX_HOOKS_DATA` 侧约定固定文件名 |
| 8 | write | `check_punctuation.py` | 需要具体文件路径；`--fix` 会写文件 | 接 diff-only 语义（当前无此参数），或只校验暂存区文件 |
| 9 | doubao-creative-drama | `check_storyboard_output.py` / `check_seedance_output.py` | 需要分镜 / 视频产物文件 | 属创作流水线末端产物校验，时机不在 Hook 边界 |
| 10 | doubao-creative-video | `validate_storyboard.py` | 需要故事板文件与大量时长参数 | 同上 |
| 11 | frontend-ui-visual-rules | `search.py` / `design_system.py` | 依赖 data 库；`--persist` 会写文件 | 去掉 persist 后可作为只读查询，需实测确认 |
| 12 | skill-absorption-rules | `env-bootstrap-check.py` | 有 `--check / --dry-run` 只读路径，但同时含 `shutil.*` 与写文件语句，**本轮未实测** | 先逐分支复核 `--check` 路径是否真的不落盘 |
| 13 | manual-testcase-delivery-rules | `check_testcase_echo.py` | 需要 `path` 位置参数与 `--contract` | 需约定文件位置 |

## 八、C 档：41 个不具备装载条件的 skill

| 类别 | 数量 | skill | 判定依据 |
| --- | --- | --- | --- |
| 需要网络 / 凭据 / 外部服务 | 11 | tapd-openapi、tapd-cli、crypto-quant-analysis__skillhub、crypto-price__skillhub、100-indicators-analysis__skillhub、ip__skillhub、github-repo-env-config、metersphere-api-import、imagegen、browser-use-cloud-rules、free-api-50__skillhub | Hook 无权发起外部副作用；凭据不能进 Hook 环境 |
| 必然写文件 / 有删除动作 | 12 | xiaoshuo、pptx、agent-runtime-recovery-rules、charset-fix__skillhub、codex-custom-models、continuous-code-quality-supervisor-rules、deploy-upload-artifact-cleanup、parallel-task-dispatch-rules、project-memory-rules、video-summary、weekly-report-merge、work-report-summary-rules | 全部入口都是写路径；部分含 `shutil.rmtree` / `os.remove` |
| 需浏览器 / 办公套件 / 媒体工具 | 2 | frontend-design（31 入口，需 demo 站点与 base-url）、game-asset-production-handoff-rules（需位图输入输出） | 外部运行环境不可用 |
| 需真实磁盘或挂载状态 | 2 | unclecheng-garbage-cleanup-master__skillhub、gdrive-junction-mount | 需真实磁盘/挂载状态 |
| 无脚本入口（仅 assets 或参考型脚本） | 14 | browser-session-automation-rules、cryptocurrency-data-api__skillhub、golang__skillhub、hyperliquid__skillhub、reasoning-summary-structure-rules、shell__skillhub、ssh-server-ops-rules、ubuntu-wsl-system-cleanup__skillhub、window-scoped-capture、windows-encoding-rules、windows-powershell-environment-rules、wsl-chrome-cdp__skillhub、wsl-powershell__skillhub、wsl-windows-bridge__skillhub | 有脚本文件但无 argparse / `__main__` 入口 |

合计 11 + 12 + 2 + 2 + 14 = **41**。

## 九、64 个含脚本 skill 全量清单

「脚本」为该 skill 目录内脚本文件总数，「入口」为具备 argparse 或 `__main__` 的脚本数，「写险」为入口中静态命中写入线索的数量。

| # | skill | 类型 | 脚本 | 入口 | 写险 | 档 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | frontend-design | local | 318 | 31 | 7 | C |
| 2 | xiaoshuo | local | 11 | 11 | 8 | C |
| 3 | pptx | local | 15 | 9 | 6 | C |
| 4 | crypto-quant-analysis__skillhub | hub | 8 | 8 | 1 | C |
| 5 | knowledge-flow | local | 8 | 6 | 4 | **A** |
| 6 | skill-absorption-rules | local | 7 | 5 | 5 | B |
| 7 | code-change-finalization-gate-rules | local | 15 | 4 | 2 | **A** |
| 8 | micro-function-rules | local | 17 | 4 | 2 | B |
| 9 | pojia | local | 4 | 4 | 3 | **A** |
| 10 | tapd-openapi | local | 4 | 4 | 4 | C |
| 11 | test-strategy-rules | local | 4 | 4 | 4 | **A** |
| 12 | frontend-ui-visual-rules | local | 4 | 3 | 2 | B |
| 13 | game-asset-production-handoff-rules | local | 3 | 3 | 1 | C |
| 14 | goal-loop-rules | local | 4 | 3 | 1 | **A** |
| 15 | imagegen | local | 3 | 3 | 3 | C |
| 16 | artifact-delivery-gate-rules | local | 3 | 2 | 2 | B |
| 17 | doubao-creative-drama | local | 2 | 2 | 0 | B |
| 18 | git-collaboration-rules | local | 13 | 2 | 1 | **A** |
| 19 | github-repo-env-config | local | 2 | 2 | 0 | C |
| 20 | hook-framework-rules | local | 14 | 2 | 1 | **A** |
| 21 | unclecheng-garbage-cleanup-master__skillhub | hub | 2 | 2 | 2 | C |
| 22 | 100-indicators-analysis__skillhub | hub | 1 | 1 | 1 | C |
| 23 | agent-runtime-recovery-rules | local | 2 | 1 | 1 | C |
| 24 | browser-use-cloud-rules | local | 2 | 1 | 0 | C |
| 25 | charset-fix__skillhub | hub | 1 | 1 | 0 | C |
| 26 | code-style-consistency-rules | local | 1 | 1 | 0 | B |
| 27 | codex-custom-models | local | 1 | 1 | 1 | C |
| 28 | comment-rules | local | 3 | 1 | 0 | **A** |
| 29 | common-util-rules | local | 3 | 1 | 1 | **A** |
| 30 | context-recovery-rules | local | 2 | 1 | 1 | **A** |
| 31 | continuous-code-quality-supervisor-rules | local | 1 | 1 | 1 | C |
| 32 | crypto-price__skillhub | hub | 1 | 1 | 1 | C |
| 33 | deploy-upload-artifact-cleanup | local | 2 | 1 | 1 | C |
| 34 | doubao-creative-video | local | 1 | 1 | 0 | B |
| 35 | free-api-50__skillhub | hub | 2 | 1 | 0 | C |
| 36 | implementation-planning-rules | local | 1 | 1 | 0 | B |
| 37 | ip__skillhub | hub | 1 | 1 | 0 | C |
| 38 | manual-testcase-delivery-rules | local | 2 | 1 | 0 | B |
| 39 | metersphere-api-import | local | 3 | 1 | 0 | C |
| 40 | package-structure-rules | local | 1 | 1 | 0 | B |
| 41 | parallel-task-dispatch-rules | local | 1 | 1 | 1 | C |
| 42 | project-memory-rules | local | 1 | 1 | 1 | C |
| 43 | session-handoff-rules | local | 1 | 1 | 0 | B |
| 44 | swag-openapi-maintainer-rules | local | 1 | 1 | 0 | B |
| 45 | tapd-cli | local | 1 | 1 | 0 | C |
| 46 | video-summary | local | 1 | 1 | 1 | C |
| 47 | weekly-report-merge | local | 1 | 1 | 0 | C |
| 48 | work-report-summary-rules | local | 3 | 1 | 1 | C |
| 49 | write | local | 2 | 1 | 1 | B |
| 50 | browser-session-automation-rules | local | 3 | 0 | 0 | C |
| 51 | cryptocurrency-data-api__skillhub | hub | 4 | 0 | 0 | C |
| 52 | gdrive-junction-mount | local | 1 | 0 | 0 | C |
| 53 | golang__skillhub | hub | 1 | 0 | 0 | C |
| 54 | hyperliquid__skillhub | hub | 3 | 0 | 0 | C |
| 55 | reasoning-summary-structure-rules | local | 1 | 0 | 0 | C |
| 56 | shell__skillhub | hub | 1 | 0 | 0 | C |
| 57 | ssh-server-ops-rules | local | 2 | 0 | 0 | C |
| 58 | ubuntu-wsl-system-cleanup__skillhub | hub | 2 | 0 | 0 | C |
| 59 | window-scoped-capture | local | 1 | 0 | 0 | C |
| 60 | windows-encoding-rules | local | 1 | 0 | 0 | C |
| 61 | windows-powershell-environment-rules | local | 2 | 0 | 0 | C |
| 62 | wsl-chrome-cdp__skillhub | hub | 1 | 0 | 0 | C |
| 63 | wsl-powershell__skillhub | hub | 1 | 0 | 0 | C |
| 64 | wsl-windows-bridge__skillhub | hub | 2 | 0 | 0 | C |

## 十、未实测与风险声明

### 10.1 只做静态分档的入口

142 个入口中，本轮真实执行 28 个（19.7%）。未实测的 114 个分两类：

| 类型 | 数量 | 未实测原因 |
| --- | --- | --- |
| 含写入线索 | 75（二次复核后） | 用户规则明确禁止盲跑写文件脚本；含 `cleanup_pycache.py`（会删 pycache）、`archive_project_current.py --apply`、`hook_loader.py --apply`，以及任何含 `--fix` / `--apply` / 写文件调用的入口一律不执行 |
| 只读但需外部输入 | 约 39 | 需要具体业务文件（pptx / 分镜 / 交接包 / 计划文档）、需要网络凭据、或需要特定项目形态 |

### 10.2 明确的禁用清单（本轮与后续都不得盲跑）

- `test-strategy-rules/scripts/cleanup_pycache.py`（删除 `__pycache__`）
- `context-recovery-rules/scripts/archive_project_current.py --apply`（改写 `PROJECT_CURRENT.md` 与 `PROJECT_HISTORY.md`）
- `hook-framework-rules/scripts/hook_loader.py --apply`（改写 `~/.minimax/hooks.json`）
- `artifact-delivery-gate-rules/scripts/check_punctuation.py --fix` 与 `write/scripts/check_punctuation.py --fix`（原地改文件）
- `skill-absorption-rules/scripts/env-bootstrap-check.py --fix`
- `frontend-design/scripts/_apply_motion_language.py --apply`

### 10.3 一处实测数据需要更正

T26 用 `--tier S2` 调用 `check_plan_readiness.py` 得到 rc=2，这是**本轮参数误用**（该参数只接受 `full` / `lite`），不是脚本缺陷。该入口真实耗时用 `--tier lite` 重测应在同一量级（0.07 秒），但本文档不把未重测的数字写成结论——**T26 的 0.07 秒只代表「参数校验失败路径」的耗时**。

### 10.4 未复测的 A 档入口

`hook-framework-rules/scripts/hooks/bootstrap_sync.py` 是唯一现役 Hook 处理器，运行会同步 `~/.minimax/hooks.json`，属写入行为，本轮只读盘点**不执行它**。它在 A 档的依据不是实测，而是「已在生产环境运行中」这一事实证据。

### 10.5 一个需要治理的重复资产

`write/scripts/check_punctuation.py` 与 `artifact-delivery-gate-rules/scripts/check_punctuation.py` **完全一致**（同 md5 `cca6439447c095bfd030f4c87f2e7eda`、同为 419 行）。同一份门禁脚本维护两份，任何一侧修改都会产生静默漂移。本轮只记录，不合并（合并属跨 skill 改造）。

## 十一、遗留项

| ID | 事项 | 依据 | 建议下一步 |
| --- | --- | --- | --- |
| F1 | 前序会话的「55 个」口径无法完整复核 | 原会话未保存中间数据 | 今后扫描先落盘 JSON，再写结论 |
| F2 | 首轮写入线索的子串匹配产生 1 处误判（scan_test_pollution） | 2.1 节 | 把「命中行人工复读」固化为盘点步骤 |
| F3 | `hooks.json` 的 handler 字段 schema 未逐字段验证 | 本轮只读现状（1 个处理器、timeout 5） | 若真要新增 Hook，先读 `hook-framework-rules` 的 spec |
| F4 | 45 个 hub skill 的来源与更新机制未盘点 | 本轮只数了「15 个含脚本」 | 单独做一次 marketplace 侧盘点 |
| F5 | `check_punctuation.py` 双份拷贝 | 10.5 | 收为单一来源，另一处改为调用 |
| F6 | `static_owner_router` / `micro_cli` 空转时 rc=0 且 0 字节输出 | T17 / T18 | 空转应与「通过」区分，否则接入 Hook 会产生假绿灯 |

## 附：可复现命令

        # 盘点（脚本落在 D:/tmp，收口后清理）
        cd '/d/谷歌云盘/luode-skills'
        PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B D:/tmp/hook_audit_scan.py > D:/tmp/hook_audit_scan.json

        # 单个入口实测（示例）
        PYTHONIOENCODING=utf-8 C:/Python314/python.exe -B comment-rules/scripts/check_function_header.py --root . --diff-only
