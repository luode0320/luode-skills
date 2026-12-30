# git-collaboration-rules References 索引

本文件是 git-collaboration-rules 全部 16 个 references 的可导航索引。SKILL.md 的主流程是路由入口，本表补充到每个 reference 的定位方式。

> 使用原则：先按 SKILL.md 确定阶段与职责边界，再在本表定位具体 reference；严禁凭本表描述或记忆拼参数，必须进入对应 reference 读取完整规范。

## commit-scope-and 组（1）

| 文件 | 说明 |
|---|---|
| [commit-scope-and-clean-tree.md](commit-scope-and-clean-tree.md) | 业务提交范围与工作树清空 |

## staged-review 组（1）

| 文件 | 说明 |
|---|---|
| [staged-review-and-evidence.md](staged-review-and-evidence.md) | Staged 基础核查与证据 |

## sync-and 组（1）

| 文件 | 说明 |
|---|---|
| [sync-and-pr-scope.md](sync-and-pr-scope.md) | 同步与 PR 范围 |

## 同分支多会话组（1）

| 文件 | 说明 |
|---|---|
| [same-branch-multi-session.md](same-branch-multi-session.md) | 同分支多会话协作：协作组、写集互斥、闸门例外、收口与新建协助会话 |

## worktree 组（6）

| 文件 | 说明 |
|---|---|
| [worktree-lifecycle.md](worktree-lifecycle.md) | Worktree 八条硬规则、创建前用户确认、创建自检、依赖基线与清理 |
| [worktree-snapshot-init.md](worktree-snapshot-init.md) | 以已有 worktree 工作区快照初始化新 worktree 的专用流程 |
| [worktree-isolation.md](worktree-isolation.md) | 跨会话隔离判定、写入前闸门与迁移流程 |
| [worktree-merge-back.md](worktree-merge-back.md) | worktree 成果合回协议与终态 |
| [worktree-independent-session.md](worktree-independent-session.md) | 独立会话承载、三层绑定核对与派发要素 |
| [worktree-troubleshooting.md](worktree-troubleshooting.md) | Worktree 报错排查、失效注册项定向清理与基线归因 |

## 其他（6）

| 文件 | 说明 |
|---|---|
| [baseline-compile-gate.md](baseline-compile-gate.md) | 代码项目最基本编译闸门 |
| [branch-and-commit.md](branch-and-commit.md) | 分支与提交 |
| [collaboration-examples.md](collaboration-examples.md) | 协作样例 |
| [current-turn-authorization.md](current-turn-authorization.md) | 当前轮授权契约 |
| [pre-post-gates.md](pre-post-gates.md) | Pre/Post Gate 与回退 |
| [target-auto-location.md](target-auto-location.md) | 自动定位目标契约（--latest / --staged） |
