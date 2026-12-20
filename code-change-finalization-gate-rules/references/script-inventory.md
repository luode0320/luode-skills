# scripts 清单与调用契约

> 归属 owner：`code-change-finalization-gate-rules`。
> 本文件从 `code-change-finalization-gate-rules/SKILL.md` 的《scripts 清单与调用契约》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

本 skill 的脚本位于 `scripts/`，由 `scripts/review.sh` 作为对外入口统一调度；除 `description_audit.py` 可独立运行外，其余脚本由 `review.sh` 内部调用，不单独直接执行。

| 脚本 | 触发时机 | 输入 | 输出 | 失败处置 |
|---|---|---|---|---|
| `scripts/review.sh` | 显式代码审核；本轮改动需 OCR 逐文件证据时 | worktree（默认）/ commit <引用> / range <基线> <终点> / code <路径>... / snippet；verify 从标准输入读 JSON Lines | 审核范围的规则、条款、核对事实与结论；verify 通过时输出 [ocr-evidence-ok] | 退出码 2 表示审核范围无法确定，先按 references/requested-review.md 修正范围参数；证据未通过时按 Critical/High/Medium 分级处理 |
| `scripts/load_review_rules.py` | 由 review.sh 在确定审核范围后调用 | 审核范围的文件路径列表（标准输入） | 每个文件命中的 OCR 规则正文与规则路径 | 规则未命中时输出空规则集，按 references/ocr-review/rule-path-map.md 确认路径映射 |
| `scripts/check_review_evidence.py` | review.sh verify 阶段调用，复核逐文件证据 | 原审核参数或 -- <已确认路径>... | 逐文件证据校验结果，通过时输出 [ocr-evidence-ok] | 证据缺失或与当前快照不一致时重新采集快照并重审，不得跳过 |
| `scripts/review_scope_input.py` | 由 review.sh 解析 NUL 分隔的审核范围时调用 | Git 输出的 NUL 分隔路径 | 可安全显示的路径列表（控制字符已转义） | 路径含控制字符时按转义后的显示值核对，避免路径伪装 |
| `scripts/review_snapshot.py` | 生成可复核快照（工作树与 Git 版本两套） | 审核范围、路径、片段与已加载规则 | 快照 JSON，含内容摘要、编码与首行 | 快照与受审版本不一致时重新生成，不复用旧快照 |
| `scripts/review_snapshot_content.py` | 快照采集内部调用 | 文件字节流 | 内容摘要、UTF-8 状态与可选首行 | 编码无法识别时按 errors=replace 处理并在证据中标注 |
| `scripts/review_snapshot_git.py` | 快照采集内部调用 | 仓库路径与 Git 对象 | 受审版本的 Git 对象与索引记录 | 对象缺失时回退工作树读取，并说明版本差异 |
| `scripts/review_snapshot_worktree.py` | 快照采集内部调用 | 仓库相对路径 | 类型、摘要与首行字节的十六进制表示 | 目标是仓库外链接时拒绝读取，保持只读边界 |
| `scripts/description_audit.py` | 本轮改动涉及 skill 的 description、触发覆盖或边界覆盖时 | --root（仓库根，默认取脚本上级）、--json（JSON 报告路径）、--show-hits（逐项展开命中词）、--selftest（只跑解析自检） | 长度分档、触发与边界覆盖、三维得分摘要；--json 时落盘 JSON 报告 | 缺 description、缺触发、缺边界或占位式描述任一非空时退出码为 1；边界弱档不阻断；解析异常先跑 --selftest 定位是解析层还是数据层 |
| `scripts/description_audit_collect.py` | 被 description_audit.py 调用 | skill 目录名 | 本地口径 skill 列表与同步件排除原因 | 排除口径按目录名判定（__skillhub 后缀或 skill_数字），不依赖路径 |
| `scripts/description_audit_rules.py` | 被 description_audit.py 调用 | front matter 文本 | 归一化 description、长度分档、触发与边界命中词 | 解析异常先跑 python scripts/description_audit.py --selftest，失败数非 0 时先修解析层 |

调用链：`review.sh` 采集范围后调用 `load_review_rules.py` 加载规则，`verify` 阶段调用 `check_review_evidence.py` 复核证据；快照由 `review_snapshot.py` 编排，`review_snapshot_git.py` 与 `review_snapshot_worktree.py` 共同依赖 `review_snapshot_content.py`。`description_audit.py` 依赖 `description_audit_collect.py` 与 `description_audit_rules.py`，与 OCR 审核链路互不依赖。

命令示例：

```bash
# OCR 逐文件证据：采集范围并复核
bash scripts/review.sh worktree
bash scripts/review.sh verify < evidence.jsonl

# description 审计：先跑解析自检，再审计全仓并落盘 JSON
python scripts/description_audit.py --selftest
python scripts/description_audit.py --root . --json description-audit.json
```

## 代码规则子门禁（跨 skill 聚合入口）

代码实现基线七规则的机器强制点由 `git-collaboration-rules/scripts/code_rules_gate.py` 聚合，
它是 `git-collaboration-rules/scripts/pre_commit_gate.sh` 第 8 步的内部实现，
**不是**本 skill 的对外入口，收口时按下列子门禁逐项取结论：

| 子门禁 | 脚本 | 判定口径 | 失败处置 |
|---|---|---|---|
| HEADER | `code-conventions-rules/scripts/check_function_header.py` | 函数头 `[参数]`/`[返回]`/`最近修改时间` 三要素齐备且顺序正确 | `HEADER: FAIL` 即阻断 |
| HARDCODE | `code-conventions-rules/scripts/check_hardcode_constants.py` | 重复业务字面量、map 硬编码解析 | `HARDCODE: FAIL` 即阻断；只判定含中文的业务字面量，纯英文枚举需人工复核 |
| PLACEMENT | `package-structure-rules/scripts/placement_catalog.py check` | 目录落点与依赖方向 | `PLACEMENT: FAIL` 即阻断；只在代码项目仓库运行 |
| TEST-COMPANION（提示级） | `git-collaboration-rules/scripts/check_test_companion.py` | 本轮有业务源码改动却未新增或修改任何测试文件 | 结论为 `HINT`，只提示不阻断；纯重构、配置或文档改动可忽略，功能改动须补单测并在收口结论写明测试文件与真实运行结果 |

业务函数结构（单一职责、单文件与函数行数阈值、参数与返回值数量上限、结构体收敛与浅封装拦截）当前没有独立机器门禁脚本，按 `code-conventions-rules` 的「可读性与结构清晰度」与 `package-structure-rules/references/structure-general.md` 的「代码分解与目录内聚规则（强制）」人工核验并在收口证据中写明依据；不得据聚合门禁 PASS 推断该项已通过。

聚合器退出码：0 全部通过（含仅有提示级结论的情形）、1 存在违规子门禁。子门禁「不适用」按 `SKIP` 处理并在输出中说明原因，
带 `hint_only` 标记的子门禁退出码 1 归一化为 `HINT`，只在报告中展示、不参与阻断，不得据此推断该项规则已通过。

```bash
python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only
```
