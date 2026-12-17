# 发布前置与版本推进

## 1. 只读盘点命令

```bash
gh auth status                                    # 登录身份与缺失 scope
gh repo view --json nameWithOwner                # 确认操作对象是 fork 还是上游
gh workflow list --repo <owner>/<repo>           # 判定发布路径的关键命令
gh release list --repo <owner>/<repo>            # 已存在的 release 记录
git ls-remote --tags origin                      # 远端已有 tag
git status --short                               # 工作树脏文件
```

判读口径：

- `gh auth status` 显示未登录或缺 `repo` scope 时，先解决登录；`read:org` 缺失只影响跨组织读取，不阻断个人仓库发布，但要在结论里写明。
- `gh workflow list` 返回 **0 个工作流** = 该仓库没有注册任何 Actions 工作流。此时 tag 触发发布流水线的路径不可用，必须降级为 `gh` 手工发布。
- fork 与上游的工作流、environment secret、产物互不通用。上游有 18 个工作流不代表 fork 有；先在**目标仓库**上查，不要用上游的数量推断。
- `gh release list` 出现同一 tag 两条记录（一条 Latest、一条 Draft）说明存在多余 draft，见 `release-lifecycle.md`。

## 2. 发布路径判定

| 判定结果 | 路径 | 说明 |
| --- | --- | --- |
| `gh workflow list` 非空且含 tag 触发工作流 | 工作流发布 | 打 tag 推送后由工作流构建并创建 release |
| `gh workflow list` 返回 0 个工作流 | `gh` 手工发布 | 本地打包产物，`gh release create` 上传 |
| 工作流存在但 fork 侧缺签名私钥 | 工作流发布 + 先补凭据 | 补齐 secret 后再打 tag，否则流水线必然在签名步失败 |

工作流注册可能晚于首次检查；`gh workflow list` 曾在同一会话中从 0 变成 1。判定为降级前若怀疑是同步延迟，可重新查一次并把两次返回都记入证据。

## 3. 版本推进

优先用仓库自带的版本推进脚本，不要手工改版本号：

```bash
corepack pnpm release:prepare <version>      # 例：corepack pnpm release:prepare 0.1.61
```

推进后逐行核对改动范围：常见命中 `Cargo.toml`、`Cargo.lock`、`package.json`、`tauri.conf.json`，**只应出现版本号变化**。若同时改了功能代码，说明脚本之外混入了别的改动，必须拆开。

本机没有 `pnpm` 时用 `corepack pnpm`；`beforeBuildCommand` 里写死 `pnpm` 会构建失败，可用 `--config '{"build":{"beforeBuildCommand":"corepack pnpm build"}}'` 临时覆盖，但不要为此改仓库配置。

## 4. 发布提交

发布提交必须同时满足三条：

1. **提交标题符合仓库门禁**：格式为 `<type>: [中文简要说明] 标题说明`，方括号内必须是中文说明。纯 `chore: v0.1.61` 这类上游写法会被本仓库 pre gate 拒绝（缺少中文方括号说明）。
2. **README 改动日志末条标题与提交标题逐字一致**，否则 pre gate 拒绝。
3. **只纳入本次发布相关文件**：用精确路径暂存（`git add -- <path>` 或 `--pathspec-from-file`），既有脏文件保持未暂存。

门禁退出码语义：`pre gate` exit 20 表示存在既有基线失败项（不是本轮新增）时仍可提交，但必须逐条确认失败项确属既有基线并在结论里如实记录；`post gate` 期望 exit 0。

发布前还要跑该仓库的编译闸门（cargo check / pnpm build 等），编译失败一律阻断提交。

## 5. 打 tag

```bash
git tag -a v0.1.61 -m "OpenIDEA v0.1.61" <commit-sha>   # annotated tag，显式指定目标提交
git push origin v0.1.61                                 # 推 tag（写远端，需当轮授权）
git ls-remote --tags origin | grep v0.1.61               # 确认远端 tag 指向预期提交
```

- tag 必须打在**包含本次全部修复**的提交上。CI 修复类提交晚于打 tag 时，必须走 `release-lifecycle.md` 的重打 tag 流程。
- 推 tag 属写远端动作，授权归 `git-collaboration-rules`。
- 推 tag 后工作流不会立刻可见，用 `gh run list` 确认是否真的触发；没触发先回到「发布路径判定」重新核对工作流注册情况。
