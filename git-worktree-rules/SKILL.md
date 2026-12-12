---
name: git-worktree-rules
description: 当用户要求为项目创建 Git worktree、开新工作区并行开发、隔离分支做并行任务时自动触发。规定 worktree 落点固定为当前项目根目录的 worktree/ 子目录、新分支统一使用 worktree/ 前缀、并在 .gitignore 中忽略 worktree/ 目录，以及创建、使用、清理的完整流程与并发写入隔离纪律。只负责 worktree 的开与用，不代替 git-collaboration-rules 的提交与推送授权，也不负责并行任务本身的调度与裁决。
---

# Git Worktree 规则

本 skill 是项目 worktree 的唯一 Owner。它把「在当前项目里开一个隔离工作区」这件事的落点、分支命名、忽略规则和生命周期固定下来，避免每个会话各自发明路径和分支名。

## 0. 四条硬规则

| # | 规则 | 具体口径 |
|---|---|---|
| 1 | 落点固定 | 新 worktree 一律创建在**当前项目根目录的 `worktree/` 子目录**下，目录名即 worktree 名 |
| 2 | 分支前缀 | 新分支一律使用 `worktree/` 前缀，分支名建议 `worktree/<worktree名>` |
| 3 | 忽略规则 | 项目 `.gitignore` 必须包含 `worktree/`，保证 worktree 目录不进版本控制 |
| 4 | 生命周期 | 用完必须清理：`git worktree remove` + 删分支 + `git worktree prune`，不遗留注册项与目录 |

规则 3 落地在**被开 worktree 的那个项目**的 `.gitignore`，不是本仓库自己的 `.gitignore`。在别的项目里使用本 skill 时，要改的是那个项目的 `.gitignore`。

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

### 2.2 并行写入隔离

同一时刻不同 worktree 可以改不同文件；改**同一个文件**时必须显式协调，否则会互相覆盖。判定口径与 subagent 并行的 write set 口径一致。

### 2.3 目录结构关系

worktree 位于项目根的 `worktree/` 子目录内，因此：

- 主仓库 `git status` 会看到 `worktree/`（除非被 `.gitignore` 忽略），所以规则 3 必须落地。
- worktree 内部**不会**递归出现自己的 `worktree/` 目录，因为它不是被跟踪内容。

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
- 分支已合并到目标分支时用 `git branch -d`；未合并需要强删时才用 `-D`。
- 清理完成后 `worktree/` 目录可能仍存在但为空，Git 不跟踪空目录，属正常终态。

## 4. 常见问题排查

详细排查步骤见 `references/troubleshooting.md`。高频三点：

1. **`fatal: 'xxx' is already used by worktree at ...`** —— 目标分支已被别的 worktree 检出，换分支名或先移除那个 worktree。
2. **`fatal: 'xxx' is a missing but locked working tree`** —— 目录已被手工删除但注册项还在，跑 `git worktree prune`。
3. **主仓库 `git status` 出现 `?? worktree/`** —— `.gitignore` 没生效，补 `worktree/` 规则。

## 5. 职责边界

- 本 skill 只负责 **worktree 怎么开、怎么用、怎么清**。
- 提交与推送的授权、粒度、编译闸门仍归 `git-collaboration-rules`，本 skill 不代为放行，也不自行提交。
- 并行任务的拆分、调度、冲突裁决归 `parallel-task-dispatch-rules`；本 skill 只提供隔离手段。
- 分支命名与提交策略的一般规则归 `git-collaboration-rules/references/branch-and-commit.md`，本 skill 的 `worktree/` 前缀是 worktree 专用约定。

## 6. references

- `references/troubleshooting.md` —— 创建与使用过程中的报错定位与恢复步骤
