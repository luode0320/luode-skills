# 跨会话隔离与合回执行流程

> 归属 owner：`git-worktree-rules`。本文件是第 5 条硬规则「跨会话隔离与合回」的执行流程，只在检测到用户正在使用的分支已被其他会话推进、需要把本会话切到隔离 worktree 并最终合回时读取。

检测协议、归属判定矩阵与迁移协议见 `concurrent-branch-isolation.md`；合回请求六项、前置复验、squash 执行、冲突处理与终态口径见 `merge-back-protocol.md`。本文件只维护三步主流程的阶段顺序与衔接动作，不重复维护判定表与合回细则。

## 1. 触发与判定

归属判定矩阵见 `concurrent-branch-isolation.md` 第 4 节，该处是归属判定的单一权威，本文件不重复维护判定表与动作分支。判定结果为未触发或本会话自身改动时，正常在主工作区继续，不进入本流程。

归属判定只认 Git 事实：基线提交号、基线状态快照、本会话写集。宿主会话枚举只作旁证，不得单独触发隔离。本会话派生的子代理写入并入本会话写集，不算外来改动。

## 2. 转入隔离

1. 判定触发后**立即停止**在主工作区的写操作。
2. 算出外来推进涉及的文件集，与本会话写集求交；交集非空则硬停，报告冲突交用户裁决。
3. 建 worktree：`git worktree add -b worktree/<名> "worktree/<名>" <基线提交号>`。创建前先按 `isolation-precheck-and-baseline.md` 第 1 节做隔离自检，已在隔离中不重复创建。
4. 派发独立会话：按规则 7 新建会话并绑定到该 worktree 路径，绑定核对见 `independent-session-binding.md` 第 2.3 节。宿主缺少会话派发能力时停下报告，不在原会话降级继续。**派发必须早于任何对 worktree 的写入**——规则 7 禁止原会话操作新 worktree。
5. 独立会话接管后，在 worktree 内**先准备依赖并验证基线，再迁移本会话改动**。依赖未就绪、基线未验证时先补完，口径见 `isolation-precheck-and-baseline.md` 第 4、5 节。顺序颠倒会让基线失败与本会话改动混在一起，无法区分既有失败与迁移引入。
   **迁移由独立会话执行**：规则 7 禁止原会话操作新 worktree，因此把文件写进 worktree 的动作归独立会话。原会话只负责提供迁移所需的基线事实与文件清单，不向 worktree 写入。主工作区的恢复同样由独立会话执行——它必须先拿到主工作区的基线上下文，且恢复动作发生在主工作区路径上，与「会话工作目录必须是 worktree」不冲突。
   迁移前，原会话把基线提交号与待迁移文件清单交给独立会话，独立会话据此执行下列两条命令。两个分支的命令不同，不要混用：

   **5.1 已跟踪文件**（基线提交中存在该路径）

   ```bash
   # 先把本会话版本复制进 worktree，再把主工作区精确恢复到基线提交内容
   git -C <主工作区> restore --source=<基线提交号> --worktree -- <path>
   ```

   **5.2 未跟踪新文件**（基线提交中不存在该路径）

   ```bash
   # 复制到 worktree 后逐字节核对，再从主工作区删除
   git -C <主工作区> ls-files --others --exclude-standard -- <path>
   ```

   未跟踪新文件不能走 `git restore`，因为该路径在基线提交中不存在，恢复命令对它无效。

   单个文件若同时存在他人未提交改动，硬停报告，不自动迁移。

6. 迁移后双侧校验：

   ```bash
   git -C <主工作区> status --porcelain -- <path>      # 主工作区已恢复基线内容
   git -C "worktree/<名>" status --porcelain -- <path> # worktree 持有本会话内容
   ```

7. 独立会话继续后续开发、验证与提交。原会话在派发后**不向 worktree 写入任何文件**，只做协调：派发任务、接收汇报、决定合回与清理。

## 3. 合回主分支

1. worktree 内完成任务后，按 `merge-back-protocol.md` 第 2 节向用户呈现合回请求内容并明确请求确认。未确认前不 merge、不 commit。
2. 用户确认的授权范围按 `merge-back-protocol.md` 第 1 节执行。
3. 确认后按 `merge-back-protocol.md` 第 3 节做前置复验，任一前置项不满足即停下报告。
4. 按 `merge-back-protocol.md` 第 4 节执行 `git -C <目标工作区> merge --squash worktree/<名>`；squash 只暂存改动，必须补 commit 才落地。
5. 冲突按 `merge-back-protocol.md` 第 5 节保留现场交用户裁决，不自动裁决；冲突未裁决前保留 worktree 与分支。
6. 成果确认已合回后按 `merge-back-protocol.md` 第 6 节清理 worktree 与分支，squash 后删分支用 `git branch -D`。未确认或冲突未裁决时不得清理。

## 4. references

- `concurrent-branch-isolation.md` —— 检测协议、归属判定矩阵与迁移协议
- `merge-back-protocol.md` —— 合回请求六项、前置复验、squash 执行、冲突处理与终态
- `isolation-precheck-and-baseline.md` —— 创建前的隔离自检、依赖准备与基线验证