# 隔离自检与基线排查

> 归属 owner：`git-worktree-rules`。本文件是「开 worktree 前先确认自己是否已在隔离区」与「worktree 就绪后的基线验证」两条新链路的报错定位，只在隔离判定与基线验证出现异常时读取。通用报错见 `troubleshooting.md`。

## 1. 创建成功但落点不对，或已在隔离中又建了一个

**含义**：在链接 worktree 内再次执行 `git worktree add` 时，Git **不报错、返回成功**，但新目录会落在主工作区根或已有 worktree 的下一层。既违反落点硬规则，也构成重复隔离。

**处理**：

1. `git worktree list` 列出全部 worktree，确认实际落点与分支归属。
2. 落点不合预期的新 worktree 按 `troubleshooting.md` 第 5 节清理掉（`git worktree remove` + 删分支 + `git worktree prune`）。
3. 确需隔离时先按 `isolation-precheck-and-baseline.md` 第 1 节自检：当前已在隔离中就不重复创建，确认归属后复用。

## 2. 隔离判定与实际位置不符

**含义**：直接比较 `git rev-parse --git-dir` 与 `--git-common-dir` 的输出字符串判定隔离状态。普通检出下后者输出相对路径 `.git`，链接 worktree 下输出绝对路径，直接比较会误判。

**处理**：用 `--path-format=absolute` 取绝对路径后再比较；Git 版本低于 2.31 时用 `pwd -P` 规范化取法，详见 `isolation-precheck-and-baseline.md` 第 1 节。

## 3. 基线验证失败分不清归属

**含义**：worktree 内编译或测试失败，分不清是既有失败还是本会话改动引入。

**处理**：按 `isolation-precheck-and-baseline.md` 第 5 节的归因顺序排查——先确认失败是否在基线提交上就已存在，再判断是否由依赖准备不完整导致。基线验证必须在迁移本会话改动**之前**完成，否则既有失败与迁移引入的失败会混在一起、无法区分。

## 4. references

- 隔离自检、依赖准备与基线验证口径见 `isolation-precheck-and-baseline.md`
- 通用报错定位见 `troubleshooting.md`