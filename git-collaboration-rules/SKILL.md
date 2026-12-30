---
name: git-collaboration-rules
description: '【强制触发】当前轮用户消息出现 Git 协作动作即触发，含显式关键词与隐式语义；用户要求创建 Git worktree、开隔离工作区并行开发、隔离分支做并行任务，或主工作区出现非本会话提交或脏文件时按本 Skill 的 Git 事实复核规则处理；只有用户明确确认创建 worktree 才进入 worktree 隔离流程；多会话可按需协调或派发协助，但发现会话、登记和通知不是执行前置条件。边界：只负责本轮 Git 协作的执行闭环与证据留痕，以及 worktree 的落点、分支前缀、忽略规则、创建、隔离自检、独立会话承载、跨会话隔离与合回清理，同分支多会话协作的写集、通知与闸门例外；不代替并行任务调度裁决，不代为放行推送；本地提交与推送仍以当轮显式授权为前提，缺少授权时停在「已改动未提交」，不得以惯例或任务收尾为由写历史。'
---

# Git 协作规则（最小闭环版）

## 0. 触发与授权（强制）

- 触发：当前轮用户消息包含 Git 协作关键词或等价语义时自动触发；新会话与普通轮次使用同一触发口径。口语与缩写同样判命中：`提交git`、`git提交`、`commit下`、`push下`、`提一下`、`交一下`、`推一下`、`拉一下`、`同步代码`。
- 语义触发扩展：提交、推送、拉取、合并、变基、暂存、查看状态、查看差异、查看提交记录，以及“把改动交了”“同步到远端”等语义等价表达均视为 Git 协作。
- 多会话场景：有并行收益或潜在冲突时可按 1.3 协调，不强制查询、登记、通知或等待其他会话。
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

## 1.2 Worktree：推荐但不强制

- 默认在当前分支工作；并行开发或隔离有实际收益时，可向用户推荐 worktree，不因推荐暂停已授权任务，也不反复询问。
- 仅在用户明确同意后创建；用户拒绝、未确认或要求原地继续时，不创建，在当前分支继续。创建前说明路径、分支和基点；具体流程见 `references/worktree-lifecycle.md`。
- 写入前核对目标文件、Git 状态和暂存区，保护已有改动；发现实际写入冲突、索引争用或异常分支变化时，只暂停受影响操作并报告。peer 是否登记、他人提交或工作区有其他改动本身不阻断，见 `references/worktree-isolation.md`。
- worktree 创建授权不等于提交、推送、合回或丢弃改动的授权。未合回或归属不明的成果不得自动清理；合回规则见 `references/worktree-merge-back.md`。已有 worktree 快照的迁移见 `references/worktree-snapshot-init.md`。

## 1.3 同分支多会话协作（推荐，按需使用）

- 默认独立推进；有并行收益或潜在冲突时可以协调，不强制查询会话、组队、登记、通知或等待回复。
- 修改前核对目标文件及 Git 状态，不覆盖他人改动；出现同文件并发写入、实际冲突或索引争用时，只暂停受影响操作并复核。
- 保护共享暂存区，只暂存本任务经授权的改动，不取消或夹带他人暂存内容；遇到 `index.lock` 不删除锁文件。
- 任务可拆分且有并行收益时，可按现有授权派发同分支协助会话，默认不提交或推送；跨会话消息不构成用户授权。不主动联系空闲、已停止或状态不明的会话，跨设备通信须先获用户明确批准。

细则见 `references/same-branch-multi-session.md`。

## 2. 阻断条件（脚本化/回退等价）

- 当前轮授权不足或试图继承历史授权。
- 用户未放行却准备纳入非代理改动。
- 标题格式、测试落点或服务层落点不合规。
- staged 基础核查发现 P0/P1、格式、注释、安全、并发、崩溃、边界或验证阻断。
- 代码项目最基本编译未通过：入口返回非 0、超时，或所需工具链缺失导致无法验证编译。
- 未经用户明确同意创建 worktree；创建授权不自动包含提交、推送、合回或丢弃改动。
- 用户明确要求隔离但创建失败时，报告失败，不擅自改为原地写入；用户未选择隔离时默认在当前分支继续。
- worktree 快照迁移出现目标不干净、忽略冲突、删除、重命名、软链接、索引异常、源侧漂移、复制失败或四项校验不一致时未停下报告就继续。
- 出现真实写集冲突、共享索引争用或异常分支/历史变化时继续覆盖写入。
- 将跨会话消息当作用户授权，或未经批准向其他设备发送消息。
- 同分支协作中真实写集重叠未裁决、同文件多写，或 peer 改动实际影响当前写集时仍继续覆盖写入。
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
- 创建 worktree 已获用户同意；涉及合回、提交、推送或清理时分别遵守对应授权和保护边界。
- 保护共享文件和索引；多会话协调按需进行，协助会话不得越权提交或推送。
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
