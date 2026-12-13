---
name: git-worktree-rules
description: 当用户要求为项目创建 Git worktree、开新工作区并行开发、隔离分支做并行任务时自动触发；也在检测到用户正在使用的主分支已被另一个会话推进、出现非本会话产生的提交或脏文件时命中，用于判定停止在主工作区继续改动、默认开 worktree 隔离完成本会话任务，并在任务完成且经用户主动确认后用 squash 语义一次性合回主分支。规定 worktree 落点固定为当前项目根目录的 worktree/ 子目录、新分支统一使用 worktree/ 前缀、.gitignore 忽略 worktree/ 目录，以及创建、使用、隔离、合回与清理的完整流程和并发写入隔离纪律。只负责 worktree 的开与用，不代替 git-collaboration-rules 的提交与推送授权，也不负责并行任务本身的调度与裁决。
---

# Git Worktree 规则

本 skill 是项目 worktree 的唯一 Owner。它把「在当前项目里开一个隔离工作区」这件事的落点、分支命名、忽略规则和生命周期固定下来，避免每个会话各自发明路径和分支名；同时管住「主分支已被别人推进时本会话该怎么办」这条最容易互相覆盖的路径。

## 0. 五条硬规则

| # | 规则 | 具体口径 |
|---|---|---|
| 1 | 落点固定 | 新 worktree 一律创建在**当前项目根目录的 `worktree/` 子目录**下，目录名即 worktree 名 |
| 2 | 分支前缀 | 新分支一律使用 `worktree/` 前缀，分支名建议 `worktree/<worktree名>` |
| 3 | 忽略规则 | 项目 `.gitignore` 必须包含 `worktree/`，保证 worktree 目录不进版本控制 |
| 4 | 生命周期 | 用完必须清理：`git worktree remove` + 删分支 + `git worktree prune`，不遗留注册项与目录 |
| 5 | 跨会话隔离与合回 | 检测到用户正在使用的主分支已被另一个会话推进时，停止在主工作区继续改动，默认开 worktree 隔离完成本会话任务；任务完成并经用户主动确认后，用 squash 语义一次性合回用户主分支 |

规则 3 落地在**被开 worktree 的那个项目**的 `.gitignore`，不是本仓库自己的 `.gitignore`。在别的项目里使用本 skill 时，要改的是那个项目的 `.gitignore`。

规则 5 的判定矩阵、迁移协议与合回前置复验分别见 `references/concurrent-branch-isolation.md` 与 `references/merge-back-protocol.md`。

## 1. 创建流程

### 1.1 前置检查

```bash
# 确认当前目录是 Git 仓库、目标项目根正确
git rev-parse --show-toplevel
git rev-parse --is-inside-work-tree

# 确认 worktree/ 不会被版本控制跟踪
git check-ignore -v worktree/ || echo "需要补 .gitignore 规则"
```

前置检查不通过时先补齐再创建，不要先创建后补救。

### 1.2 补 .gitignore 规则

项目 `.gitignore` 中加入 `worktree/`（保持 UTF-8 与原有换行风格）：

```gitignore
# 项目本地 Git worktree 工作区，不属于仓库内容
worktree/
```

规则已存在时不重复添加。校验：

```bash
git check-ignore -v worktree/probe
```

命中即表示规则生效。

### 1.3 创建

```bash
# 在项目根执行，目录名建议用任务短名
git worktree add -b worktree/<worktree名> "worktree/<worktree名>" HEAD
```

要点：

- 路径必须是**相对项目根**的 `worktree/<名>`，不要用绝对路径，也不要用 `../` 逃到项目外。
- 分支必须带 `worktree/` 前缀；已有同名分支时用 `-B` 强制重置（会丢弃该分支改动，需用户确认）。
- 基点默认 `HEAD`。用户指定基点时用对应提交或分支。
- 因规则 5 触发而创建的 worktree，基点用**基线提交号**而不是 `HEAD`，避免把他人推进的改动带进本会话范围。

创建后校验：

```bash
git worktree list                      # 目标 worktree 在列
git -C "worktree/<名>" rev-parse --show-toplevel   # 指向项目内 worktree 路径
git -C "worktree/<名>" branch --show-current        # 输出 worktree/<名>
git -C "worktree/<名>" status --short               # 应为空
```

## 2. 使用纪律

### 2.1 隔离边界

- worktree 与主工作区**共享同一个 `.git` 仓库**，提交、分支、stash 是共享资源，不存在物理隔离。
- 同一个分支**不能**同时被两个 worktree 检出（Git 会直接拒绝）；要并行就开不同分支。
- 主工作区有未提交改动时，新 worktree **只含 HEAD 的内容**，不含那些改动。需要带过去时用 `git stash` 或先把改动提交。
- 上一条说的是**本会话自己**的改动要带进新 worktree 时的常规做法。若主工作区里混有**别人**的改动，规则 5 生效：禁止用 `git stash` 搬运，改为按 `references/concurrent-branch-isolation.md` 的迁移协议逐文件迁移。

### 2.2 并行写入隔离

同一时刻不同 worktree 可以改不同文件；改**同一个文件**时必须显式协调，否则会互相覆盖。判定口径与 subagent 并行的 write set 口径一致。

### 2.3 目录结构关系

worktree 位于项目根的 `worktree/` 子目录内，因此：

- 主仓库 `git status` 会看到 `worktree/`（除非被 `.gitignore` 忽略），所以规则 3 必须落地。
- worktree 内部**不会**递归出现自己的 `worktree/` 目录，因为它不是被跟踪内容。

### 2.4 跨会话写入闸门

进入实质执行阶段前、在任何写操作之前记录会话基线；此后**每次写文件前**跑一次写入前闸门，长任务在每个阶段检查点复检一次：

- 基线四要素：基线提交号、基线分支名、持有该分支的工作区路径、基线工作区状态快照，另记基线脏文件的 `git hash-object` 内容指纹。
- 闸门看三件事：当前 HEAD 是否偏离基线、状态快照是否出现基线时不存在的新条目、基线脏文件指纹是否变化。
- 命中「有人推进了主分支」且新条目不在本会话写集内 → 按规则 5 转入隔离流程。
- 基线存量脏文件不算外来增量，其存在**不**触发隔离；与本会话写集相交时先向用户确认是否可接管。
- 处理外来改动**禁止**使用 `git stash`、`git reset --hard`、`git clean`，它们会波及他人的未提交成果。

细则见 `references/concurrent-branch-isolation.md`。

## 3. 清理流程

任务完成后必须清理，不得把注册项和目录留在仓库里：

```bash
# 1. 移除 worktree（--force 用于丢弃其内部改动，慎用）
git worktree remove --force "worktree/<名>"

# 2. 删除对应分支
git branch -D worktree/<名>

# 3. 清理失效注册项
git worktree prune

# 4. 复核终态
git worktree list
git branch --list "worktree/*"
git status --short
```

- worktree 内有未提交改动时 `remove` 会失败；确认改动可丢弃后再用 `--force`，否则先把改动搬回主工作区。
- 分支已合并到目标分支时用 `git branch -d`；未合并需要强删时才用 `-D`。squash 合回后的分支属未合并，必须用 `-D`。
- 清理完成后 `worktree/` 目录可能仍存在但为空，Git 不跟踪空目录，属正常终态。
- **未合回的成果不得在收口时清掉**：用户未确认合回或冲突未裁决时，worktree 与分支必须保留，状态标记「已完成待合回」。

## 4. 常见问题排查

详细排查步骤见 `references/troubleshooting.md`。高频三点：

1. **`fatal: 'xxx' is already used by worktree at ...`** —— 目标分支已被别的 worktree 检出，换分支名或先移除那个 worktree。
2. **`fatal: 'xxx' is a missing but locked working tree`** —— 目录已被手工删除但注册项还在，跑 `git worktree prune`。
3. **主仓库 `git status` 出现 `?? worktree/`** —— `.gitignore` 没生效，补 `worktree/` 规则。

## 5. 跨会话隔离与合回

规则 5 的完整口径。检测、归属判定、迁移三步见 `references/concurrent-branch-isolation.md`；合回执行见 `references/merge-back-protocol.md`。

### 5.1 触发与判定

| 外来改动存在 | 与本会话写集重叠 | 判定 | 动作 |
|---|---|---|---|
| 否 | 不适用 | 未触发 | 正常在主工作区继续 |
| 是 | 否 | 触发隔离 | 停止主工作区改动，转入隔离流程 |
| 是 | 是 | 触发隔离 + 写集冲突 | 停止主工作区改动，转入隔离流程，合回前逐文件核对冲突 |
| 否 | 是 | 本会话自身改动 | 正常继续 |

归属判定只认 Git 事实：基线提交号、基线状态快照、本会话写集。宿主会话枚举只作旁证，不得单独触发隔离。本会话派生的子代理写入并入本会话写集，不算外来改动。

### 5.2 转入隔离

1. 判定触发后**立即停止**在主工作区的写操作。
2. 算出外来推进涉及的文件集，与本会话写集求交；交集非空则硬停，报告冲突交用户裁决。
3. 建 worktree：`git worktree add -b worktree/<名> "worktree/<名>" <基线提交号>`。
4. 把本会话已写入的改动逐文件迁移进 worktree，主工作区恢复基线内容；已跟踪文件走 `git -C <主工作区> restore --source=<基线提交号> --worktree -- <path>`，未跟踪新文件走「复制 + 逐字节核对 + 从主工作区删除」。
5. 迁移后双侧校验：主工作区该文件回到基线内容、worktree 持有本会话内容。
6. 后续全部改动只在 worktree 内进行，提交也只在 worktree 内产生。

### 5.3 合回主分支

1. worktree 内完成任务后先向用户呈现合回方案：worktree 分支名、目标分支名与持有该分支的工作区路径、差异文件清单、预判冲突文件、拟用提交标题，**明确请求确认**。未确认前不 merge、不 commit。
2. 用户的一次主动确认即授权**这一次** squash merge 与随之那一次 commit，范围仅限把该 worktree 分支的成果合入目标分支，**不含 push**。
3. 确认后先做前置复验：目标分支工作区干净、目标分支 HEAD 与请求时一致、目标分支确由记录的工作区持有。任一不满足即停下报告。
4. 在持有目标分支的工作区执行 `git -C <目标工作区> merge --squash worktree/<名>`，再补 `git -C <目标工作区> commit -m "<标题>"`；squash 只暂存改动，必须补 commit 才落地。
5. 冲突不由 agent 自动裁决：保留冲突现场，报告冲突文件清单交用户裁决。
6. 成果确认已合回后再按第 3 节清理 worktree 与分支，squash 后删分支用 `git branch -D`。

## 6. 职责边界

- 本 skill 只负责 **worktree 怎么开、怎么用、怎么清**，以及规则 5 的隔离与合回执行步骤。
- 提交与推送的授权、粒度、编译闸门仍归 `git-collaboration-rules`，本 skill 不代为放行，也不自行提交；合回那次 merge 与 commit 的授权同样以该 skill 的当前轮授权判定为准，push 更不在规则 5 的授权范围内。
- 并行任务的拆分、调度、冲突裁决归 `parallel-task-dispatch-rules`；本 skill 只提供隔离手段与合回闭环，不代行调度裁决。
- 外来改动的检测只认 Git 事实，不代替 `parallel-task-dispatch-rules` 对并行实例归属的调度判定。
- 分支命名与提交策略的一般规则归 `git-collaboration-rules/references/branch-and-commit.md`，本 skill 的 `worktree/` 前缀是 worktree 专用约定。

## 7. references

- `references/troubleshooting.md` —— 创建与使用过程中的报错定位与恢复步骤
- `references/concurrent-branch-isolation.md` —— 跨会话外来改动的检测协议、归属判定矩阵与迁移协议
- `references/merge-back-protocol.md` —— worktree 成果合回主分支的前置复验、squash 执行、冲突处理与终态
