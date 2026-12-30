# 独立会话承载 worktree

本文件是 Worktree 第 7 条硬规则「新增 worktree 必须由独立新会话承载」的执行细则 owner，只在新增或接管 worktree 时读取。落点与分支命名见 `worktree-lifecycle.md`，隔离判定与迁移见 `worktree-isolation.md`；同分支、同工作区的协助会话（不建 worktree、不切分支）见 `same-branch-multi-session.md`。

## 1. 为什么必须换会话

worktree 的隔离是**文件系统与 Git 检出**层面的：两个目录各自持有自己的文件树与当前分支。但会话的工作目录和 Git 根目录是会话的属性，不随 worktree 目录存在而改变。

| 位置 | 工作目录 | Git 根目录 | 是否隔离 |
|---|---|---|---|
| 当前会话，继续在主工作区操作新 worktree | 主工作区 | 主仓库 `.git` | **否**，会话层面未隔离 |
| 独立新会话，绑定到新 worktree | worktree 目录 | worktree 自身路径（`--show-toplevel`） | **是**，会话与 Git 检出同时隔离 |

「Git 根目录」指会话的 Git 检出根目录，取 `git rev-parse --show-toplevel`。工作目录与 Git 根目录**同时**落在该 worktree，才算满足规则 7。

只把路径写进命令（`git -C`）不等于切换工作目录。会话仍以主工作区为根，路径解析、相对路径、默认 diff 范围、默认分支假设都仍指向主工作区，谈不上 worktree 的隔离机制。

宿主实测：同一项目内新建会话不会自动切到某个 worktree 分支；必须显式把工作目录绑定到该 worktree 路径。

## 2. 执行流程

### 2.1 创建 worktree

先按 `worktree-lifecycle.md` 第 1.5.1 节向用户呈现确认清单（含将新建的独立会话标题与任务摘要）并取得明确确认；未确认不进入本节。确认后按 `worktree-lifecycle.md` 第 1.5.2 节创建，产出目录 `worktree/<名>` 与分支 `worktree/<名>`。

### 2.2 新建独立会话并绑定到该 worktree

独立会话派发在创建确认通过后执行；未确认时不得提前新建会话窗口。

宿主若提供会话派发能力，按「工作目录 + 已有 worktree」的方式新建会话：

```json
{
  "title": "<worktree 名> 独立会话",
  "workspace_dir": "<项目根绝对路径>",
  "location": {
    "mode": "existing_worktree",
    "worktree_dir": "<worktree 绝对路径>"
  },
  "content": "<任务首条消息>"
}
```

要点：

- `location.mode` 用「复用已有 worktree」，因为 worktree 已在第 2.1 步创建完成，不要让宿主再新建一次。
- `workspace_dir` 指向**项目根**，`worktree_dir` 指向新建的 worktree 绝对路径。
- 首条消息要写清任务目标，并要求该会话先做绑定核对（见 2.3）；核对命令与期望值（worktree 路径、分支名、`--git-dir`）直接写进消息，不让子会话自己猜。派发首条消息至少包含：
  - 目标 worktree 路径与分支名；
  - 三层绑定核对命令与期望输出，不通过就停下回报；
  - 若含初始化快照迁移：源 worktree 路径、迁移与校验步骤（`worktree-snapshot-init.md`）与预期条目数；
  - 编译闸门与测试档位；
  - 失败归因方法（`worktree-troubleshooting.md` 第 6.9 节）；
  - 纪律：只在本 worktree 写，不修改源 worktree 与主工作区，不提交、不推送；
  - 回报方式：以跨会话消息回报父会话，附命令证据与未验证项清单。
- 宿主没有会话派发能力时，**停下向用户报告**，说明缺少创建独立会话的手段；不要在当前会话里继续操作这个新 worktree。

### 2.3 新会话内的三层绑定核对

新会话必须先核对，确认自己的工作目录与 Git 检出根目录确实落在该 worktree，再动手。核对分三层，三层全部通过才开工。

**第一层：Git 层（会话的 Git 根目录与分支）**

```bash
# 在会话工作目录执行，再在目标 worktree 里执行同样四条，逐条对照
git rev-parse --show-toplevel         # Git 检出根目录
git rev-parse --path-format=absolute --git-dir
git rev-parse --path-format=absolute --git-common-dir   # 与上一行不同即在链接 worktree 内
git branch --show-current              # 应为 worktree/<名>
```

**`Git 根目录` 取 `git rev-parse --show-toplevel` 的输出，不是 `--git-dir`。** 实测（Git 2.56.1）：链接 worktree 内 `--git-dir` 输出的是 `<主仓库>/.git/worktrees/<名>`，不等于 worktree 自身路径；`--show-toplevel` 才输出 worktree 自身路径；普通检出下 `--show-toplevel` 输出主仓库路径。用 `--git-dir` 与 worktree 路径做等值比较会误判。

这一层要对照的是**两边都由 Git 输出**的同名结果，形态一致，可直接等值比较。其中 `--git-dir` 是最直接的隔离身份凭据：链接 worktree 内它指向 `<主仓库>/.git/worktrees/<名>`，主工作区里它指向 `<主仓库>/.git`，两者不可能相同。会话的 `--git-dir` 必须与目标 worktree 的 `--git-dir` 完全一致，才能证明会话就在这个 worktree 里，而不是仓库的另一个工作区。

**第二层：会话工作目录层（工作目录就是 worktree 根，不是它的子目录）**

会话工作目录的路径写法可能与 Git 输出**不是同一种形态**，直接比字符串会误判。实测三种同址不同串的形态：

| 形态 | 例子 | 出处 |
|---|---|---|
| MSYS 逻辑路径 | `/g/home/luode/luode-skills` | Git Bash 的 `pwd` |
| 映射盘符写法 | `G:/home/luode/luode-skills` | 会话配置里写的工作目录 |
| Git 物理解析 | `D:/谷歌云盘/luode-skills` | `git rev-parse --show-toplevel` |

三者指向同一个目录，字符串互不相等。先统一形态再比较：

```bash
pwd -W                                # Git Bash：会话工作目录的 Windows 形态
# POSIX shell 改用 pwd -P
git rev-parse --show-toplevel         # Git 检出根目录
```

实测 `pwd -W` 与 `--show-toplevel` 输出一致形态，可直接等值比较。两者仍不相等时，说明确实是不同目录或用了 junction 一类的重解析点，用物理路径比较（Windows 用 Python 的 `os.path.realpath`/`os.path.samefile`，POSIX 用 `readlink -f`）判定同一性，不要靠字符串猜。

核对不通过时不得开工，回报实际路径与实际形态并停下。

**第三层：宿主绑定层（会话本身绑到了这个 worktree，不是 shell 恰好在此）**

前两层证明的是「这个 shell 在 worktree 里」，不是「这个会话绑到了 worktree」。shell 的工作目录可以随每条命令改变，而宿主的会话工作目录是会话的属性。宿主提供会话元数据时（会话列表、工作区目录、`workspaceDir` 之类字段），必须单独核对：

- 宿主记录的会话工作目录 == 目标 worktree 绝对路径（按第二层的形态统一口径后比较）。
- 宿主记录的会话工作目录与 `git rev-parse --show-toplevel` 指向同一目录，二者不能一个是主工作区、另一个是 worktree。

宿主实测的元数据字段（以宿主实际返回为准）：派发后回读会话列表，同时核对 `workspaceDir` 与 `runLocation.resolvedDir` 都落到目标 worktree 路径，`createdBySessionId` 是派发它的父会话。子会话的消息历史未必能被父会话的消息读取接口取到（实测返回 0 条），绑定结论以会话列表元数据为准，子会话回报以它主动发出的跨会话消息为准。

宿主元数据与 Git 层结论冲突时（会话元数据说是主工作区，Git 检出根说是 worktree），以宿主元数据为准判定「会话未绑定」，停止开工并报告。

宿主不提供会话元数据时，**本层无法核验，不算通过**：把结论写成「会话绑定未经宿主元数据核验」，并在汇报中明确写出这一条。此时只有一种合规做法：由原会话在派发后**回读宿主会话列表，确认新会话确实记录了 worktree 工作目录**；回读不到就停下向用户报告，不得仅凭 shell 位置认定已绑定。规则 7 是强制规则，「无法核验」不等于「默认通过」。

三层全部通过才开工。第一层、第二层不通过直接停下；第三层无法核验时先尝试回读宿主会话列表，仍无法确认则停下报告。**不得把 shell 位置当成宿主绑定的证据**。

### 2.4 任务交由新会话执行

后续开发、提交都在新会话内进行。原会话只做协调：派发任务、接收汇报、决定合回与清理，不在原会话里改这个 worktree 的文件。

### 2.5 合回与清理

合回协议见 `worktree-merge-back.md`。合回完成后，按 `worktree-lifecycle.md` 第 3 节清理 worktree 与分支，并归档或关闭这个独立会话。

## 3. 边界

- 隔离是**目录与检出层面**的，不是权限沙箱。worktree 与主工作区共享同一个 `.git` 仓库，提交、分支、stash 仍是共享资源。
- 原会话仍可能访问主工作区，也可能访问 worktree 目录。隔离靠「谁在该目录里干活」，不靠禁止。
- 本规则管的是**新增 worktree 的承载方式**。已存在且已有专属会话在操作的 worktree，按 `worktree-lifecycle.md` 第 1.2 节确认归属后复用，不重复建会话。
- 同分支、同工作区的多会话协作及协助会话（不建 worktree、不切分支）按 `same-branch-multi-session.md` 执行；本文件只负责 worktree 独立会话的绑定与核对。
- 合回、提交与推送的授权口径不变，仍归 `git-collaboration-rules`。

## 4. references

- 落点、分支前缀与创建命令见 `worktree-lifecycle.md`
- 隔离自检、依赖准备与基线验证见 `worktree-lifecycle.md`
- 合回请求、前置复验与终态见 `worktree-merge-back.md`
- 报错定位见 `worktree-troubleshooting.md`
- 同分支多会话协作协议见 `same-branch-multi-session.md`
