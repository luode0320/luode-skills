# Git Worktree 排查与恢复

本文件是 `git-worktree-rules` 的故障定位附录，只在创建或使用 worktree 遇到报错、行为异常时读取。

## 1. 创建阶段报错

### 1.1 `fatal: '<branch>' is already used by worktree at '<path>'`

**含义**：目标分支已经被另一个 worktree 检出。Git 不允许两个 worktree 同时检出同一分支。

**处理顺序**：

1. `git worktree list` 找到占用该分支的 worktree 路径。
2. 若那个 worktree 还在用 → 换分支名新建，例如 `worktree/<名>-2`。
3. 若那个 worktree 已废弃 → 先 `git worktree remove --force "<path>"` 与 `git worktree prune`，再重试。

### 1.2 `fatal: '<branch>' already exists`

**含义**：分支已存在，但当前 HEAD 已在该分支上，无法用 `-b` 再建。

**处理**：

- 该分支就是想要的分支 → 用 `git worktree add "<path>" "<branch>"`（不带 `-b`）。
- 需要重置到当前 HEAD → `git worktree add -B "<branch>" "<path>" HEAD`，**这会丢弃该分支已有改动**，必须先向用户确认。

### 1.3 `fatal: '<path>' already exists` / `fatal: '<path>' is not an empty directory`

**含义**：目标目录已存在且非空。

**处理**：确认目录内是否有真实资产。有真实资产时不要删，改用别的目录名；确认是残留空壳再清理后重试。

### 1.4 `error: invalid reference: <base>`

**含义**：基点（分支名或提交号）不存在。

**处理**：`git branch --list` 与 `git log --oneline` 核对真实可用基点。

## 2. 注册项与目录不一致

### 2.1 `fatal: '<path>' is a missing but locked working tree`

**含义**：worktree 目录被手工删除，但 `.git/worktrees/<名>/` 里的注册项还在；`locked` 文件阻止了自动清理。

**处理**：

```bash
git worktree prune --expire now
```

若仍失败，说明注册项处于 locked 状态。确认该 worktree 确实已废弃后，移除锁文件再 prune：

```bash
ls "$(git rev-parse --git-dir)/worktrees/<名>/"
rm -f "$(git rev-parse --git-dir)/worktrees/<名>/locked"
git worktree prune --expire now
```

> `<gitdir>` 用 `git rev-parse --git-dir` 取，不要手写绝对路径。

### 2.2 `git worktree list` 里出现已删除的路径

**含义**：同 2.1，只是还没有触发报错。

**处理**：`git worktree prune`。

### 2.3 `git worktree list` 出现看不懂的转义路径

**含义**：路径含中文等非 ASCII 字符时，`git worktree list` 默认转义显示。

**处理**：加 `-z` 或用 `git -c core.quotepath=false worktree list` 看原始路径。这是显示问题，不是数据损坏。

## 3. 忽略与状态问题

### 3.1 主仓库 `git status` 出现 `?? worktree/`

**含义**：被开 worktree 的项目 `.gitignore` 没有 `worktree/` 规则。

**处理**：在该项目 `.gitignore` 追加规则并校验：

```bash
git check-ignore -v worktree/probe
```

### 3.2 worktree 内 `git status` 显示大量未跟踪文件

**含义**：worktree 内容与该分支 HEAD 不一致，或存在上次操作残留。

**处理**：`git -C "worktree/<名>" status --short` 逐条确认归属，不要盲目 `git clean -fd`，会删掉真实资产。

## 4. 分支与提交问题

### 4.1 worktree 内提交后主工作区看不到

**含义**：worktree 与主工作区共享对象库和分支引用，但各自的 index 与 HEAD 独立。主工作区需要 `git status` 才能看到分支前进了。

**处理**：`git branch --list "worktree/*"` 与 `git log worktree/<名>` 核对。

### 4.2 提交到了错误分支

**含义**：worktree 内 HEAD 落在了非预期分支。

**处理**：先 `git -C "worktree/<名>" branch --show-current` 确认当前分支，再决定 `git branch -f` 还是 cherry-pick。**不要**直接 `git reset --hard` 到别的项目或共享仓库，那会连带影响其他工作区。

## 5. 清理不彻底

### 5.1 `git worktree remove` 报 `contains modified or untracked files`

**处理**：先看清单再决定。确认可丢弃用 `--force`；有需要保留的改动先 `git stash` 或复制出来。

### 5.2 移除后目录仍在

**含义**：Git 不跟踪空目录，`worktree/` 保留一个空壳目录是正常终态，不需要删。若确需清理，用普通目录删除命令处理空目录即可。

### 5.3 分支删除失败 `not fully merged`

**处理**：已合并用 `git branch -d`；确需强删用 `git branch -D`。强删前确认该分支提交已进入目标分支或已有备份。

## 6. 跨会话隔离与合回排查

### 6.1 检测到外来改动但迁移被硬停

**含义**：外来推进涉及的文件与本会话写集相交，复制加恢复会摧毁他人内容，迁移被拒绝。

**处理顺序**：

1. 列出冲突文件清单：他人已提交部分（`git diff --name-only <基线提交号>..<当前HEAD>`）与基线后新增未跟踪文件（`git ls-files --others --exclude-standard`）的并集，再与本会话写集求交。
2. 确认该文件当前是否含他人未提交改动：`git status --porcelain -- <path>`。
3. 交用户裁决：把本会话改动留在主工作区不动，或由用户指定以哪一侧内容为准。
4. 硬停期间不执行 `git stash`、`git reset --hard`、`git clean`。

### 6.2 合回时主分支工作区脏

**含义**：目标分支工作区有他人未提交改动。

**处理**：停下并报告，不 stash 他人改动。等对方完成或用户裁决后重新走合回前置复验。

### 6.3 合回冲突

**含义**：`merge --squash` 产生冲突。

**处理**：保留冲突现场，不执行 `git checkout --ours` 或 `git checkout --theirs`；报告冲突文件清单交用户裁决。冲突未裁决前保留 worktree 与分支，状态标记「已完成待合回」。

### 6.4 目标分支已被他人再次推进

**含义**：合回请求发出后，目标分支 HEAD 又前进了。

**处理**：停下，重新计算差异文件与预判冲突，重新向用户请求确认，不直接合回。

### 6.5 删分支报 not fully merged（squash 场景）

**含义**：squash 不留 ancestry，被 squash 的分支在 Git 看来仍属未合并。

**处理**：确认成果已合入目标分支后用 `git branch -D`；用 `-d` 会因 not fully merged 失败。

### 6.6 主工作区文件恢复不准确

**含义**：恢复主工作区文件时误用了 `git checkout --`，它按索引恢复而非按基线提交恢复。

**处理**：用 `git -C <主工作区> restore --source=<基线提交号> --worktree -- <path>` 精确回到基线提交内容。

## 7. 排查用命令速查

```bash
git worktree list                              # 全部 worktree                              # 全部 worktree
git -c core.quotepath=false worktree list      # 不转义显示路径
git rev-parse --git-dir                       # gitdir 真实位置
git rev-parse --git-common-dir                # 共享仓库位置
git worktree prune --expire now               # 清理失效注册项
git branch --list "worktree/*"                 # 本 skill 创建的分支
```
