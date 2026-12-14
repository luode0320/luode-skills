# 隔离自检与基线准备

> 归属 owner：`git-worktree-rules`。本文件是「开 worktree 前先确认自己是否已在隔离区」与「worktree 就绪前的依赖准备与基线验证」两块细则，只在创建或使用 worktree 的准备阶段读取。

## 1. 创建前：是否已在隔离工作区

创建任何 worktree 之前，先确认当前所在位置。已经有隔离区时再建一个会得到嵌套 worktree，两套隔离互相干扰。

```bash
# 绝对路径形式的本工作区 git 目录与共享仓库目录；普通检出时两者相同
git rev-parse --path-format=absolute --git-dir
git rev-parse --path-format=absolute --git-common-dir

# 子模块守卫：输出非空即表示当前在子模块内
git rev-parse --show-superproject-working-tree
```

判定口径：

| 情形 | 判定 | 动作 |
|---|---|---|
| 两个路径相同，子模块守卫为空 | 普通检出，未隔离 | 继续走创建流程 |
| 两个路径不同 | 已在链接 worktree 中 | 不再创建；确认归属后复用当前隔离区 |
| 两个路径相同，子模块守卫非空 | 位于子模块内 | 按普通检出处理，子模块自带独立仓库 |

判定必须比较**绝对路径**。`git rev-parse --git-common-dir` 在普通检出下输出相对路径 `.git`，在链接 worktree 下输出绝对路径，直接比较字符串会误判。

Git 版本低于 2.31 不支持 `--path-format=absolute` 时，用等价的规范化取法：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" && pwd -P)
```

### 1.1 已在隔离中时的处理

- 不再执行 `git worktree add`，避免嵌套。实测：在链接 worktree 内再建 worktree，Git 不报错、返回成功，但新目录会落在主工作区根或已有 worktree 的下一层，既违反落点硬规则，也构成重复隔离。
- **复用前先确认归属**：当前隔离区必须属于本会话或本任务，且分支与任务目标兼容。归属不明、属于其他会话或与任务目标冲突时，停下向用户确认，不得直接写入他人的隔离区。
- 记录当前隔离区路径与分支名，继续在隔离区内工作。当前会话的工作目录与 Git 根目录若已是该隔离区，则已满足规则 7；否则按 `independent-session-binding.md` 交给独立会话承载。
- 当前隔离区由外部管理时，只做只读识别，不擅自清理、不改分支、不合回；它是宿主或其他会话的资产，处置权归其所有者。
- 隔离区落点不是本 skill 约定的项目根 `worktree/` 子目录时，只要隔离有效就不强制搬迁。搬迁会引入无谓复制与冲突风险，偏离「隔离」这一真实目的。

## 2. 宿主原生隔离能力优先

宿主若提供原生 worktree 创建能力（会话派发工具的 worktree 位置参数、专用 worktree 命令等），优先使用；原生能力负责目录放置、分支创建与清理登记。

使用原生能力时，本 skill 的硬约束继续生效，不因原生工具而豁免：

- 落点仍是当前项目根的 `worktree/` 子目录；
- 分支名仍用 `worktree/` 前缀。

原生能力不满足这两条时，改用 `SKILL.md` 第 1.4 节的 `git worktree add` 路径。

原生能力创建出的 worktree 仍须按规则 7 交给**独立新会话**承载，详见 `independent-session-binding.md`。

## 3. 权限失败的处置

创建 worktree 因权限或沙箱策略失败时，**停下并向用户报告**，说明失败原因与期望落点。

不得因为创建失败就改为在当前主工作区就地继续本次隔离任务。就地继续等于放弃隔离，会让本会话改动直接落在用户正在使用的工作区，与第 6 条硬规则的隔离目标相反。

## 4. 创建后：依赖准备

worktree 只共享 Git 对象库，不共享依赖目录与构建产物。新 worktree 里的依赖必须重新准备。

按项目实际使用的包管理器与锁文件执行，不套用固定命令：

| 判据 | 执行 | 依据 |
|---|---|---|
| 存在 `package.json` | 按锁文件选包管理器：`package-lock.json` → `npm ci`，`pnpm-lock.yaml` → `pnpm install`，`yarn.lock` → `yarn install` | 锁文件 |
| 存在 `go.mod` | `go mod download` | `go.mod` |
| 存在 `Cargo.toml` | `cargo build` | `Cargo.toml` |
| 存在 `pyproject.toml` | 按项目既有方式安装（poetry / uv / pip） | 项目配置 |
| 存在 `requirements.txt` | `pip install -r requirements.txt` | `requirements.txt` |

执行前先看项目根的既有脚本与说明文件（`README`、`Makefile`、CI 配置）里是否已有约定的准备命令；有约定以约定为准。

依赖安装需要网络或写系统目录而失败时，报告失败原因，不跳过安装直接宣称环境就绪。

## 5. 创建后：基线验证

依赖就绪后跑一次基线验证，确认 worktree 的起点是干净的，而不是带着已有失败的环境进入开发。

1. 编译级验证：按项目构建入口跑一次编译，确认新 worktree 能构建。
2. 测试级验证：按项目测试入口跑一次测试，确认基线用例通过。

两点注意：

- **编译通过不等于基线可用**。编译只证明能构建，不能替代测试结论，也不能据此宣称功能已验证。
- 基线已失败时，报告失败用例与输出，询问用户是继续排查还是带着已知失败继续开发。不得把基线失败当作本轮改动引入的问题，也不得静默跳过。

归因顺序：先确认失败是否在基线提交上就已存在（本会话尚未改动时即可判定），再判断是否由依赖准备不完整导致。

## 6. 验证用命令速查

```bash
git rev-parse --path-format=absolute --git-dir       # 本工作区 git 目录绝对路径
git rev-parse --path-format=absolute --git-common-dir # 共享仓库目录绝对路径
git rev-parse --show-superproject-working-tree        # 非空即在子模块内
git -C "worktree/<名>" status --short                 # 预期为空
```

## 7. references

- 隔离判定后的迁移协议见 `concurrent-branch-isolation.md`
- 创建与使用过程中的报错定位见 `troubleshooting.md`