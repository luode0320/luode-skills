# Worktree 成果合回协议

本文件是 Worktree 第 5 条规则「合回与隔离」的合回细则 owner，只在已由用户确认创建的隔离 worktree 内完成本会话任务、准备把成果合回用户主分支时读取。事实复核与迁移流程见 `worktree-isolation.md`；无用户同意不得触发隔离创建。

## 1. 合回前提

- 成果在隔离 worktree 的分支上，目标分支是用户正在使用的分支。
- 合回必须经用户主动确认，规则只准备方案与冲突预览，不自动执行 merge。
- 用户的一次确认只授权这一次 squash merge 与随之那一次 commit，范围仅限把该 worktree 分支的成果合入目标分支，不含 push，也不含对其他分支的任何写历史动作。

## 2. 合回请求内容

向用户呈现以下六项并明确请求确认：

| 项 | 内容来源 |
|---|---|
| worktree 分支名 | `git -C "worktree/<名>" branch --show-current` |
| 目标分支名 | 基线记录的分支名 |
| 持有目标分支的工作区路径 | 基线记录的 `git rev-parse --show-toplevel` |
| 差异文件清单 | `git -C "worktree/<名>" diff --name-only <基线提交号>..HEAD` |
| 预判冲突文件 | 与目标分支的共同改动路径 |
| 拟用提交标题 | 按 `branch-and-commit.md` 的 `type: [中文简要说明] 标题说明` 格式 |

用户未确认前不执行 merge、不执行 commit。

## 3. 确认后的前置复验

用户确认后、在真实执行 merge 之前，逐项复验目标分支状态。任一项不满足即停下报告，不自动推进：

| 前置项 | 检查命令 | 不满足时的处理 |
|---|---|---|
| 目标分支工作区干净 | `git -C <目标工作区> status --porcelain` | 停下，不 stash 他人改动 |
| 目标分支 HEAD 与请求时一致 | `git -C <目标工作区> rev-parse HEAD` | 停下，重新评估合回方案 |
| 目标分支由记录的工作区持有 | `git worktree list` | 停下，先与占用方协调 |

目标分支工作区脏时停下而不 stash，是因为目标工作区里可能混有他人的未提交改动，stash 会把它们一并收走。

## 4. squash 合回执行

在持有目标分支的工作区执行：

```bash
git -C <目标工作区> merge --squash worktree/<名>
git -C <目标工作区> commit -m "<type: [中文简要说明] 标题说明>"
```

要点：

- `merge --squash` 只把改动暂存到目标分支的工作区，**不会自动产生提交**，必须补 commit 才落地。
- 基点是基线提交号时，worktree 分支内已有的按业务拆分的提交会被压成一笔进入目标分支，目标分支历史保持干净，worktree 内部的提交拆分信息丢失。
- 提交标题按业务目标概括，一个 worktree 的整体成果用一个标题。

## 5. 冲突处理

合回冲突不由 agent 自动裁决：

- 保留冲突现场，两侧版本都在，不执行 `git checkout --ours` 或 `git checkout --theirs`。
- 报告冲突文件清单与处理建议，由用户裁决后继续。
- 冲突未裁决前，worktree 与分支必须保留，状态标记为「已完成待合回」。

## 6. 合回后清理

确认成果已在目标分支后按顺序清理：

```bash
git worktree remove "worktree/<名>"
git branch -D worktree/<名>
git worktree list --porcelain    # 自己的 worktree 已不在列（可能还有别的会话的 worktree）
git branch --list "worktree/*"   # 无残留分支
```

squash 不留下 ancestry 关系，被 squash 的分支在 Git 看来仍属未合并，删分支必须用 `-D`；用 `-d` 会因 not fully merged 失败。

残留的失效注册项只用定向 `git worktree remove "worktree/<名>"` 清理（目录缺失时仍可用）；不要跑全仓 `git worktree prune`，它会顺带清掉其他会话的失效注册项（见 `worktree-troubleshooting.md` 第 2 节）。

## 7. 终态

| 终态 | 条件 | 处置 |
|---|---|---|
| 正常终态 | 成果已合回目标分支、worktree 已清理、分支已删 | 结束本会话任务 |
| 待合回终态 | 用户未确认，或冲突未裁决 | worktree 与分支必须保留，标记「已完成待合回」，禁止收口时清理掉未合回的成果 |
| 隔离阻塞终态 | 迁移交集冲突需用户裁决 | worktree 可建但仅暂停受影响路径，本会话改动留在主工作区不动，明确报告 |

## 8. 推送边界

合回只做本地 merge 加 commit。push 是否执行归 `git-collaboration-rules` 的当前轮授权判定，本规则不代为放行。
