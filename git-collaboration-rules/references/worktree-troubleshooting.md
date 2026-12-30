# Worktree 排查与恢复

本文件是 Worktree 规则的故障定位附录，只在创建或使用 worktree 遇到报错、行为异常，或隔离自检与基线验证出现异常时读取。

## 1. 创建阶段报错

### 1.1 `fatal: '<branch>' is already used by worktree at '<path>'`

**含义**：目标分支已经被另一个 worktree 检出。Git 不允许两个 worktree 同时检出同一分支。

**处理顺序**：

1. `git worktree list` 找到占用该分支的 worktree 路径。
2. 若那个 worktree 还在用 → 换分支名新建，例如 `worktree/<名>-2`。
3. 若那个 worktree 已废弃 → 先 `git worktree remove --force "<path>"` 定向移除，再重试；不要用全仓 `git worktree prune`（会清掉其他会话的失效注册项）。目录已被手工删除时去掉 `--force` 可移除未锁定的失效注册项（见 2.2）；带 `locked` 字段的按 2.1 先确认归属并获授权后解锁再移除，不得绕过锁。

### 1.2 `fatal: '<branch>' already exists`

**含义**：分支已存在，但当前 HEAD 已在该分支上，无法用 `-b` 再建。

**处理**：

- 该分支就是想要的分支 → 同时确认两点：`git log --oneline "refs/heads/<branch>" --not <基点> --` 输出为空（无独有提交），且 `git rev-parse "refs/heads/<branch>"` 与 `git rev-parse <基点>` 的提交 ID 相同（分支正指向基点）。（命令必须写全 `refs/heads/` 并以 `--` 收尾：`worktree/<名>` 与同名的 `worktree/` 目录冲突会报 `ambiguous argument`。）两点都满足且按 `worktree-lifecycle.md` 第 1.5.1 节取得用户明确创建确认后，才执行 `git worktree add "<path>" "<branch>"` 复用（不带 `-b`）；有独有提交、提交 ID 不同（分支停在基点之前的旧提交时独有提交同样为空）或正被别处检出时停下报告，不重置分支。
- 需要重置到当前 HEAD → `git worktree add -B "<branch>" "<path>" HEAD`，**这会丢弃该分支已有改动**，必须先向用户确认；同时仍须按 `worktree-lifecycle.md` 第 1.5.1 节完成创建确认，两个确认不能互相替代。

### 1.3 `fatal: '<path>' already exists` / `fatal: '<path>' is not an empty directory`

**含义**：目标目录已存在且非空。

**处理**：确认目录内是否有真实资产。有真实资产时不要删，改用别的目录名；确认是残留空壳再清理后重试。

### 1.4 `error: invalid reference: <base>`

**含义**：基点（分支名或提交号）不存在。

**处理**：`git branch --list` 与 `git log --oneline` 核对真实可用基点。

### 1.5 创建成功但落点不对，或已在隔离中又建了一个

**含义**：在链接 worktree 内再次执行 `git worktree add` 时，Git **不报错、返回成功**，但新目录会落在主工作区根或已有 worktree 的下一层，既违反落点硬规则，也构成重复隔离。

**处理**：

1. `git worktree list` 列出全部 worktree，确认实际落点与分支归属。
2. 落点不合预期的新 worktree 按第 5 节清理（`git worktree remove` + 删分支；残留的失效注册项按 2.2 定向移除，不要全仓 `git worktree prune`）。
3. 确需隔离时先按 `worktree-lifecycle.md` 第 1.2 节自检：当前已在隔离中就不重复创建，确认归属后复用。

## 2. 注册项与目录不一致

### 2.1 `fatal: '<path>' is a missing but locked working tree`

**含义**：worktree 目录已被删除，但注册项还在且带 `locked` 字段；锁由宿主或持有者放置，Git 不会自动清理锁定的注册项。实测锁定且目录缺失时 `git worktree list --porcelain` 的该条记录只有 `locked` 字段、不一定显示 `prunable`，不要因为没有 `prunable` 就当成不存在或直接删目录。

**处理**：

1. 先确认归属：看 `git worktree list --porcelain` 中包含该路径的**完整记录**（记录以空行分隔，`locked` / `prunable` 是同一条记录里的字段，不是下一行）。不属于自己或用户未确认废弃时，停下报告，不清理。
2. 属于自己且获用户授权清理后，先用 Git 解锁，再定向移除。禁止手删 `.git/worktrees/<id>/locked`，禁止用 `remove -f -f` 绕过锁，也不要跑全仓 `git worktree prune`：

```bash
git worktree unlock "<path>"
git worktree remove "<path>"
```

3. 未带 `locked` 字段、只是目录缺失只剩失效注册项的，直接 `git worktree remove "<path>"`（目录缺失时仍返回 0，且只移除这一条，其他会话的 prunable 保持不动）。

> 实测（Git 2.56.1.windows.1）：锁定且目录缺失时 `git worktree remove "<path>"` 报 `fatal: cannot remove a locked working tree`（退出码 128）；`git worktree unlock "<path>"` 后定向 remove 退出码 0，同仓库另一条 prunable 记录保持不动。

### 2.2 `git worktree list` 里出现已删除的路径

**含义**：同 2.1，只是还没有触发报错。

**处理**：先按完整记录看 `git worktree list --porcelain`（记录以空行分隔，`prunable` / `locked` 是同一条记录里的字段，不是下一行）区分自己的条目与其他会话的条目。只清自己那条用定向 `git worktree remove "<path>"`：目录已被手工删除时仍可执行，多家失效注册项并存时只移除目标那一条（实测退出码 0，其余 prunable 项保持不动）；带 `locked` 的按 2.1 先确认归属并获授权后解锁再移除。不要用全仓 `git worktree prune` 顺手清理——它会把其他会话的失效注册项一并清掉。

### 2.3 `git worktree list` 出现看不懂的转义路径

**含义**：路径含中文等非 ASCII 字符时，`git worktree list` 默认转义显示。

**处理**：加 `-z` 或用 `git -c core.quotepath=false worktree list` 看原始路径。这是显示问题，不是数据损坏。

### 2.4 `git status` / `git diff --name-only` 输出里的中文路径被转义成 `"\344\270\255..."`

**含义**：默认 `core.quotePath` 会把非 ASCII 路径转义显示，按路径做集合比对或截取会失真。

**处理**：脚本里取路径一律用 NUL 分隔的 `-z` 形式（`git status --porcelain=v1 -z --untracked-files=all`、`git diff --name-only -z`），路径原样输出、支持中文与空格；人工查看可临时用 `git -c core.quotepath=false status --short`。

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

### 3.3 隔离判定与实际位置不符

**含义**：直接比较 `git rev-parse --git-dir` 与 `--git-common-dir` 的输出字符串判定隔离状态。普通检出下后者输出相对路径 `.git`，链接 worktree 下输出绝对路径，直接比较会误判。

**处理**：用 `--path-format=absolute` 取绝对路径后再比较；Git 版本低于 2.31 时用 `pwd -P` 规范化取法，详见 `worktree-lifecycle.md` 第 1.2 节。

### 3.4 跑完测试后 worktree 里多出目录 / 状态条目失真

**含义**：编译与测试会在 worktree 里生成日志、缓存等被 `.gitignore` 忽略的目录（例如 `test/**/log/`），它们不是迁移或改动条目；另外 `git status --porcelain=v1 -z` 即使带 `-z`，未跟踪目录仍会折叠成 `?? newdir/` 一条，不加 `-uall` 会漏列未跟踪文件。

**处理**：用 `git check-ignore -v <路径>` 确认是忽略命中，忽略目录不计入状态条目，也不要删除或提交；统计与比对条目时统一用 `git status --porcelain=v1 -z --untracked-files=all`。

## 4. 分支与提交问题

### 4.1 worktree 内提交后主工作区看不到

**含义**：worktree 与主工作区共享对象库和分支引用，但各自的 index 与 HEAD 独立。主工作区需要 `git status` 才能看到分支前进了。

**处理**：`git branch --list "worktree/*"` 与 `git log worktree/<名>` 核对。

### 4.2 提交到了错误分支

**含义**：worktree 内 HEAD 落在了非预期分支。

**处理**：先 `git -C "worktree/<名>" branch --show-current` 确认当前分支，再决定 `git branch -f` 还是 cherry-pick。**不要**直接 `git reset --hard` 到别的项目或共享仓库，那会连带影响其他工作区。

## 5. 清理不彻底

### 5.1 `git worktree remove` 报 `contains modified or untracked files`

**处理**：先看清单再决定。确认可丢弃才用 `--force`；有需要保留的改动先复制到 worktree 外或用提交保留，确认保留完整后再移除。不使用 `git stash`：stash 列表整仓共享，一次 stash 会收走当前工作区的全部已跟踪改动；若该工作区混有他人的改动，会一并被带走（不会收集其他 worktree 的改动）。

### 5.2 移除后目录仍在

**含义**：Git 不跟踪空目录，`worktree/` 保留一个空壳目录是正常终态，不需要删。若确需清理，用普通目录删除命令处理空目录即可。

### 5.3 分支删除失败 `not fully merged`

**处理**：已合并用 `git branch -d`；确需强删用 `git branch -D`。强删前确认该分支提交已进入目标分支或已有备份。squash 合回后的分支在 Git 看来仍属未合并，必须用 `-D`。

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

### 6.7 用了 `git -C` 却以为已经切换工作目录

**含义**：在原会话里用 `git -C "worktree/<名>"` 操作新 worktree。会话的工作目录与 Git 根目录仍是主工作区，相对路径解析、默认 diff 范围、默认分支假设都仍指向主工作区，会话层面并未隔离。

**处理**：按规则 7 新建独立会话并绑定到该 worktree 路径，绑定核对与派发步骤见 `worktree-independent-session.md`。宿主缺少会话派发能力时停下报告，不在原会话继续操作该 worktree。

### 6.8 新建会话后仍落在主工作区

**含义**：在项目内新建了会话，但没把工作目录绑定到目标 worktree，宿主不会自动切到该分支。

**处理**：会话创建时显式指定 worktree 路径，并让该会话按 `worktree-independent-session.md` 第 2.3 节做三层核对（Git 层：`--show-toplevel`、`--git-dir`、`--git-common-dir`、`branch --show-current`；会话工作目录层：`pwd -W` 与 `--show-toplevel` 对照；宿主绑定层：回读宿主会话列表）。注意 `pwd` 在 Git Bash 下输出 `/g/...` 逻辑路径，与 Git 的 `D:/...` 形态不是同一形态，直接比字符串会误判成「不在 worktree 内」。核对不通过时不开工，回报实际路径与实际形态并停下。

### 6.9 基线验证失败分不清归属

**含义**：worktree 内编译或测试失败，分不清是既有失败还是本会话改动引入。

**处理**：按 `worktree-lifecycle.md` 第 1.6 节的归因顺序排查——先确认失败是否在基线提交上就已存在，再判断是否由依赖准备不完整导致。基线验证必须在迁移本会话改动**之前**完成，否则既有失败与迁移引入的失败会混在一起、无法区分。

**只读副本对照法**（要保留工作区现状、不能动其中任何文件时）：

```bash
# 固定记录的基线提交号，不要用 HEAD（HEAD 可能已前进或漂移）；每次导出到本次新建的独立目录
BASELINE="<基线提交号>"
COPY=$(mktemp -d)
git archive --format=tar "$BASELINE" | tar -xf - -C "$COPY"
rc=("${PIPESTATUS[@]}")
if [ "${rc[0]}" -ne 0 ] || [ "${rc[1]}" -ne 0 ]; then
  printf 'EXPORT_FAIL git=%s tar=%s，副本不可用，不要继续对照\n' "${rc[0]}" "${rc[1]}"
else
  echo EXPORT_OK
  # 之后才在 "$COPY" 上跑同一失败包或同一条命令，对照失败集合是否一致
fi
```

- 管道两端都要查退出码：`PIPESTATUS` 的 `git archive` 与 `tar` 任一非 0 都是导出失败，不能把不完整副本当基线；`git archive` 失败时 `tar` 可能只报 `This does not look like a tar archive`，只检查最后一条命令会误判。
- 每次运行用 `mktemp -d` 新建独立目录，不复用旧副本或固定 `/tmp` 文件名；旧副本可能残留前一次文件或已被改动。在 Windows 上让原生工具链进入副本执行时，路径先用 `cygpath -m "$COPY"` 转成 Windows 可访问形态。
- 边界：`git archive` 导出的是**该基线提交的内容**，不含未提交改动、未跟踪文件与 `.gitignore` 忽略目录。副本结论只回答「该失败是否在该基线提交上就存在」；失败若依赖本地未跟踪资产、环境变量或外部服务状态，要把这类差异写进报告，不能直接外推到完整环境。
- 禁止用 `git stash`、`git reset --hard`、`git clean`、`git checkout --` 做归因对照：它们会破坏要保留的工作区快照。
- `git archive` 要求 `$BASELINE` 在该仓库里存在；基线提交是记录下来的那一笔，若旧对象被清理（如浅克隆、`git gc --prune` 后）会导出失败，此时按 `EXPORT_FAIL` 报告，不拿 `HEAD` 顶替。
- 若任务是以已有 worktree 的工作区快照初始化新 worktree（`worktree-snapshot-init.md`），迁移的就是要验证的快照本身，此时顺序是先迁移后验证，失败归因用上述只读副本对照。

## 7. 排查用命令速查

```bash
git worktree list                              # 全部 worktree
git -c core.quotepath=false worktree list      # 不转义显示路径
git rev-parse --git-dir                       # gitdir 真实位置
git rev-parse --git-common-dir                # 共享仓库位置
git rev-parse --path-format=absolute --git-dir       # 绝对路径形式，隔离判定用
git rev-parse --path-format=absolute --git-common-dir # 绝对路径形式，隔离判定用
git rev-parse --show-superproject-working-tree        # 非空即在子模块内
git worktree list --porcelain                  # 按完整记录看 prunable/locked 字段，确认失效注册项归属
git worktree remove "<path>"                   # 定向移除自己的失效注册项（未锁定且目录缺失亦可）
git worktree unlock "<path>"                   # 仅确认归属并获用户授权后解除 locked 锁
git branch --list "worktree/*"                 # 本 skill 创建的分支
```

## 8. references

- 创建、隔离自检与基线验证口径见 `worktree-lifecycle.md`
- 跨会话外来改动的检测协议、归属判定矩阵与迁移流程见 `worktree-isolation.md`
- 合回请求内容、前置复验、冲突处理与终态见 `worktree-merge-back.md`
- 独立会话承载流程、绑定核对与能力边界见 `worktree-independent-session.md`
