---
name: git-collaboration-rules
description: '【强制触发】当前轮用户消息出现 Git 协作动作即触发，含显式关键词与隐式语义；用户要求创建 Git worktree、开隔离工作区并行开发、隔离分支做并行任务，或检测到用户正在使用的主分支已被另一个会话推进、出现非本会话产生的提交或脏文件时，同样按本 Skill 的 Worktree 规则处理；检测到同一项目/分支存在其他会话、收到跨会话协作通知，或需要多会话同分支协作及新建同分支协助会话时，按同分支多会话协作规则处理。边界：只负责本轮 Git 协作的执行闭环与证据留痕，以及 worktree 的落点、分支前缀、忽略规则、创建、隔离自检、独立会话承载、跨会话隔离与合回清理，同分支多会话协作的写集、通知与闸门例外；不代替并行任务调度裁决，不代为放行推送；本地提交与推送仍以当轮显式授权为前提，缺少授权时停在「已改动未提交」，不得以惯例或任务收尾为由写历史。'
---

# Git 协作规则（最小闭环版）

## 0. 触发与授权（强制）

- 触发：当前轮用户消息包含 Git 协作关键词或等价语义时自动触发；新会话与普通轮次使用同一触发口径。口语与缩写同样判命中：`提交git`、`git提交`、`commit下`、`push下`、`提一下`、`交一下`、`推一下`、`拉一下`、`同步代码`。
- 语义触发扩展：提交、推送、拉取、合并、变基、暂存、查看状态、查看差异、查看提交记录，以及“把改动交了”“同步到远端”等语义等价表达均视为 Git 协作。
- 多会话触发扩展：检测到同一项目/分支存在其他会话、收到跨会话协作通知，或用户要求多会话同分支协作、新建同分支协助会话时，按 1.3 执行，不要求当前轮出现 Git 关键词。
- 授权边界：授权只基于当前轮，不得继承历史轮次；`status/diff/log` 等只读意图只授权对应盘点范围；`commit/push/pull/rebase/merge` 等写历史或同步动作必须由当前轮明确意图授权，未授权时停止；知识库判断、历史指令、已进入 Git 流程或上一轮提交均不构成授权。
- 项目级例外：项目级规则文件显式固化「提交即推送」的项目（如本仓库 `luode-skills`），提交意图默认同时授权推送；以该项目规则文件与其 `references/current-turn-authorization.md` 的项目级例外节为准。
- 未由代理改动的文件默认保护：只有用户当前轮明确表示“一起提交 / 都提交”才允许纳入，并在最终证据中列明。

完整授权契约见 `references/current-turn-authorization.md`。

## 0.1 首条输出与自恢复（强制）

- 命中时先声明命中结论与理由，再进入盘点并给出允许的前置盘点动作；首条只输出命中结论与理由，不产出打卡字段、不登记延迟 gate、不阻断执行；不重复固定行文本或模板格式。
- 未声明命中结论就执行 Git 命令时，停止并先补声明命中结论与理由，再重走盘点。

## 1. 执行短清单（强制按顺序）

1. 盘点工作树、staged、unstaged、untracked 与当前分支；出现批量“已暂存删除但文件仍在”时，先按 `references/staged-review-and-evidence.md` 的「索引漂移前置核对」恢复索引并重新盘点。
2. 按 `references/commit-scope-and-clean-tree.md` 冻结业务提交范围和清空目标。
3. 每次提交前按 `references/staged-review-and-evidence.md` 对当前 staged 改动完成基础代码核查与基础验收。
4. 代码项目按 `references/baseline-compile-gate.md` 跑通最基本编译，未通过不得进入 commit。
5. 设定合规提交标题。
6. 按 `references/pre-post-gates.md` 执行 pre gate。
7. 执行 `git commit`，正文使用真实换行，禁止字面量 `\n`。
8. 按 `references/pre-post-gates.md` 执行 post gate，失败时修正当前提交。
9. 用户目标为“提交 git”时按业务目标循环，直到 `git status --short` 为空或出现明确阻断。
10. 按证据模板列出本轮所有 commit、核查范围、编译结果、验证结果、放行文件和阻断项。

## 1.0 代码项目最基本编译闸门（新增，强制）

- 判定为代码项目时，提交前必须真实执行对应编译入口并取得退出码 0；任一入口失败、超时或所需工具链缺失，一律阻断本次提交。
- 编译通过只证明“能编译”，不得据此宣称功能已验证可用；功能、接口和页面验证仍由测试类 skill 负责。
- 判定口径、按语言选择入口、超时、跳过与等价回退细则见 `references/baseline-compile-gate.md`。

## 1.1 脚本查找与缺失回退（强制）

脚本归属、查找优先级、pre/post 检查和等价回退均由 `references/pre-post-gates.md` 定义。现有 `scripts/pre_commit_gate.sh` 与 `scripts/post_commit_gate.sh` 保持本 Skill 所有，不迁移、不复制。

## 1.2 Worktree 规则（强制，按需读取）

> 触发条件：用户要求为项目创建 Git worktree、开隔离工作区并行开发、隔离分支做并行任务；或检测到用户正在使用的主分支已被另一个会话推进、出现非本会话产生的提交或脏文件。触发只启动只读准备，**不构成创建授权**：每次新增 worktree 均须按规则 8 取得用户明确确认。

| # | 硬规则 | 具体口径 |
|---|---|---|
| 1 | 落点固定 | 新 worktree 一律创建在**当前项目根目录的 `worktree/` 子目录**下，目录名即 worktree 名 |
| 2 | 分支前缀 | 新分支一律使用 `worktree/` 前缀，分支名建议 `worktree/<worktree名>` |
| 3 | 忽略规则 | 被开 worktree 的那个项目 `.gitignore` 必须包含 `worktree/` |
| 4 | 生命周期 | 用完必须清理：`git worktree remove` + 删分支 + 定向移除自己的失效注册项（只用定向 `git worktree remove`，禁止用全仓 `git worktree prune` 代替），不遗留注册项与目录 |
| 5 | 跨会话隔离与合回 | 检测到用户正在使用的主分支被另一个未知会话推进时，停止在主工作区继续改动，按规则 8 请求确认创建隔离 worktree，确认后转入隔离并按规则 7 交给独立新会话完成本会话任务；已登记同分支协作 peer 的已知提交按 1.3 例外处理；任务完成且经用户主动确认后，用 squash 语义一次性合回用户主分支 |
| 6 | 隔离自检与失败处置 | 创建前先确认当前是否已在隔离工作区，已在隔离中则确认归属后复用、不重复创建；创建因权限或沙箱失败时停下并报告，不降级为在主工作区就地继续 |
| 7 | 独立会话承载 | 新增 worktree 必须由**独立新会话**承载：该会话的工作目录与 Git 根目录均为这个 worktree。禁止在原会话里继续操作新 worktree |
| 8 | 创建前用户确认 | 每次新增 worktree（含新建分支、复用同名资源、宿主原生创建、快照初始化）前，必须先向用户呈现确认清单并取得用户明确确认，确认后才可创建 worktree 并派发独立新会话；未确认时只做只读准备，不得创建 worktree、不得新建独立会话，清单与处置见 `references/worktree-lifecycle.md` 第 1.5.1 节 |

- 创建前确认（规则 8）：先做只读前置检查与隔离自检，向用户呈现 worktree 名、落点路径、分支名、基点和将新建的独立会话窗口；收到用户本轮明确确认后，才补齐目标项目 `.gitignore`、以 `git worktree add -b worktree/<名> "worktree/<名>" <基点>` 创建并派发独立会话；用户要求创建、规则 5 隔离触发、复用同名资源、快照初始化均不豁免确认。
- 创建后准备：依赖按项目锁文件重新准备，完成编译级与测试级基线验证，**编译通过不等于基线可用**；隔离自检口径见 `references/worktree-lifecycle.md`。
- 跨会话隔离：进入实质执行前记录基线四要素与基线脏文件内容指纹，每次写文件前跑写入前闸门；归属判定矩阵见 `references/worktree-isolation.md`（单一权威），判定只认 Git 事实，宿主会话枚举只作旁证、不得单独触发隔离；本会话派生的子代理写入并入本会话写集；基线存量脏文件不算外来增量，不触发隔离。
- 跨会话隔离例外：已按 1.3 登记的同分支协作 peer 产生的已知提交或写集内增量不触发规则 5 隔离，须按 `references/same-branch-multi-session.md` 判定并更新基线；未知来源、越界或写集重叠仍按规则 5 处理。
- 处理外来改动**禁止**使用 `git stash`、`git reset --hard`、`git clean`；禁止用 `git stash` 搬运他人改动，恢复主工作区文件只用 `git -C <主工作区> restore --source=<基线提交号> --worktree -- <path>`。
- 独立会话：按 `references/worktree-independent-session.md` 新建会话并绑定到该 worktree 绝对路径，完成 Git 层、会话工作目录层、宿主绑定层三层核对才开工；宿主缺少会话派发能力时停下报告，不在原会话降级继续。
- 并发写入：分支已是 `worktree/` 且各有绑定到该 worktree 的独立会话时，允许并发修改**同一个 worktree** 的代码（不同 worktree 天然可并行；同一 worktree 同一文件须显式协调写集）；并发写入不触发规则 5 的跨会话隔离，细则见 `references/worktree-lifecycle.md` 第 2.2 节。
- 同分支协作：同一物理工作区、同一分支的多会话协作及新建同分支协助会话不建 worktree、不切分支，按 1.3 与 `references/same-branch-multi-session.md` 执行；写集互斥、同文件单写者、已知 peer 增量更新基线，未知改动仍按规则 5 处理。
- 合回：按 `references/worktree-merge-back.md` 向用户呈现合回请求并取得主动确认；确认后做前置复验，执行 `git merge --squash worktree/<名>` 并补 commit 落地，push 不在合回授权内；冲突不由 agent 自动裁决，未确认或冲突未裁决时保留 worktree 与分支并标记「已完成待合回」，未合回的成果不得在收口时清掉。
- 复用同名资源：同名分支须同时满足无独有提交（`git log --oneline "refs/heads/worktree/<名>" --not <基点> --` 为空）且提交 ID 等于基点（`git rev-parse "refs/heads/worktree/<名>"` 与 `git rev-parse <基点>` 相同），且按规则 8 取得用户明确确认后，才 `git worktree add "worktree/<名>" "worktree/<名>"` 复用，不用 `-b` / `-B`；同名失效注册项先定向 `git worktree remove "worktree/<名>"`，带 `locked` 字段的先确认归属并获授权后 `git worktree unlock` 再定向移除；清理失效注册项只用定向 `git worktree remove`，禁止用全仓 `git worktree prune` 代替。
- 已有 worktree 对齐：用户要求以某个已有 worktree 的代码为准建新 worktree 时，对齐的是该 worktree 的**工作区快照**（已跟踪修改 + 未跟踪非忽略文件），不是提交；快照迁移是写入目标 worktree 的动作，由绑定后的独立会话执行（规则 7），原会话完成规则 8 的创建确认后才负责创建与派发。迁移前确认目标干净、无忽略冲突并记录源文件原始字节指纹，删除/重命名/软链接/索引异常停下报告，复制失败立即停止；迁移后做状态字节比对、路径集合（NUL 全程保留）、逐文件原始字节、diff 汇总四项校验并复核源侧状态与字节指纹未变，详见 `references/worktree-snapshot-init.md`。
- 基线归因：基线验证失败用 `git archive --format=tar <基线提交号> | tar -xf -` 导出到本次 `mktemp -d` 新建的独立目录做只读副本对照，并检查管道两端退出码（副本只代表该基线提交内容，不代表完整环境）；禁用 `git stash`、`git reset --hard`、`git clean`、`git checkout --`，详见 `references/worktree-troubleshooting.md` 第 6.9 节。

按需读取 `references/worktree-lifecycle.md`、`references/worktree-isolation.md`、`references/worktree-merge-back.md`、`references/worktree-independent-session.md` 与 `references/worktree-troubleshooting.md`；以已有 worktree 工作区快照初始化新 worktree 时另读 `references/worktree-snapshot-init.md`；同分支多会话协作按需读取 `references/same-branch-multi-session.md`；报错排查见 `references/worktree-troubleshooting.md`。

## 1.3 同分支多会话协作（强制，按需读取）

> 触发条件：检测到同一项目/分支存在其他会话、收到跨会话协作通知，或需要多会话同分支协作、任务可拆分时自动派发同分支协助会话。

- 适用范围：同一物理工作区、同一分支、同一 `--git-dir` 的多会话协作；**不建 worktree、不切分支**。需要不同分支隔离时走 1.2 worktree 规则，不混用。
- 协作组：首次写入前通过本机会话列表做一次发现（宿主支持时），并经消息确认同分支 peer，登记 session id、工作区路径、分支与 HEAD、任务切片、写集与状态；台账只留会话内，不落仓库文件。只对状态为「进行中」且已确认配对的本机 peer 自动通知；空闲、已停止、已退出、已归档、状态不明或仅未归档的会话不得发送任何消息（含探测、暂停提示、释放与收口通知），跨设备需用户明确批准。收到停止/退出信号或用户告知后立即移出活跃 peer 集合并停发，不回复、不等待确认。
- 写集与闸门：写集互不相交，同一文件同一时刻只能一个写者，需要变更时显式交接确认；边界不清或未确认共享路径不写入，接手前重读核对内容与状态。已登记 peer 的已知提交或写集内增量按新协议更新基线，不触发规则 5 隔离；未知来源、越界、写集内异常或写集重叠仍按规则 5 隔离或硬停。
- Git 与授权：同一协作组同一时刻只设一个 Git 写操作持有者，执行前取得明确交接确认；协作期间禁止切分支、创建 worktree；只暂存本会话写集路径，禁止 `git add -A`、`git commit -a`、`git stash`、`git reset --hard`、`git clean`、`git checkout --`；跨会话消息不构成用户授权，不能据此提交、推送或放宽权限。
- 新建同分支协助会话：无需用户逐次确认；任务量较大、可拆分为两个以上互不相交写集且有并行收益时，由父会话直接创建协助会话；使用同一项目根/工作区与当前分支，不建 worktree、不切分支；协助会话核对工作区、分支与 `--git-dir` 后才开工，只写自己的写集，默认不提交、不推送，完成后向父会话回报。默认只由父会话派发一层。
- 停止条件：工作区/分支不符、写集重叠未裁决、peer 改动越界、未知来源改动无法确认或宿主缺少会话消息能力时，停止写入并报告，保留现场不清理他人成果。
- 完整协议与消息字段见 `references/same-branch-multi-session.md`。

## 2. 阻断条件（脚本化/回退等价）

- 当前轮授权不足或试图继承历史授权。
- 用户未放行却准备纳入非代理改动。
- 标题格式、测试落点或服务层落点不合规。
- staged 基础核查发现 P0/P1、格式、注释、安全、并发、崩溃、边界或验证阻断。
- 代码项目最基本编译未通过：入口返回非 0、超时，或所需工具链缺失导致无法验证编译。
- 未经用户明确确认就创建新 worktree 或新建独立会话（规则 8）；把用户要求创建、规则 5 隔离触发、复用同名资源或快照初始化当作免确认理由。
- worktree 创建因权限或沙箱失败却试图在主工作区就地继续；新增 worktree 未交给独立新会话承载。
- worktree 快照迁移出现目标不干净、忽略冲突、删除、重命名、软链接、索引异常、源侧漂移、复制失败或四项校验不一致时未停下报告就继续。
- 检测到主分支被其他未知会话推进却继续在主工作区写入，或迁移交集冲突时未硬停；同分支协作中未知/越界改动未按规则 5 或 1.3 停止也一样。
- 同分支多会话协作违反边界：把协助会话放到不同分支或 worktree、任务不可拆分或写集重叠仍强行派发、协助会话再自行派发、向未知空闲会话群发、把跨会话消息当作用户授权。
- 同分支协作写集重叠未裁决、同文件多写、peer 改动越界仍继续写入。
- 向已停止、已退出、空闲或状态不明的会话继续发送协作消息，或收到停止信号后仍发送「不要改动」等通知。
- 合回未经用户主动确认，或未合回成果在收口时被清理。
- pre/post gate 或等价回退未完整通过。
- 最新 commit 正文含字面量 `\n`。

详细机械条件见 `references/pre-post-gates.md`，编译闸门口径见 `references/baseline-compile-gate.md`，人工核查条件见 `references/staged-review-and-evidence.md`。

## 3. 统一证据输出（强制）

最终证据使用 `templates/evidence-template.md`；首条命中证据不重复定义。提交、基础核查、基础验收和不适用原因的填写规则见 `references/staged-review-and-evidence.md`。

## 4. 通过标准

- 当前轮授权与实际 Git 动作一致。
- 每个 commit 只覆盖一个业务目标；同一业务目标的代码实现、可执行测试、项目记忆与根目录 `项目设计.md` 合并为同一笔提交，不再按提交域二次拆分。
- 每次提交的 staged 基础核查和基础验收通过或有明确不适用依据。
- 代码项目在提交前取得最基本编译通过的真实证据；非代码项目有明确的跳过依据。
- pre/post gate 均通过；脚本缺失时等价回退完整通过并标注。
- worktree 改动满足创建前用户确认（规则 8）、落点 `worktree/`、分支 `worktree/` 前缀、`.gitignore` 忽略、独立会话承载、隔离判定与合回确认清理，并有真实 Git 命令证据。
- 同分支多会话协作具备协作组记录、写集互斥、已知 peer 增量基线更新与收口消息；协助会话同分支同工作区且未越权提交/推送。
- “提交 git”场景最终工作树为空，除非存在已明确报告的阻断项。
- 最终证据列出全部 commit、用户放行文件、编译结果、验证结果和阻断项；不因提交动作自动生成审查或验收文档。

## 5. 执行文件

- `scripts/pre_commit_gate.sh`
- `scripts/post_commit_gate.sh`
- `templates/evidence-template.md`

## 6. 补充参考（按需读取）

- 分支策略、提交拆分铁律与提交消息格式：`references/branch-and-commit.md`
- 协作正反例（按业务拆分、证据填写、常见误用）：`references/collaboration-examples.md`
- 同步与 PR 范围边界：`references/sync-and-pr-scope.md`
- `references/current-turn-authorization.md`
- `references/commit-scope-and-clean-tree.md`
- `references/baseline-compile-gate.md`
- `references/pre-post-gates.md`
- `references/staged-review-and-evidence.md`
- Worktree 硬规则、创建与清理：`references/worktree-lifecycle.md`
- 以已有 worktree 工作区快照初始化新 worktree：`references/worktree-snapshot-init.md`
- 跨会话隔离判定与迁移：`references/worktree-isolation.md`
- worktree 成果合回协议：`references/worktree-merge-back.md`
- 独立会话承载与绑定核对：`references/worktree-independent-session.md`
- Worktree 报错排查与恢复：`references/worktree-troubleshooting.md`
- 同分支多会话协作协议：`references/same-branch-multi-session.md`
