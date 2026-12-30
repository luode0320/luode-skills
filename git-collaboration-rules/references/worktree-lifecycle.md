# Worktree 硬规则与生命周期

本文件是 `git-collaboration-rules` 中 Worktree 规则的 owner（合并自原 `git-worktree-rules`），只在创建、使用或清理 worktree 时按需读取。

## 0. 八条硬规则

| # | 规则 | 具体口径 |
|---|---|---|
| 1 | 落点固定 | 新 worktree 一律创建在**当前项目根目录的 `worktree/` 子目录**下，目录名即 worktree 名 |
| 2 | 分支前缀 | 新分支一律使用 `worktree/` 前缀，分支名建议 `worktree/<worktree名>` |
| 3 | 忽略规则 | 项目 `.gitignore` 必须包含 `worktree/`，保证 worktree 目录不进版本控制 |
| 4 | 生命周期 | 用完必须清理：`git worktree remove` + 删分支 + 定向移除自己的失效注册项（只用定向 `git worktree remove`，禁止用全仓 `git worktree prune` 代替），不遗留注册项与目录 |
| 5 | 跨会话隔离与合回 | 检测到用户正在使用的主分支已被另一个会话推进时，停止在主工作区继续改动，按规则 8 请求确认创建隔离 worktree，确认后转入隔离并按规则 7 交给独立新会话完成本会话任务；任务完成且经用户主动确认后，用 squash 语义一次性合回用户主分支 |
| 6 | 隔离自检与失败处置 | 创建前先确认当前是否已在隔离工作区，已在隔离中则确认归属后复用、不重复创建；创建因权限或沙箱失败时停下并报告，不降级为在主工作区就地继续 |
| 7 | 独立会话承载 | 新增 worktree 必须由**独立新会话**承载：该会话的工作目录与 Git 根目录均为这个 worktree。禁止在原会话里继续操作新 worktree |
| 8 | 创建前用户确认 | 每次新增 worktree 前，必须先向用户呈现确认清单并取得用户明确确认，确认后才可创建 worktree 并派发独立新会话；未确认时只做只读准备，不得创建 worktree、不得新建独立会话 |

规则 3 落地在**被开 worktree 的那个项目**的 `.gitignore`，不是本仓库自己的 `.gitignore`。

规则 5 的判定与执行见 `worktree-isolation.md` 与 `worktree-merge-back.md`；规则 7 的承载流程见 `worktree-independent-session.md`；规则 8 的确认清单与处置见 §1.5.1。

## 1. 创建流程

§1.1–§1.3 的检查与探测是只读准备，可在请求确认前执行；§1.4 的 `.gitignore` 写入、§1.5.2 的创建、§1.6 的依赖准备和基线验证、§1.7 的独立会话派发一律在 §1.5.1 取得用户明确确认后才执行。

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
| 同名分支存在、没有对应 worktree 注册项 | `git branch --list` 命中 | 按第 1.5.2 节判断能否复用分支；不复用也不重置 |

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

原生能力不满足这两条时，改用 §1.5.2 的 `git worktree add` 路径。原生能力创建出的 worktree 仍须按规则 7 交给**独立新会话**承载，详见 `worktree-independent-session.md`。使用原生能力创建前同样按 §1.5.1 向用户呈现清单并取得明确确认，原生能力不豁免创建确认。

### 1.4 补 .gitignore 规则

前置条件：已按 §1.5.1 取得用户明确确认；用户未确认时不执行本节写入。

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

#### 1.5.1 创建前用户确认（强制）

任何新增 worktree——新建分支、复用同名资源（原分支无独有提交）、宿主原生能力创建、工作区快照初始化、规则 5 触发的隔离——都必须先完成本节确认。没有例外，也没有「默认开 worktree」的自动创建。

向用户呈现确认清单至少包含：

- 触发来源与原因（用户要求、规则 5 检测到主分支被其他会话推进、复用同名资源、快照初始化等）；
- worktree 名与落点绝对路径 `<项目根>/worktree/<名>`；
- 分支名 `worktree/<名>` 与基点（默认 `HEAD` 或基线提交号）；
- 同名目录、注册项、分支的现状与计划处置方式（存在时）；
- **将新建的独立会话窗口**：会话标题与任务摘要，以及该会话将绑定到上述 worktree；
- 计划执行的创建后准备（依赖准备与编译/测试基线验证）。

收到用户**明确肯定**的答复后才执行 §1.4 的写入、§1.5.2 的创建、§1.6 的依赖准备与 §1.7 的独立会话派发。用户未回复、答复模糊、拒绝或只表达「想开隔离」但未确认上述清单，均不算确认：停在只读准备阶段，不执行 `git worktree add`、不调用宿主原生创建、不新建独立会话、不写 `.gitignore`。用户当轮说「创建 worktree」「开隔离」只启动只读准备与确认请求，不直接创建；上一轮的创建意图也不能当本轮确认。

确认通过后创建并派发独立会话，完成后向用户回报 worktree 路径、分支名和独立会话信息。已在当前隔离区内继续工作（§1.2）不新建 worktree，不需要创建确认。

#### 1.5.2 创建

```bash
# 在项目根执行，目录名建议用任务短名
git worktree add -b worktree/<worktree名> "worktree/<worktree名>" HEAD
```

要点：

- 路径必须是**相对项目根**的 `worktree/<名>`，不要用绝对路径，也不要用 `../` 逃到项目外。
- 分支必须带 `worktree/` 前缀。已有同名分支时必须同时满足两点才可复用：`git log --oneline "refs/heads/worktree/<名>" --not <基点> --` 输出为空（无独有提交），且 `git rev-parse "refs/heads/worktree/<名>"` 与 `git rev-parse <基点>` 的提交 ID 相同（分支正指向基点）。（命令里必须写全 `refs/heads/` 并以 `--` 收尾：`worktree/<名>` 与仓库里同名的 `worktree/` 目录冲突，会报 `ambiguous argument`。）两点都满足且按 §1.5.1 取得用户明确确认后，才执行 `git worktree add "worktree/<名>" "worktree/<名>"`（不带 `-b`，也不要用 `-B` 重置）。只看独有提交为空不够：分支停在基点之前的旧提交时独有提交同样为空，复用会把新 worktree 建在落后于基点的旧基线上。有独有提交、提交 ID 不同或该分支正被别的 worktree 检出时停下确认，不得重置分支。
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

基线验证分两级：先跑一次编译确认新 worktree 能构建，再跑一次测试确认基线用例通过。**编译通过不等于基线可用**，不能据此宣称功能已验证。基线已失败时报告失败用例与输出并询问用户是继续排查还是带着已知失败继续开发，不得静默跳过，也不得算成本轮改动引入的问题。归因顺序：先确认失败是否在基线提交上就已存在（本会话尚未改动时即可判定），再判断是否由依赖准备不完整导致；只读副本对照方法见 `worktree-troubleshooting.md` 第 6.9 节；以已有 worktree 工作区快照初始化新 worktree 的专用流程见 `worktree-snapshot-init.md`。

依赖安装需要网络或写系统目录而失败时，报告失败原因，不跳过安装直接宣称环境就绪。

### 1.7 独立会话承载

新增 worktree 必须由独立新会话承载，禁止在原会话里继续操作新 worktree；执行步骤、绑定核对与宿主能力边界见 `worktree-independent-session.md`。

用户要求「以某个已有 worktree 的代码为准」新建 worktree 时，对齐的是该 worktree 的工作区快照而非提交，流程独立成文，见 `worktree-snapshot-init.md`。

## 2. 使用纪律

### 2.1 隔离边界

- worktree 与主工作区**共享同一个 `.git` 仓库**，提交、分支、stash 是共享资源，不存在物理隔离。
- 同一个分支**不能**同时被两个 worktree 检出（Git 会直接拒绝）；要并行就开不同分支。分支已是 `worktree/` 且各有独立会话绑定时，并发改动该 worktree 是允许的（见 §2.2），不因并发触发隔离。
- 主工作区有未提交改动时，新 worktree **只含 HEAD 的内容**，不含那些改动。带**本会话自己**的改动过去，先提交再在新 worktree 复用该提交，或按 `worktree-isolation.md` 的迁移协议逐文件迁移；主工作区里混有**别人**的改动时规则 5 生效：禁止用 `git stash` 搬运，同样只按迁移协议搬运本会话自己的文件，交集冲突硬停。任何情况下都不把 `git stash` 当搬运手段——stash 列表是整个仓库共享的，而一次 `git stash` 会收走执行它的那个工作区里全部已跟踪改动；主工作区里混有别人的改动时，这些改动会一起被带走。它不会收集其他 worktree 的改动。

### 2.2 并行写入隔离

- **worktree 内可并发写入同一目录**：分支已是 `worktree/` 且各有绑定到该 worktree 的独立会话（规则 7 三层绑定核对通过）时，这些会话可以并发修改**同一个 worktree** 的代码。worktree 之间靠独立目录与独立检出并存，不按 worktree 数量限制并发；这是允许的并行形态，不触发规则 5 的跨会话隔离。
- 同一时刻不同 worktree 可改不同文件；多个会话改**同一个 worktree 内的同一个文件**时必须显式协调写集（谁写哪些路径、先后顺序），否则会互相覆盖；写同一文件不做静默并发。判定口径与 subagent 并行的 write set 口径一致。
- 并发会话各自按 §2.4 记录写入前基线，写入前闸门只在**自己绑定 worktree 内**判定；其他会话在同一 worktree 的新增改动属于已知并发写集，须在基线登记时并入写集，避免误判为外来增量触发隔离。
- 同分支、同工作区的多会话协作（不建 worktree、不切分支）按 `same-branch-multi-session.md` 执行；本节 worktree 内并发规则只适用于 `worktree/` 分支且已绑定独立会话的情形，两者不混用。

### 2.3 目录结构关系

worktree 位于项目根的 `worktree/` 子目录内，因此主仓库 `git status` 会看到 `worktree/`（除非被 `.gitignore` 忽略），所以规则 3 必须落地；worktree 内部**不会**递归出现自己的 `worktree/` 目录，因为它不是被跟踪内容。

### 2.4 跨会话写入闸门

进入实质执行阶段前、在任何写操作之前记录会话基线；此后**每次写文件前**跑一次写入前闸门，长任务在每个阶段检查点复检一次。基线四要素、检测盲区与归属判定矩阵见 `worktree-isolation.md`；要点：

- 基线四要素：基线提交号、基线分支名、持有该分支的工作区路径、基线工作区状态快照，另记基线脏文件的 `git hash-object` 内容指纹。
- 闸门看三件事：当前 HEAD 是否偏离基线、状态快照是否出现基线时不存在的新条目、基线脏文件指纹是否变化。
- 命中「有人推进了主分支」且新条目不在本会话写集内 → 停止主工作区写入，按规则 5 与 §1.5.1 请求确认创建隔离 worktree；确认后才转入隔离流程，未确认时保持只读等待。
- 基线存量脏文件不算外来增量，其存在**不**触发隔离；与本会话写集相交时先向用户确认是否可接管。
- 处理外来改动**禁止**使用 `git stash`、`git reset --hard`、`git clean`，它们都可能毁掉当前工作区里他人的未提交成果。
- 已登记同分支协作 peer 的已知提交或写集内增量，按 `same-branch-multi-session.md` 判为已知并发并更新基线，不误触发隔离；未知来源、越界或写集重叠仍按本节闸门处理。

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
