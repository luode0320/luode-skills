# 案例：worktree 规则吸收两个 using-git-worktrees 源（2026-12-14）

> 归属 owner：`skill-absorption-rules`。记录本 skill 的一次外部吸收全过程，供下次吸收对照。

## 1. 触发与来源

用户新增两个 skill 并要求吸收进既有 worktree skill：`using-git-worktrees`（宿主平台安装）与 `using-git-worktrees-from-superpowers`（source: obra/superpowers）。

两个源与本地 `git-worktree-rules` 的定位差异：本地管的是**落点、分支前缀、忽略规则、生命周期、跨会话隔离与合回**；两个源管的是**创建前隔离自检、依赖准备、基线验证**。本地强于源，源强于本地的地方集中在「准备阶段」，因此是互补而非覆盖。

## 2. 裁决要点

- 源里「目录选择优先级」与「目录缺失时问用户」两条被拒绝：本地硬规则 1 已固定落点为项目根 `worktree/` 子目录，源的选择逻辑会与本地硬规则直接冲突。
- 源里「创建失败就回退到当前目录就地工作」被改写后吸收：就地工作等于放弃隔离，与本地第 6 条硬规则相反。改为「停下并报告」。
- 源的「check-ignore 校验」判为保留本地：本地 §1.2 已有且更强，明确落地在被开 worktree 的那个项目而非本仓库。
- 源的外部工作流集成（brainstorming / executing-plans 等）整体拒绝：外部专属形态，不迁移。

## 3. 净增体积与整理去重

统计口径：同一文件集合（`SKILL.md` + `agents/openai.yaml` + 5 个核心 reference），换行统一按 LF 归一后比较，避免 CRLF 漂移干扰结论。

| 项 | 吸收前 | 吸收后 | 变化 |
|---|---|---|---|
| `SKILL.md` | 11753 字节 / 189 行 | 13248 字节 / 199 行 | +1495 字节（+12.7%），行数仍 < 200 |
| `agents/openai.yaml` | 1225 字节 | 1656 字节 | +431 字节（补归属确认与基线验证） |
| `references/isolation-precheck-and-baseline.md` | 不存在 | 6007 字节 / 103 行 | 新增 |
| `references/isolation-and-merge-back-workflow.md` | 不存在 | 4225 字节 / 60 行 | 新增（从 SKILL.md 拆出） |
| `references/isolation-troubleshooting.md` | 不存在 | 2123 字节 / 29 行 | 新增（从 troubleshooting.md 拆出） |
| `references/concurrent-branch-isolation.md` | 6436 字节 | 6165 字节 | -271 字节（迁移协议收敛为指针） |
| `references/merge-back-protocol.md` | 4017 字节 | 4102 字节 | +85 字节（项数口径修正） |
| `references/troubleshooting.md` | 7072 字节 | 7858 字节 | +786 字节（新增专项排查指引与 references） |
| **合计** | **30503 字节** | **45384 字节** | **+14881 字节（+48.8%）** |

完整整理动作清单见 `../workbuddy-absorption-map.md` 的「吸收伴随的存量整理」。

新增内容主体落在独立 reference，SKILL.md 正文只保留触发条件、命令与指针，避免吸收把主文件撑大。SKILL.md 最终 199 行，目录内每个 reference 均在 200 行内。

净增体积高于吸收前基线，但增量集中在 3 个新增 reference，SKILL.md 正文仅 +12.7% 且行数达标；整理动作同期完成（判定矩阵与迁移协议各收敛为单一权威），不属于「只增不减」。

## 4. 验证方式

- 契约测试：新增 `test/git-worktree-rules/isolation_precheck_contract_test.py`，锁定隔离自检命令、子模块守卫、权限失败禁止就地继续、依赖准备表与基线验证口径。
- 场景测试：新增 `test/git-worktree-rules/isolation_precheck_scenario_test.py`，在临时 Git 仓库内真实复现普通检出、链接 worktree、子模块三种位置，断言隔离判定结果。
- 真实 Git 实测：Git 2.56.1 下验证隔离判定必须比较绝对路径（`--path-format=absolute`），并验证在链接 worktree 内再建 worktree 时 Git **不报错、返回成功**，但落点为已有 worktree 的下一层，既违反落点硬规则又构成重复隔离——这是「已在隔离中不重复创建」规则的真实技术依据。
- 既有 `test/git-worktree-rules` 全量用例保持通过，硬规则数量断言随本轮结构调整同步更新。

## 5. 可复用结论

1. 外部 skill 与本地 skill 定位不同时，先按职责切分再逐条裁决，能避免把源的低价值形式（询问落点、报告模板）误当成增量吸收。
2. 源里带「失败就降级继续」的条款要逐条对照本地红线，改写后再吸收，不能原样搬入。
3. 吸收必须与存量整理同一次落盘完成，否则 SKILL.md 双份矩阵这类重复会随增量一起固化。
4. 拆分独立主题块时，拆出的文件与主文件之间会立刻产生新的重复与失效引用；下沉表格时要把「表格在哪」写清，下游只留指针。
5. 「降级继续」类条款要逐条对照本地红线改写后吸收，不能原样搬入。
6. 复用他人隔离区前必须确认归属，否则会把两个会话的改动混进同一工作区。