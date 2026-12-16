# Worktree 硬规则与生命周期

本文件是 `git-collaboration-rules` 中 Worktree 规则的 owner（合并自原 `git-worktree-rules`），只在创建、使用或清理 worktree 时按需读取。

## 0. 七条硬规则

| # | 规则 | 具体口径 |
|---|---|---|
| 1 | 落点固定 | 新 worktree 一律创建在**当前项目根目录的 `worktree/` 子目录**下，目录名即 worktree 名 |
| 2 | 分支前缀 | 新分支一律使用 `worktree/` 前缀，分支名建议 `worktree/<worktree名>` |
| 3 | 忽略规则 | 项目 `.gitignore` 必须包含 `worktree/`，保证 worktree 目录不进版本控制 |
| 4 | 生命周期 | 用完必须清理：`git worktree remove` + 删分支 + 定向移除自己的失效注册项（只用定向 `git worktree remove`，禁止用全仓 `git worktree prune` 代替），不遗留注册项与目录 |
| 5 | 跨会话隔离与合回 | 检测到用户正在使用的主分支已被另一个会话推进时，停止在主工作区继续改动，默认开 worktree 隔离，并按规则 7 交给独立新会话完成本会话任务；任务完成且经用户主动确认后，用 squash 语义一次性合回用户主分支 |
| 6 | 隔离自检与失败处置 | 创建前先确认当前是否已在隔离工作区，已在隔离中则确认归属后复用、不重复创建；创建因权限或沙箱失败时停下并报告，不降级为在主工作区就地继续 |
| 7 | 独立会话承载 | 新增 worktree 必须由**独立新会话**承载：该会话的工作目录与 Git 根目录均为这个 worktree。禁止在原会话里继续操作新 worktree |

规则 3 落地在**被开 worktree 的那个项目**的 `.gitignore`，不是本仓库自己的 `.gitignore`。

规则 5 的判定与执行见 `worktree-isolation.md` 与 `worktree-merge-back.md`；规则 7 的承载流程见 `worktree-independent-session.md`。

## 1. 创建流程

### 1.1 前置检查

```bash
git rev-parse --show-toplevel
git rev-parse --is-inside-work-tree

# 确认 worktree/ 不会被版本控制跟踪
git check-ignore -v worktree/ || echo "需要补 .gitignore 规则"

# 目标名是否已经有注册项（含目录已缺失的失效注册项）或分支
git worktree list --porcelain
git branch --list "worktree/<名>"
```

前置检查不通过时先补齐再创建，不要先创建后补救。

同名资源已有登记时按情形处理：清理一律定向 `git worktree remove`，禁止用全仓 `git worktree prune` 代替。`git worktree list --porcelain` 按空行分隔成多条记录，每条以 `worktree <路径>` 开头，`branch`、`locked`、`prunable` 等都是**同一条记录内**的字段，不是独立行记录；判断归属要看完整记录，不能拿 `prunable` 的下一行拼路径。列出所有失效或锁定记录：

```bash
git worktree list --porcelain | awk 'BEGIN { RS=""; ORS="\n\n" } /(^|\n)(prunable|locked)( |\n|$)/ { print }'
```

| 情形 | 判定 | 动作 |
|---|---|---|
| 同名 worktree 目录与注册项都在用 | 对应记录有 `worktree` 路径，且没有 `prunable`、`locked` 字段 | 先按第 1.2 节确认归属：自己的或用户指定的才复用，否则换名字 |
| 同名注册项已失效（目录被手工删除、未锁定） | 同一条记录带 `prunable` 字段 | 定向清理这一条：`git worktree remove "worktree/<名>"`；目录缺失时仍可执行、退出码 0，且不影响其他会话的 prunable 注册项 |
| 同名注册项带 `locked` 字段（目录缺失时也可能不显示 `prunable`） | 同一条记录带 `locked <原因>` | 锁由宿主或持有者放置，先停下确认归属与废弃；属于自己且获用户授权时才 `git worktree unlock "<路径>"` 再定向 remove，禁止手删 `.git/worktrees/<id>/locked`，禁止用 `remove -f -f` 绕过锁（见 `worktree-troubleshooting.md` 第 2.1 节） |
| 同名分支存在、没有对应 worktree 注册项 | `git branch --list` 命中 | 按第 1.5 节判断能否复用分支；不复用也不重置 |

全仓 `git worktree prune` 会清掉仓库里**所有**未锁定的失效注册项，包括其他会话留下的登记；禁止用它做清理，也不以「当前记录看起来只剩自己的失效项」为由使用它——其他会话可能刚留下新记录，定向 `git worktree remove` 已能处理目录缺失的失效项，不需要全仓 prune。

### 1.2 隔离自检

创建前先确认当前是否已经处在隔离工作区里。已经有隔离区时再建会得到嵌套 worktree，两套隔离互相干扰。

```bash
# 本工作区 git 目录与共享仓库目录的绝对路径；普通检出时两者相同
git rev-parse --path-format=absolute --git-dir
git rev-parse --path-format=absolute --git-common-dir

# 子模块守卫：输出非空即表示当前在子模块内
git rev-parse --show-superproject-working-tree
```

| 情形 | 判定 | 动作 |
|---|---|---|
| 两个路径相同，子模块守卫为空 | 普通检出，未隔离 | 继续走创建流程 |
| 两个路径不同 | 已在链接 worktree 中 | 不再创建；确认归属后复用当前隔离区 |
| 两个路径相同，子模块守卫非空 | 位于子模块内 | 按普通检出处理，子模块自带独立仓库 |

判定必须比较**绝对路径**：`git rev-parse --git-common-dir` 在普通检出下输出相对路径 `.git`，在链接 worktree 下输出绝对路径，直接比较字符串会误判。Git 版本低于 2.31 不支持 `--path-format=absolute` 时：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" && pwd -P)
```

已在隔离中时的处理：

- 不再执行 `git worktree add`，避免嵌套。实测在链接 worktree 内再建 worktree，Git 不报错、返回成功，但新目录会落在主工作区根或已有 worktree 的下一层，既违反落点硬规则也构成重复隔离。
- 复用前先确认归属：当前隔离区必须属于本会话或本任务，且分支与任务目标兼容。归属不明、属于其他会话或与任务目标冲突时，停下向用户确认，不得直接写入他人的隔离区。
- 记录当前隔离区路径与分支名，继续在隔离区内工作。当前会话的工作目录与 Git 根目录若已是该隔离区，则已满足规则 7；否则按 `worktree-independent-session.md` 交给独立会话承载。
- 当前隔离区由外部管理时，只做只读识别，不擅自清理、不改分支、不合回；它是宿主或其他会话的资产，处置权归其所有者。
- 隔离区落点不是本 skill 约定的项目根 `worktree/` 子目录时，只要隔离有效就不强制搬迁；搬迁会引入无谓复制与冲突风险。

### 1.3 宿主原生隔离能力优先

宿主若提供原生 worktree 创建能力（会话派发工具的 worktree 位置参数、专用 worktree 命令等），优先使用；原生能力负责目录放置、分支创建与清理登记。

使用原生能力时，本 skill 的硬约束继续生效，不因原生工具而豁免：

- 落点仍是当前项目根的 `worktree/` 子目录；
- 分支名仍用 `worktree/` 前缀。

原生能力不满足这两条时，改用 §1.5 的 `git worktree add` 路径。原生能力创建出的 worktree 仍须按规则 7 交给**独立新会话**承载，详见 `worktree-independent-session.md`。

### 1.4 补 .gitignore 规则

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

### 1.5 创建

```bash
# 在项目根执行，目录名建议用任务短名
git worktree add -b worktree/<worktree名> "worktree/<worktree名>" HEAD
```

要点：

- 路径必须是**相对项目根**的 `worktree/<名>`，不要用绝对路径，也不要用 `../` 逃到项目外。
- 分支必须带 `worktree/` 前缀。已有同名分支时必须同时满足两点才可复用：`git log --oneline "refs/heads/worktree/<名>" --not <基点> --` 输出为空（无独有提交），且 `git rev-parse "refs/heads/worktree/<名>"` 与 `git rev-parse <基点>` 的提交 ID 相同（分支正指向基点）。（命令里必须写全 `refs/heads/` 并以 `--` 收尾：`worktree/<名>` 与仓库里同名的 `worktree/` 目录冲突，会报 `ambiguous argument`。）两点都满足才直接 `git worktree add "worktree/<名>" "worktree/<名>"`（不带 `-b`，也不要用 `-B` 重置）。只看独有提交为空不够：分支停在基点之前的旧提交时独有提交同样为空，复用会把新 worktree 建在落后于基点的旧基线上。有独有提交、提交 ID 不同或该分支正被别的 worktree 检出时停下确认，不得重置分支。
- 基点默认 `HEAD`。用户指定基点时用对应提交或分支。
- 因规则 5 触发而创建的 worktree，基点用**基线提交号**而不是 `HEAD`，避免把他人推进的改动带进本会话范围。

创建后校验：

```bash
git worktree list                      # 目标 worktree 在列
git -C "worktree/<名>" rev-parse --show-toplevel   # 指向项目内 worktree 路径
git -C "worktree/<名>" branch --show-current        # 输出 worktree/<名>
git -C "worktree/<名>" status --short               # 应为空
```

### 1.6 依赖准备与基线验证

worktree 只共享 Git 对象库，不共享依赖目录与构建产物。依赖按项目实际使用的包管理器与锁文件重新准备，不套用固定命令清单；项目根 README、Makefile 或 CI 配置里已有约定准备命令的，以约定为准。

| 判据 | 执行 | 依据 |
|---|---|---|
| 存在 `package.json` | 按锁文件选包管理器：`package-lock.json` → `npm ci`，`pnpm-lock.yaml` → `pnpm install`，`yarn.lock` → `yarn install` | 锁文件 |
| 存在 `go.mod` | `go mod download` | `go.mod` |
| 存在 `Cargo.toml` | `cargo build` | `Cargo.toml` |
| 存在 `pyproject.toml` | 按项目既有方式安装（poetry / uv / pip） | 项目配置 |
| 存在 `requirements.txt` | `pip install -r requirements.txt` | `requirements.txt` |

基线验证分两级：先跑一次编译确认新 worktree 能构建，再跑一次测试确认基线用例通过。**编译通过不等于基线可用**，不能据此宣称功能已验证。基线已失败时报告失败用例与输出并询问用户是继续排查还是带着已知失败继续开发，不得静默跳过，也不得算成本轮改动引入的问题。归因顺序：先确认失败是否在基线提交上就已存在（本会话尚未改动时即可判定），再判断是否由依赖准备不完整导致；只读副本对照方法见 `worktree-troubleshooting.md` 第 6.9 节。

依赖安装需要网络或写系统目录而失败时，报告失败原因，不跳过安装直接宣称环境就绪。

### 1.7 独立会话承载

新增 worktree 必须由独立新会话承载，禁止在原会话里继续操作新 worktree；执行步骤、绑定核对与宿主能力边界见 `worktree-independent-session.md`。

### 1.8 以已有 worktree 的工作区为准初始化新 worktree

用户要求「以某个已有 worktree 的代码为准」新建 worktree 时，要对齐的不是提交，而是源 worktree 的**工作区快照**：已跟踪的修改文件 + 未跟踪且未被忽略的文件。源侧改动通常还没提交、两边 HEAD 常停在同一个提交上——只对齐提交会得到 0 改动，新 worktree 工作区是空的。

与第 1.6 节、`worktree-isolation.md` 第 9 节的区别：那边是「先验证基线、再迁移本会话的增量改动」；这里迁移的就是整份快照本身，所以先迁移、后验证，失败归因用只读副本对照（`worktree-troubleshooting.md` 第 6.9 节）。

**分工**：复制文件是写入目标 worktree 的动作，按规则 7 由**绑定到目标 worktree 的独立会话**执行（三层绑定核对先通过，见 `worktree-independent-session.md` 第 2.3 节）。派发它的会话只负责创建 worktree 与派发，不向目标 worktree 复制文件；源 worktree 全程只读。


**前置检查**（任一条不满足就停下报告，不自动处理）：

```bash
SRC="<源 worktree 绝对路径>"
TGT="<目标 worktree 绝对路径>"

# 判定 NUL 清单是否完整：缺少结尾 NUL 的截断残片不会进入 read 循环体而会留在变量里，非空即视为读取不完整；打开重定向失败同样返回非零
manifest_complete() {
  local last=""
  if [ ! -f "$1" ] || [ ! -r "$1" ]; then return 1; fi
  { while IFS= read -r -d '' last; do :; done; } < "$1" || return 1
  [ -z "$last" ]
}

# 预检全部通过才写 preflight.ok 标记；任一命令失败、临时写入失败或任一阻断项存在都不允许复制
preflight() {
  copy_done=0
  TMPD=$(mktemp -d) || { printf 'PREFLIGHT_FAIL mktemp\n'; TMPD=""; return 1; }
  BLOCKERS="$TMPD/blockers"; PF_IO_FAIL=0
  fail_git() { printf '%s rc=%s\n' "$1" "$2" >> "$BLOCKERS" || PF_IO_FAIL=1; }
  blockf() { printf "$@" >> "$BLOCKERS" || PF_IO_FAIL=1; }
  : > "$BLOCKERS" || { printf 'PREFLIGHT_FAIL tmp write\n'; return 1; }
  printf 'probe\n' >> "$BLOCKERS" && [ -s "$BLOCKERS" ] || { printf 'PREFLIGHT_FAIL tmp write\n'; return 1; }
  : > "$BLOCKERS" || { printf 'PREFLIGHT_FAIL tmp write\n'; return 1; }

  # 两侧必须是同一基线提交；HEAD 不同或取不到都阻断，不代做分支合并
  src_head=$(git -C "$SRC" rev-parse HEAD) || fail_git "git rev-parse SRC" "$?"
  tgt_head=$(git -C "$TGT" rev-parse HEAD) || fail_git "git rev-parse TGT" "$?"
  printf 'SRC_HEAD %s\nTGT_HEAD %s\n' "$src_head" "$tgt_head"
  printf '%s\n' "$src_head" > "$TMPD/src.head" || PF_IO_FAIL=1
  printf '%s\n' "$tgt_head" > "$TMPD/tgt.head" || PF_IO_FAIL=1
  if [ -n "$src_head" ] && [ -n "$tgt_head" ] && [ "$src_head" != "$tgt_head" ]; then
    blockf 'HEAD_DIFF src=%s tgt=%s\n' "$src_head" "$tgt_head"
  fi

  # 目标侧必须干净：不吃掉上次残留的未跟踪文件，也避免覆盖目标已有状态
  git -C "$TGT" status --porcelain=v1 -z --untracked-files=all > "$TMPD/tgt.status.before.z" || fail_git "git status TGT" "$?"
  if [ -s "$TMPD/tgt.status.before.z" ]; then blockf 'BLOCK: target not clean\n'; fi
  # 目标侧非跟踪目录（含空目录）：只作信息提示，是否阻断取决于是否与源快照路径重叠
  git -C "$TGT" ls-files --others --directory -z > "$TMPD/tgt.others.z" || fail_git "git ls-files TGT others" "$?"
  : > "$TMPD/tgt.dirs.z" || PF_IO_FAIL=1
  if ! manifest_complete "$TMPD/tgt.others.z"; then PF_IO_FAIL=1; fi
  if ! { while IFS= read -r -d '' d; do
      case "$d" in
        */) printf '%s\0' "${d%/}" >> "$TMPD/tgt.dirs.z" || PF_IO_FAIL=1 ;;  # 只有以 / 结尾的条目才是目录，普通未跟踪文件不列入
      esac
    done < "$TMPD/tgt.others.z"; }; then PF_IO_FAIL=1; fi

  # 记录源侧迁移前状态与快照清单（全程 -z NUL 分隔）
  git -C "$SRC" status --porcelain=v1 -z --untracked-files=all > "$TMPD/src.status.before.z" || fail_git "git status SRC" "$?"
  git -C "$SRC" ls-files -m -z > "$TMPD/src.mod.z" || fail_git "git ls-files SRC -m" "$?"
  git -C "$SRC" ls-files --others --exclude-standard -z > "$TMPD/src.untracked.z" || fail_git "git ls-files SRC others" "$?"
  if ! manifest_complete "$TMPD/src.mod.z"; then fail_git "src.mod manifest_read" 1; fi
  if ! manifest_complete "$TMPD/src.untracked.z"; then fail_git "src.untracked manifest_read" 1; fi
  cat "$TMPD/src.mod.z" "$TMPD/src.untracked.z" > "$TMPD/src.files.raw.z" || fail_git "cat src files" "$?"
  sort -z -u "$TMPD/src.files.raw.z" -o "$TMPD/src.files.z" || fail_git "sort src files" "$?"

  if ! manifest_complete "$TMPD/src.status.before.z"; then fail_git "src.status.before manifest_read" 1; fi
  # 只允许已跟踪修改（" M"）与未跟踪文件（"??"）；逐条读 NUL，禁止用 tr 把 NUL 路径转成文本行
  while IFS= read -r -d '' entry; do
    xy=${entry:0:2}
    case "$xy" in
      " M"|"??") ;;
      *) blockf 'BLOCK status=%s path=%q\n' "$xy" "${entry:3}" ;;
    esac
  done < "$TMPD/src.status.before.z"

  # 软链接（跟踪模式 120000；索引 160000 子模块/嵌套仓库）与未合并索引同样不覆盖
  git -C "$SRC" ls-files -s -z > "$TMPD/src.index.z" || fail_git "git ls-files SRC -s" "$?"
  if ! manifest_complete "$TMPD/src.index.z"; then fail_git "src.index manifest_read" 1; fi
  while IFS= read -r -d '' entry; do
    case "$entry" in
      "120000 "*$'\t'*) blockf 'SYMLINK tracked %q\n' "${entry#*$'\t'}" ;;
      "160000 "*$'\t'*) blockf 'GITLINK %q\n' "${entry#*$'\t'}" ;;
    esac
  done < "$TMPD/src.index.z"
  # 未跟踪符号链接：工作区文件系统标记为链接即拦下（ls-files --others 只输出裸路径，不带 120000 模式）
  if ! manifest_complete "$TMPD/src.files.z"; then fail_git "src.files manifest_read" 1; fi
  while IFS= read -r -d '' f; do
    if [ -L "$SRC/$f" ]; then blockf 'SYMLINK path=%q\n' "$f"; fi
  done < "$TMPD/src.files.z"
  git -C "$SRC" ls-files -u > "$TMPD/src.unmerged" || fail_git "git ls-files SRC -u" "$?"
  if [ -s "$TMPD/src.unmerged" ]; then blockf 'BLOCK: unmerged entries\n'; fi

  # 目标侧路径类型与忽略冲突：源快照路径的任一父路径不得是符号链接或非目录文件（含被忽略的同名文件），
  # 叶子不得是符号链接或目录；也不得命中忽略规则。check_tgt_paths 返回非 0 表示有冲突
  check_tgt_paths() {
    local rc=0 f rest prefix part ig_rc
    if [ ! -f "$1" ] || [ ! -r "$1" ]; then printf 'TGT_PATHCHECK_FAIL manifest_unreadable %q\n' "$1"; return 1; fi
    if ! manifest_complete "$1"; then printf 'TGT_PATHCHECK_FAIL manifest_read %q\n' "$1"; return 1; fi
    if ! { while IFS= read -r -d '' f; do
      rest="$f"; prefix=""
      while :; do
        case "$rest" in
          */*)
            part=${rest%%/*}; rest=${rest#*/}
            if [ -n "$prefix" ]; then prefix="$prefix/$part"; else prefix="$part"; fi
            if [ -L "$TGT/$prefix" ]; then printf 'TGT_TYPE_CONFLICT symlink-parent %q\n' "$prefix"; rc=1; break; fi
            if [ -e "$TGT/$prefix" ] && [ ! -d "$TGT/$prefix" ]; then printf 'TGT_TYPE_CONFLICT parent %q\n' "$prefix"; rc=1; break; fi
            ;;
          *) break ;;
        esac
      done
      if [ -L "$TGT/$f" ]; then printf 'TGT_TYPE_CONFLICT symlink %q\n' "$f"; rc=1
      elif [ -d "$TGT/$f" ]; then printf 'TGT_TYPE_CONFLICT dir %q\n' "$f"; rc=1; fi
      git -C "$TGT" check-ignore -q -- "$f"; ig_rc=$?
      case "$ig_rc" in
        0) printf 'IGNORE_CONFLICT %q\n' "$f"; rc=1 ;;
        1) ;;
        *) printf 'IGNORE_CHECK_FAIL rc=%s %q\n' "$ig_rc" "$f"; rc=1 ;;
      esac
    done < "$1"; }; then
      printf 'TGT_PATHCHECK_FAIL manifest_read %q\n' "$1"; return 1
    fi
    return "$rc"
  }
  check_tgt_paths "$TMPD/src.files.z" > "$TMPD/tgt.pathcheck"; pc_rc=$?
  if [ "$pc_rc" -ne 0 ]; then
    if [ -s "$TMPD/tgt.pathcheck" ]; then cat "$TMPD/tgt.pathcheck" >> "$BLOCKERS" || PF_IO_FAIL=1
    else blockf 'TGT_PATHCHECK_FAIL rc=%s\n' "$pc_rc"; fi
  fi

  # 目标侧非跟踪目录：只提示；仅当与源快照路径重叠（同名或作为父目录）才阻断交给用户确认
  # 读不到清单或重定向失败一律返回非 0（fail-closed），不把“没读到”当成“无重叠”
  tgt_dir_overlaps() {
    local dirs=$1 files=$2 d f overlap rc=0
    if [ ! -f "$dirs" ] || [ ! -r "$dirs" ]; then printf 'TGT_DIRCHECK_FAIL manifest_unreadable %q\n' "$dirs"; return 2; fi
    if [ ! -f "$files" ] || [ ! -r "$files" ]; then printf 'TGT_DIRCHECK_FAIL manifest_unreadable %q\n' "$files"; return 2; fi
    if ! manifest_complete "$dirs"; then printf 'TGT_DIRCHECK_FAIL read %q\n' "$dirs"; return 2; fi
    if ! manifest_complete "$files"; then printf 'TGT_DIRCHECK_FAIL read %q\n' "$files"; return 2; fi
    if ! { while IFS= read -r -d '' d; do
        printf 'TGT_DIR %q\n' "$d"
        overlap=0
        if ! { while IFS= read -r -d '' f; do
          case "$f" in
            "$d"|"$d"/*) overlap=1; break ;;
          esac
        done < "$files"; }; then printf 'TGT_DIRCHECK_FAIL read %q\n' "$files"; return 2; fi
        if [ "$overlap" -eq 1 ]; then printf 'TGT_DIR_OVERLAP %q\n' "$d"; rc=1; fi
      done < "$dirs"; }; then printf 'TGT_DIRCHECK_FAIL read %q\n' "$dirs"; return 2; fi
    return "$rc"
  }
  tgt_dir_overlaps "$TMPD/tgt.dirs.z" "$TMPD/src.files.z" > "$TMPD/tgt.dircheck"; td_rc=$?
  if [ "$td_rc" -ne 0 ]; then
    if [ -s "$TMPD/tgt.dircheck" ]; then cat "$TMPD/tgt.dircheck" >> "$BLOCKERS" || PF_IO_FAIL=1
    else blockf 'TGT_DIRCHECK_FAIL rc=%s\n' "$td_rc"; fi
  elif ! { while IFS= read -r line; do printf '%s\n' "$line"; done < "$TMPD/tgt.dircheck"; }; then PF_IO_FAIL=1
  fi

  # 源文件原始字节指纹（不经过 Git 行尾规范），用于捕获状态码不变但内容已变的漂移
  hash_source() {
    local f h
    if [ ! -f "$1" ] || [ ! -r "$1" ]; then return 1; fi
    if ! manifest_complete "$1"; then return 1; fi
    if ! { while IFS= read -r -d '' f; do
      h=$(sha256sum < "$SRC/$f") || return 1
      printf '%s\n' "${h%% *}"
    done < "$1"; }; then return 1; fi
  }
  hash_source "$TMPD/src.files.z" > "$TMPD/src.sha.before" || blockf 'FINGERPRINT_FAIL\n'

  if [ "$PF_IO_FAIL" -ne 0 ]; then printf 'PREFLIGHT_FAIL temp_io\n'; return 1; fi
  if [ -s "$BLOCKERS" ]; then cat "$BLOCKERS"; printf 'PREFLIGHT_FAIL\n'; return 1; fi
  # 标记带本次预检令牌，先写临时文件并核验，再 mv 成 preflight.ok；写失败不留下可被误认的标记
  token="ok-$$-$RANDOM$RANDOM"
  if ! { printf '%s\n' "$token" > "$TMPD/preflight.ok.tmp" && [ "$(cat "$TMPD/preflight.ok.tmp" 2>/dev/null)" = "$token" ] && mv -f -- "$TMPD/preflight.ok.tmp" "$TMPD/preflight.ok" && [ "$(cat "$TMPD/preflight.ok" 2>/dev/null)" = "$token" ]; }; then
    rm -f -- "$TMPD/preflight.ok.tmp" "$TMPD/preflight.ok" 2>/dev/null || true
    printf 'PREFLIGHT_FAIL marker_write\n'; return 1
  fi
  printf 'PREFLIGHT_OK\n'
}
preflight
```

- 预检由 `preflight()` 把阻断项写入 `$TMPD/blockers`：两侧 HEAD 不同报 `HEAD_DIFF`；状态码只允许 `" M"` 与 `"??"`，其余报 `BLOCK`；软链接/子模块/未合并索引、目标侧不干净、`TGT_TYPE_CONFLICT`（目标叶子或任一父路径是符号链接、非目录父路径或目录）、`IGNORE_CONFLICT` / `IGNORE_CHECK_FAIL`、`TGT_DIR_OVERLAP` 都阻断；任一 Git 命令或临时写入失败由 `fail_git` / `PF_IO_FAIL` 记录（输出 `PREFLIGHT_FAIL temp_io`），`mktemp`、临时写入或标记写入失败分别输出 `PREFLIGHT_FAIL mktemp` / `tmp write` / `marker_write`。统一收集后输出清单并打印 `PREFLIGHT_FAIL`；只有全部通过才生成本次预检令牌 `ok-...`，先写 `$TMPD/preflight.ok.tmp`、读回核验后再用 `mv -f` 落地为 `$TMPD/preflight.ok` 并再次核验，全部通过才打印 `PREFLIGHT_OK`；任一步失败删除临时文件与旧的 `preflight.ok`，输出 `PREFLIGHT_FAIL marker_write`。凡有阻断项都交出清单停下由用户裁决，不自动删改；迁移段要求 `preflight.ok` 非空且内容为 `ok-` 令牌，缺失、为空或不是令牌（含 `$TMPD` 为空）时直接 `PREFLIGHT_REQUIRED`，不执行任何复制。预检生成的 NUL 清单（`tgt.others.z`、`src.status.before.z`、`src.index.z`、`src.files.z` 等）若以缺少结尾 NUL 的截断残片结束，`manifest_complete` 判定读取不完整并记入阻断项（`* manifest_read`），同样输出 `PREFLIGHT_FAIL`；预检入口同时把同 shell 完成标志 `copy_done` 重置为 0。
- `TGT_DIR` 只列出目标侧已存在的非跟踪目录（含不进 `git status` 的空目录；普通未跟踪文件不列入），只作信息提示，本身不阻断；任何 `TGT_DIR` 路径与源快照路径相同，或源快照路径以它作为父目录时，输出 `TGT_DIR_OVERLAP` 阻断并停下由用户确认是否删除目标侧目录：目标侧同名目录存在时，`cp -p` 把源文件复制到目录路径上不会报错，而是把文件落进目录内部（实测退出码 0）；源路径与目录重叠的后果与目标侧目录本身是否为跟踪内容无关，不能因为目录未跟踪就跳过确认。源快照路径的父路径在目标侧若已存在且是非目录（包括被忽略、不进 `git status` 的同名文件），或叶子/父路径是符号链接（可能指向 worktree 外），预检一律报 `TGT_TYPE_CONFLICT` 阻断，不执行复制；`check_tgt_paths` 非 0 退出却没有输出时补报 `TGT_PATHCHECK_FAIL`。两个清单（`tgt.dirs.z` / `src.files.z`）任一不存在、不可读或读取中途失败都必须 fail-closed：分别报 `TGT_PATHCHECK_FAIL manifest_unreadable` / `manifest_read` 或 `TGT_DIRCHECK_FAIL manifest_unreadable` / `read`，不得把“没读到清单”当成“无冲突、无重叠”；清单末尾缺少结尾 NUL 的截断残片同样按读取失败处理（`check_tgt_paths` 报 `TGT_PATHCHECK_FAIL manifest_read`，`tgt_dir_overlaps` 报 `TGT_DIRCHECK_FAIL read <清单>`），不得当成正常 EOF。
- 目标侧忽略冲突一律阻断（不设 `.gitignore` 例外）：复制后命中忽略规则的文件在目标 `git status` 中会被吞掉，导致状态比对失真；`check-ignore` 退出码既不是 0 也不是 1（如 128）时输出 `IGNORE_CHECK_FAIL`，同样停下报告。
- 未跟踪符号链接靠工作区 `-L` 判出（`git ls-files --others` 只输出裸路径、不带 120000 模式；已跟踪符号链接由索引 120000 模式判出）。Windows 下 Git Bash 无管理员权限或未启用 `winsymlinks:nativestrict` 时，`ln -s` 会静默降级成普通文件副本，`-L` 与模式检查都识别不出（实测 Git 2.56.1.windows.1），降级出的文件会被当作新文件整体复制；来源可能是 Linux/macOS 或启用过原生链接时，迁移前先人工核对源侧是否含未跟踪符号链接。
- 预检通过后到复制前还会再复核：源侧 HEAD、状态或原始字节指纹变化报 `SRC_HEAD_DRIFT` / `SRC_STATUS_DRIFT` / `SRC_BYTES_DRIFT`（命令失败报 `SRC_HEAD_FAIL` / `SRC_STATUS_FAIL` / `FINGERPRINT_FAIL`）；目标侧 HEAD、状态、路径类型变化报 `TGT_HEAD_DRIFT` / `TGT_STATUS_DRIFT` / `TGT_TYPE_DRIFT`（命令失败报 `TGT_HEAD_FAIL` / `TGT_STATUS_FAIL`）；预检后目标侧新增的非跟踪目录与源快照路径重叠报 `TGT_DIR_OVERLAP` + `TGT_DIR_DRIFT`（扫描或清单失败报 `TGT_OTHERS_FAIL` / `TGT_DIRS_FAIL` / `TGT_DIRCHECK_FAIL`）。开始复核前先清理旧的 `copy.ok`、`copy.ok.tmp` 与 `copy.failed`，清理失败输出 `COPY_MARKER_FAIL` 并中止；`preflight.ok` 缺失、为空或内容不是 `ok-` 令牌时直接 `PREFLIGHT_REQUIRED` 并中止。任一项漂移都输出 `COPY_ABORTED` 停下重来，不复制任何文件；复制中出错输出 `MKDIR_FAIL <路径>` / `COPY_FAIL <路径>`，源清单读不到输出 `SRC_LIST_FAIL`，随后同样 `COPY_ABORTED`。只有复制全部成功才用同一预检令牌写 `copy.ok`（先写临时文件、读回核验后 `mv` 落地并再次核验），写不成功输出 `COPY_MARKER_FAIL` 并最终 `COPY_ABORTED`；任何中止都会写 `copy.failed` 并尝试删除旧的 `copy.ok`，防止残留标记被校验段误认。迁移入口先把同 shell 完成标志 `copy_done` 重置为 0，只有复制全部成功且 `copy.ok` 写入并核验通过后才置 1；校验段要求 `copy_done` 为 1，即使旧 `copy.ok` 令牌仍匹配、`copy.failed` 也没写出来，本次迁移未完成同样报 `VALIDATE_REQUIRED copy_not_completed`。清单截断在迁移前复核同样 fail-closed：`hash_source` 失败报 `FINGERPRINT_FAIL`，`tgt.others.pre` 截断报 `TGT_DIRS_FAIL`，复制前 `src.files.z` 截断报 `SRC_LIST_FAIL`。
- 源侧状态为空说明没有工作区快照可搬，按提交对齐处理：目标分支基点取源侧 HEAD 即可。

**迁移**（路径全程保持 `-z` NUL 分隔，中文、带空格与换行路径都不转义；用 `cp -p` 保留 mtime；不要用 `git checkout` / `git restore` 搬源 worktree 的未提交改动）：

```bash
# 复制前复核：必须有同一次预检写出的 preflight.ok；源侧 HEAD/状态/字节指纹、目标侧 HEAD/状态/路径类型/目录重叠都不得漂移
failed=0
copy_done=0
pf_tok=""
if [ -z "$TMPD" ] || [ ! -f "$TMPD/preflight.ok" ] || [ ! -s "$TMPD/preflight.ok" ]; then printf 'PREFLIGHT_REQUIRED\n'; failed=1
else
  pf_tok=$(cat "$TMPD/preflight.ok" 2>/dev/null)
  case "$pf_tok" in ok-*) ;; *) printf 'PREFLIGHT_REQUIRED\n'; pf_tok=""; failed=1 ;; esac
fi
if [ "$failed" -eq 0 ] && ! rm -f -- "$TMPD/copy.ok" "$TMPD/copy.ok.tmp" "$TMPD/copy.failed"; then printf 'COPY_MARKER_FAIL\n'; failed=1; fi
if [ "$failed" -eq 0 ]; then
  src_head_now=$(git -C "$SRC" rev-parse HEAD) || { printf 'SRC_HEAD_FAIL\n'; failed=1; }
  if [ "$failed" -eq 0 ] && ! printf '%s\n' "$src_head_now" | cmp -s - "$TMPD/src.head"; then printf 'SRC_HEAD_DRIFT\n'; failed=1; fi
  if [ "$failed" -eq 0 ]; then
    git -C "$SRC" status --porcelain=v1 -z --untracked-files=all > "$TMPD/src.status.pre" || { printf 'SRC_STATUS_FAIL\n'; failed=1; }
  fi
  if [ "$failed" -eq 0 ] && ! cmp -s "$TMPD/src.status.pre" "$TMPD/src.status.before.z"; then printf 'SRC_STATUS_DRIFT\n'; failed=1; fi
  if [ "$failed" -eq 0 ]; then
    hash_source "$TMPD/src.files.z" > "$TMPD/src.sha.pre" || { printf 'FINGERPRINT_FAIL\n'; failed=1; }
  fi
  if [ "$failed" -eq 0 ] && ! cmp -s "$TMPD/src.sha.before" "$TMPD/src.sha.pre"; then printf 'SRC_BYTES_DRIFT\n'; failed=1; fi
fi
if [ "$failed" -eq 0 ]; then
  tgt_head_now=$(git -C "$TGT" rev-parse HEAD) || { printf 'TGT_HEAD_FAIL\n'; failed=1; }
  if [ "$failed" -eq 0 ] && ! printf '%s\n' "$tgt_head_now" | cmp -s - "$TMPD/tgt.head"; then printf 'TGT_HEAD_DRIFT\n'; failed=1; fi
  if [ "$failed" -eq 0 ]; then
    git -C "$TGT" status --porcelain=v1 -z --untracked-files=all > "$TMPD/tgt.status.pre" || { printf 'TGT_STATUS_FAIL\n'; failed=1; }
  fi
  if [ "$failed" -eq 0 ] && ! cmp -s "$TMPD/tgt.status.pre" "$TMPD/tgt.status.before.z"; then printf 'TGT_STATUS_DRIFT\n'; failed=1; fi
  if [ "$failed" -eq 0 ]; then
    check_tgt_paths "$TMPD/src.files.z" > "$TMPD/tgt.pathcheck.pre"
    if [ "$?" -ne 0 ]; then cat "$TMPD/tgt.pathcheck.pre"; printf 'TGT_TYPE_DRIFT\n'; failed=1; fi
  fi
  # 预检后目标侧新增的非跟踪目录（不进 git status）同样要复核，重叠即中止
  if [ "$failed" -eq 0 ]; then
    git -C "$TGT" ls-files --others --directory -z > "$TMPD/tgt.others.pre" || { printf 'TGT_OTHERS_FAIL\n'; failed=1; }
  fi
  if [ "$failed" -eq 0 ]; then
    : > "$TMPD/tgt.dirs.pre" || { printf 'TGT_DIRS_FAIL\n'; failed=1; }
  fi
  if [ "$failed" -eq 0 ] && ! manifest_complete "$TMPD/tgt.others.pre"; then printf 'TGT_DIRS_FAIL\n'; failed=1; fi
  if [ "$failed" -eq 0 ]; then
    if ! { while IFS= read -r -d '' d; do
        case "$d" in
          */) printf '%s\0' "${d%/}" >> "$TMPD/tgt.dirs.pre" || { printf 'TGT_DIRS_FAIL\n'; failed=1; } ;;
        esac
      done < "$TMPD/tgt.others.pre"; }; then printf 'TGT_DIRS_FAIL\n'; failed=1; fi
  fi
  if [ "$failed" -eq 0 ]; then
    tgt_dir_overlaps "$TMPD/tgt.dirs.pre" "$TMPD/src.files.z" > "$TMPD/tgt.dircheck.pre"; td_rc=$?
    if [ "$td_rc" -ne 0 ]; then
      if [ -s "$TMPD/tgt.dircheck.pre" ]; then cat "$TMPD/tgt.dircheck.pre"; else printf 'TGT_DIRCHECK_FAIL rc=%s\n' "$td_rc"; fi
      printf 'TGT_DIR_DRIFT\n'; failed=1
    fi
  fi
fi
if [ "$failed" -eq 0 ]; then
  if ! manifest_complete "$TMPD/src.files.z"; then printf 'SRC_LIST_FAIL\n'; failed=1; fi
fi
if [ "$failed" -eq 0 ]; then
  if ! { while IFS= read -r -d '' f; do
      parent=${f%/*}; [ "$parent" = "$f" ] && parent=.   # 参数展开取父目录，不用 $(dirname)（会吞掉目录名末尾换行）
      mkdir -p -- "$TGT/$parent" || { printf 'MKDIR_FAIL %q\n' "$f"; failed=1; break; }
      cp -p -- "$SRC/$f" "$TGT/$f" || { printf 'COPY_FAIL %q\n' "$f"; failed=1; break; }
    done < "$TMPD/src.files.z"; }; then printf 'SRC_LIST_FAIL\n'; failed=1; fi
fi
if [ "$failed" -eq 0 ]; then
  if ! { printf '%s\n' "$pf_tok" > "$TMPD/copy.ok.tmp" && [ "$(cat "$TMPD/copy.ok.tmp" 2>/dev/null)" = "$pf_tok" ] && mv -f -- "$TMPD/copy.ok.tmp" "$TMPD/copy.ok" && [ "$(cat "$TMPD/copy.ok" 2>/dev/null)" = "$pf_tok" ]; }; then
    rm -f -- "$TMPD/copy.ok.tmp" "$TMPD/copy.ok" 2>/dev/null || true
    printf 'COPY_MARKER_FAIL\n'; failed=1
  fi
fi
if [ "$failed" -eq 0 ]; then copy_done=1; fi
if [ "$failed" -ne 0 ]; then
  # 中止时落 copy.failed 并尝试作废旧 copy.ok，避免残留文件被校验段误认
  if [ -n "$TMPD" ] && [ -d "$TMPD" ]; then
    printf 'aborted\n' > "$TMPD/copy.failed" 2>/dev/null || true
    rm -f -- "$TMPD/copy.ok" "$TMPD/copy.ok.tmp" 2>/dev/null || true
  fi
  printf 'COPY_ABORTED\n'
fi
```

- 复制失败立即停止并报告失败路径，不要带着半套文件继续做校验或宣称完成；失败后目标侧可能已有部分文件，交用户确认清理，不自动执行 `git clean` / `git reset --hard`。
- `git ls-files -m` 会把**已删除**的文件也列出来（源路径不存在），删除项必须在前置检查就拦下；漏拦会在指纹/复制阶段失败停下。
- `--exclude-standard` 排除 `.gitignore` 忽略的目录（构建缓存、测试日志、本地生成的配置缓存等），它们不进快照，需在报告里列明；被忽略的资产若被编译或测试依赖，迁移后要重新生成再验证。
- 仅换行差异（CRLF 抖动）的文件同样会出现在 `git ls-files -m` 里，照样复制，不要手工剔除。
- `git diff --name-only` 与不带 `-z` 的 `git status` 默认按 `core.quotePath` 转义中文路径；脚本里取路径一律用 `-z`（或 `git -c core.quotepath=false`）。

**迁移后校验**（全部通过才算完成，任一项不过就停下报告）：

```bash
# 1) 状态字节级一致（条目、状态码、顺序全同）；验证命令自身失败必须显式报出，不能把取空输出当成一致
# 没有同一次预检写出的 preflight.ok，或迁移未完成（同 shell 的 copy_done 不为 1，或 copy.ok 缺失/不符），就不执行校验写文件，全部报未验证
pf_ok=1
pf_tok=""
if [ -z "$TMPD" ] || [ ! -f "$TMPD/preflight.ok" ] || [ ! -s "$TMPD/preflight.ok" ]; then printf 'VALIDATE_REQUIRED\n'; pf_ok=0
else
  pf_tok=$(cat "$TMPD/preflight.ok" 2>/dev/null)
  case "$pf_tok" in ok-*) ;; *) printf 'VALIDATE_REQUIRED\n'; pf_ok=0; pf_tok="" ;; esac
fi
if [ "$pf_ok" -eq 1 ]; then
  if [ "${copy_done:-0}" != "1" ] || [ -e "$TMPD/copy.failed" ] || [ ! -f "$TMPD/copy.ok" ] || [ ! -s "$TMPD/copy.ok" ] || [ "$(cat "$TMPD/copy.ok" 2>/dev/null)" != "$pf_tok" ]; then
    printf 'VALIDATE_REQUIRED copy_not_completed\n'; pf_ok=0
  fi
fi
val_ok=$pf_ok
if [ "$pf_ok" -eq 1 ]; then
  git -C "$SRC" status --porcelain=v1 -z --untracked-files=all > "$TMPD/src.status.z" || { printf 'VALIDATE_FAIL git status SRC\n'; val_ok=0; }
  git -C "$TGT" status --porcelain=v1 -z --untracked-files=all > "$TMPD/tgt.status.z" || { printf 'VALIDATE_FAIL git status TGT\n'; val_ok=0; }
fi
if [ "$val_ok" -eq 1 ]; then
  cmp -s "$TMPD/src.status.z" "$TMPD/tgt.status.z" && echo STATUS_SAME || echo STATUS_DIFF
else
  echo STATUS_UNVERIFIED
fi

# 2) 路径集合一致：NUL 全程保留（不用 tr 转成文本行，路径含换行也不失真），按 NUL 排序后比对
if [ "$val_ok" -eq 1 ]; then
  { while IFS= read -r -d '' entry; do printf '%s\0' "${entry:3}"; done < "$TMPD/src.status.z"; } | sort -z > "$TMPD/src.paths.z"
  rc=("${PIPESTATUS[@]}")
  { while IFS= read -r -d '' entry; do printf '%s\0' "${entry:3}"; done < "$TMPD/tgt.status.z"; } | sort -z > "$TMPD/tgt.paths.z"
  rc2=("${PIPESTATUS[@]}")
  if [ "${rc[0]}" -ne 0 ] || [ "${rc[1]}" -ne 0 ] || [ "${rc2[0]}" -ne 0 ] || [ "${rc2[1]}" -ne 0 ]; then
    printf 'VALIDATE_FAIL paths rc=%s,%s,%s,%s\n' "${rc[0]}" "${rc[1]}" "${rc2[0]}" "${rc2[1]}"
    echo PATHS_UNVERIFIED
  else
    cmp -s "$TMPD/src.paths.z" "$TMPD/tgt.paths.z" && echo PATHS_SAME || echo PATHS_DIFF
    tr -cd '\000' < "$TMPD/src.paths.z" | wc -c   # 条目数（NUL 分隔符个数）
  fi
else
  echo PATHS_UNVERIFIED
fi

# 3) 逐文件原始字节一致（不要用 git hash-object：它按行尾规范过，验不出 CRLF 差异）
if [ "$pf_ok" -eq 1 ]; then
  if [ ! -f "$TMPD/src.files.z" ] || [ ! -r "$TMPD/src.files.z" ]; then
    printf 'VALIDATE_FAIL src files manifest_unreadable\n'; echo BYTES_UNVERIFIED
  elif ! manifest_complete "$TMPD/src.files.z"; then
    printf 'VALIDATE_FAIL src files read\n'; echo BYTES_UNVERIFIED
  elif ! { while IFS= read -r -d '' f; do
      cmp -s -- "$SRC/$f" "$TGT/$f" || printf 'BYTE_DIFF %q\n' "$f"
    done < "$TMPD/src.files.z"; }; then
    printf 'VALIDATE_FAIL src files read\n'; echo BYTES_UNVERIFIED
  fi
else
  echo BYTES_UNVERIFIED
fi

# 4) diff 汇总一致（只统计已跟踪改动，不含未跟踪文件；git diff 失败同样上报）
if [ "$pf_ok" -eq 1 ]; then
  for d in "$SRC" "$TGT"; do
    if git -C "$d" diff --numstat > "$TMPD/diff.numstat"; then
      awk -v tag="$d" '{a+=$1; z+=$2; n++} END {print tag " added=" a " deleted=" z " files=" n}' "$TMPD/diff.numstat"
    else
      printf 'VALIDATE_FAIL git diff %s\n' "$d"
    fi
  done
else
  echo DIFF_UNVERIFIED
fi

# 5) 源侧终态复核：状态与原始字节指纹都必须与迁移前一致；取不到就报未验证
if [ "$pf_ok" -eq 1 ]; then
  git -C "$SRC" status --porcelain=v1 -z --untracked-files=all > "$TMPD/src.status.final.z"; s_rc=$?
  if [ "$s_rc" -ne 0 ]; then printf 'VALIDATE_FAIL git status final SRC\n'; echo SRC_UNVERIFIED
  elif cmp -s "$TMPD/src.status.final.z" "$TMPD/src.status.before.z"; then echo SRC_UNTOUCHED
  else echo SRC_CHANGED; fi
  if hash_source "$TMPD/src.files.z" > "$TMPD/src.sha.after"; then
    cmp -s "$TMPD/src.sha.before" "$TMPD/src.sha.after" && echo SRC_BYTES_UNTOUCHED || echo SRC_BYTES_CHANGED
  else
    printf 'FINGERPRINT_FAIL\n'; echo SRC_BYTES_UNVERIFIED
  fi
else
  echo SRC_UNVERIFIED
  echo SRC_BYTES_UNVERIFIED
fi

# 6) 编译闸门（见 baseline-compile-gate.md）与本 worktree 的测试基线
```

- `$TMPD`、`preflight.ok`、`copy.ok` 与函数 `hash_source` 来自前置检查与迁移，必须与它们在同一 shell 会话中执行；校验段要求 `preflight.ok` 非空且内容为 `ok-` 令牌，否则输出 `VALIDATE_REQUIRED`；预检通过但迁移未完成时输出 `VALIDATE_REQUIRED copy_not_completed`，包括存在 `copy.failed`、没有 `copy.ok`、`copy.ok` 为空或内容与 `preflight.ok` 令牌不一致（例如 `COPY_ABORTED` 或标记写失败留下旧文件）。两种情况后续各项都只报 `STATUS_UNVERIFIED` / `PATHS_UNVERIFIED` / `BYTES_UNVERIFIED` / `DIFF_UNVERIFIED` / `SRC_UNVERIFIED` / `SRC_BYTES_UNVERIFIED`，不写任何文件、不误报一致。校验命令自身失败也按未验证上报：`git status` 失败输出 `VALIDATE_FAIL git status SRC` / `TGT`，路径集合生成任一环节失败输出 `VALIDATE_FAIL paths rc=...` 与 `PATHS_UNVERIFIED`，`git diff --numstat` 失败输出 `VALIDATE_FAIL git diff <worktree>`，指纹命令失败输出 `FINGERPRINT_FAIL` 与 `SRC_BYTES_UNVERIFIED`。校验段还要求同 shell 完成标志 `copy_done=1`（只有迁移段复制全部成功并核验 `copy.ok` 后才置 1，预检与迁移入口都会把它重置为 0），并与 `copy.failed` 不存在、`copy.ok` 非空且令牌一致共同判定迁移完成；即使旧 `copy.ok` 令牌仍匹配且 `copy.failed` 未写出，`copy_done` 不为 1 也输出 `VALIDATE_REQUIRED copy_not_completed`。
- `git status --porcelain=v1 -z` 即使带 `-z`，未跟踪目录仍会折叠成 `?? newdir/` 一条；要逐文件列出未跟踪文件必须同时加 `--untracked-files=all`，否则条目数与字节比对都会失真。
- 第 3 步只打印 `BYTE_DIFF` 行：没有输出且两侧条目数一致才算通过；报出 `BYTES_UNVERIFIED` 时不得当作通过。第 3 步与第 5 步在读取 `src.files.z` 前核验清单存在且可读：清单缺失或不可读输出 `VALIDATE_FAIL src files manifest_unreadable` 与 `BYTES_UNVERIFIED`，第 5 步另输出 `FINGERPRINT_FAIL` 与 `SRC_BYTES_UNVERIFIED`；清单读取中途失败或末尾缺少结尾 NUL 被截断（`manifest_complete` 判定不完整）输出 `VALIDATE_FAIL src files read` 与 `BYTES_UNVERIFIED`，第 5 步另输出 `FINGERPRINT_FAIL` 与 `SRC_BYTES_UNVERIFIED`，都不得静默当成无差异。
- 校验通过后跑编译闸门；编译不过不得宣称迁移完成。
- 运行编译与测试后，worktree 里会出现被 `.gitignore` 忽略的日志/缓存目录（如 `test/**/log/`）；用 `git check-ignore -v <路径>` 确认是忽略命中，它们不计入状态条目，也不要删除或提交。

**回报**：两侧 HEAD、条目数、`STATUS_SAME` / `PATHS_SAME` / `SRC_UNTOUCHED` / `SRC_BYTES_UNTOUCHED` 结果、`BYTE_DIFF` 行数、diff 汇总、编译退出码、跳过的忽略目录清单与未验证项。

## 2. 使用纪律

### 2.1 隔离边界

- worktree 与主工作区**共享同一个 `.git` 仓库**，提交、分支、stash 是共享资源，不存在物理隔离。
- 同一个分支**不能**同时被两个 worktree 检出（Git 会直接拒绝）；要并行就开不同分支。分支已是 `worktree/` 且各有独立会话绑定时，并发改动该 worktree 是允许的（见 §2.2），不因并发触发隔离。
- 主工作区有未提交改动时，新 worktree **只含 HEAD 的内容**，不含那些改动。带**本会话自己**的改动过去，先提交再在新 worktree 复用该提交，或按 `worktree-isolation.md` 的迁移协议逐文件迁移；主工作区里混有**别人**的改动时规则 5 生效：禁止用 `git stash` 搬运，同样只按迁移协议搬运本会话自己的文件，交集冲突硬停。任何情况下都不把 `git stash` 当搬运手段——stash 列表是整个仓库共享的，而一次 `git stash` 会收走执行它的那个工作区里全部已跟踪改动；主工作区里混有别人的改动时，这些改动会一起被带走。它不会收集其他 worktree 的改动。

### 2.2 并行写入隔离

- **worktree 内可并发写入同一目录**：分支已是 `worktree/` 且各有绑定到该 worktree 的独立会话（规则 7 三层绑定核对通过）时，这些会话可以并发修改**同一个 worktree** 的代码。worktree 之间靠独立目录与独立检出并存，不按 worktree 数量限制并发；这是允许的并行形态，不触发规则 5 的跨会话隔离。
- 同一时刻不同 worktree 可改不同文件；多个会话改**同一个 worktree 内的同一个文件**时必须显式协调写集（谁写哪些路径、先后顺序），否则会互相覆盖；写同一文件不做静默并发。判定口径与 subagent 并行的 write set 口径一致。
- 并发会话各自按 §2.4 记录写入前基线，写入前闸门只在**自己绑定 worktree 内**判定；其他会话在同一 worktree 的新增改动属于已知并发写集，须在基线登记时并入写集，避免误判为外来增量触发隔离。

### 2.3 目录结构关系

worktree 位于项目根的 `worktree/` 子目录内，因此主仓库 `git status` 会看到 `worktree/`（除非被 `.gitignore` 忽略），所以规则 3 必须落地；worktree 内部**不会**递归出现自己的 `worktree/` 目录，因为它不是被跟踪内容。

### 2.4 跨会话写入闸门

进入实质执行阶段前、在任何写操作之前记录会话基线；此后**每次写文件前**跑一次写入前闸门，长任务在每个阶段检查点复检一次。基线四要素、检测盲区与归属判定矩阵见 `worktree-isolation.md`；要点：

- 基线四要素：基线提交号、基线分支名、持有该分支的工作区路径、基线工作区状态快照，另记基线脏文件的 `git hash-object` 内容指纹。
- 闸门看三件事：当前 HEAD 是否偏离基线、状态快照是否出现基线时不存在的新条目、基线脏文件指纹是否变化。
- 命中「有人推进了主分支」且新条目不在本会话写集内 → 按规则 5 转入隔离流程。
- 基线存量脏文件不算外来增量，其存在**不**触发隔离；与本会话写集相交时先向用户确认是否可接管。
- 处理外来改动**禁止**使用 `git stash`、`git reset --hard`、`git clean`，它们都可能毁掉当前工作区里他人的未提交成果。

## 3. 清理流程

任务完成后必须清理，不得把注册项和目录留在仓库里：

```bash
# 1. 移除 worktree：先看有无未提交改动，按现场只选一条执行，只执行一次
git -C "worktree/<名>" status --short

#   常规（无未提交改动，或目录已丢失只剩未锁定失效注册项）：
git worktree remove "worktree/<名>"
#   有未提交改动且确认全部可丢弃时，才改用下面这一条替代上一条（不要两条都跑）：
# git worktree remove --force "worktree/<名>"

# 2. 第 1 步成功（退出码 0）后删除对应分支
git branch -d worktree/<名>      # 已合并；squash 合回或确认需强删时改用 -D

# 3. 复核终态
git worktree list --porcelain
git branch --list "worktree/*"
git status --short
```

- worktree 内有未提交改动时 `remove` 会失败；确认改动可丢弃后再用 `--force`，否则先把改动搬回主工作区。`remove` 失败（含带 `locked` 字段的注册项）不得继续删分支，也不要用 `remove -f -f` 绕过锁。
- 带 `locked` 字段的注册项按 `worktree-troubleshooting.md` 第 2.1 节处理：先确认归属，属于自己且获用户授权后 `git worktree unlock "<路径>"` 再定向 `remove`，禁止手删 `.git/worktrees/<id>/locked`。
- 分支已合并到目标分支时用 `git branch -d`；未合并需要强删时才用 `-D`。squash 合回后的分支属未合并，必须用 `-D`。
- 清理完成后 `worktree/` 目录可能仍存在但为空，Git 不跟踪空目录，属正常终态。
- **未合回的成果不得在收口时清掉**：用户未确认合回或冲突未裁决时，worktree 与分支必须保留，状态标记「已完成待合回」。
- 失效注册项只用定向 `git worktree remove "worktree/<名>"` 清理：目录已被手工删除时它照样成功（退出码 0）且只移除这一条；按完整记录看 `git worktree list --porcelain` 的 `prunable` / `locked` 字段（属于同一条记录，不是下一行）。**禁止用全仓 `git worktree prune` 代替定向清理**——它会把仓库里其他会话的失效注册项一并清掉。
- 复核终态时 `git worktree list` 里可能还有别的会话的 worktree，只看自己那条是否已消失即可。

## 4. 常见问题排查

详细排查步骤见 `worktree-troubleshooting.md`。高频三点：

1. **`fatal: 'xxx' is already used by worktree at ...`** —— 目标分支已被别的 worktree 检出，换分支名或先移除那个 worktree。
2. **`fatal: 'xxx' is a missing but locked working tree`** —— 目录已被手工删除但注册项还在：未锁定的直接定向 `git worktree remove "worktree/<名>"` 清掉这一条；带 `locked` 字段的先确认归属，属于自己且获授权后 `git worktree unlock "<路径>"` 再定向 remove（见 `worktree-troubleshooting.md` 第 2.1 节）；不要手删 `locked` 文件，禁止用全仓 `git worktree prune` 代替。
3. **主仓库 `git status` 出现 `?? worktree/`** —— `.gitignore` 没生效，补 `worktree/` 规则。
