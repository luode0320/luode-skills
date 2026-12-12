---
name: github-repo-env-config
description: '适用于配置 GitHub 仓库环境：仓库级 Actions Secret 四要素、部署流水线对齐，或用户说「配一下仓库的 Actions」「配置 github 仓库环境」时。边界：只管「连得上、连得对」；发版链（bump、dispatch、资产下载、二进制验证）归 `github-release-pipeline`，commit/push 规范归 `git-collaboration-rules`。'
---

# GitHub 仓库环境配置（四要素 Secret + 工作流对齐）

> 适用前提：部署形态是「GitHub Actions → scp/ssh 到一台远端主机」。
> 本 skill 只回答两件事：**凭据放哪**（仓库级 Actions Secret）、**工作流怎么引用**（`secrets.*` 直连）。
> 不含项目特定事实（仓库名、主机地址、目录、容器名），全部用占位符。

## 0. 固定契约（不要自创字段名）

远端部署的四个连接要素，**名称固定、粒度固定、层级固定**：

| Secret 名称 | 含义 | 示例值 | 敏感度 | 缺失/空值后果 |
|---|---|---|---|---|
| `REMOTE_HOST` | 目标主机 IP 或域名 | `203.0.113.10` | 中（拓扑信息） | 连接失败，无回落 |
| `REMOTE_PORT` | 目标主机 SSH 端口 | `18998`（非 22 时必须显式配） | 低 | **静默回落 22** → 连接超时，最难排查 |
| `REMOTE_USER` | SSH 登录用户 | `root` | 低 | 鉴权失败（Permission denied） |
| `REMOTE_PASSWORD` | SSH 登录密码 | `***` | **高** | 鉴权失败 |

铁律：

1. **层级必须是仓库级（Repository secrets），不是环境级（Environment secrets）**。除非工作流显式声明了 `environment:`，环境级 secret 在无环境的 job 中不可见。
2. **四个都要配**，不要"敏感的两个放 secret、不敏感的三个写 env"。半吊子状态会让后来者以为还有明文分支可退。
3. **workflow 里不得出现任何明文默认值**（`REMOTE_PORT: 22`、`REMOTE_USER: root` 一律删除），且 `steps.*.with` 直连 `secrets.*`、不经 `env` 中转。
4. 相邻凭据不混淆：`REGISTRY_USERNAME` / `REGISTRY_PASSWORD`（镜像仓库）是另一组，不在本契约内；`passphrase`（私钥口令）与 `password`（登录密码）是两个不同的 action 入参。

## 0.1 统一取值来源（本机唯一部署目标）

本机名下项目只有一个生产部署主机 **cpa-server**（非标准 SSH 端口 22 连不通）。四个 secret 的取值真源唯一：

```
D:/谷歌云盘/知识库/60-Secrets/server--ssh--cpa-server.yaml
```

该文件的 `credential.ssh_host` / `ssh_port` / `ssh_user` / `ssh_password` 就是四要素取值；同文件另有 `github_actions_secrets` 块显式写着 `REMOTE_HOST` / `REMOTE_PORT` / `REMOTE_USER` / `REMOTE_PASSWORD` 的映射，两处值一致。

**取用纪律**：

- 值只存在于 `60-Secrets/`，**不回显进回复、笔记、日志、提交信息**；活动区笔记只写映射口径与路径。
- 写入用批量模式（值走 JSON 文件），写完立刻删中间文件，避免明文密码留在临时目录。
- 全部项目复用同一套，不为新项目另建凭据文件（索引第 2 条）。

**口径与坑位详见知识库笔记** `20-Knowledge/开发环境/GitHub仓库级ActionsSecret四要素统一口径.md`（含踩坑记录：知识库镜像仓库密码是占位文本、本机 Docker Hub 令牌已过期不可用、桩测参数口径）。

## 1. 识别口径（触发即执行，不必追问）

命中任一即按本 skill 全流程走：

- 用户给出主机/端口/账号/密码中的任意组合，且语境是"部署到服务器"。
- 用户说"配置一下 github 仓库的环境 / Actions Secret / 部署凭据"（**不需要点名四个字段，默认就是这四个**）。
- 工作流日志出现 `ssh: connect to host ... port 22: Connection timed out`、`Permission denied`、`dial tcp ... i/o timeout`，且流水线依赖 `secrets.REMOTE_*`。
- 服务器换了 IP/端口，需要同步流水线。

仅在下列情况才需要向用户确认：给不出仓库（无法从 `git remote -v` 解析 owner/repo）、或同一账号下多个仓库都可能命中而用户未指明。

## 2. 执行流程（顺序不可颠倒）
> 触发条件：给仓库配远端四要素 Secret 并对齐工作流时读这一节。
- Step 1 定仓库层级：查 `environments` 确认 secret 放仓库级还是环境级。
- Step 2 只看元数据：GitHub 不允许读回值，`updated_at` 旧的必须提示可能失效。
- Step 3 写入优先 `gh secret set`，无 `gh` 用 `scripts/set_repo_secret.py`。
- Step 4 工作流直连 `secrets.*` 不经 `env`，仓库不留明文默认值。
- Step 5 跑 `scripts/validate_workflow_secrets.py` 校验，Step 6 实测连通性。

细则（各步命令模板与漏改位置清单）见 references/execution-flow-order.md，按需读取。

## 3. 陷阱速查表

| 现象 | 根因 | 对策 |
|---|---|---|
| `AttributeError: module 'nacl' has no attribute 'public'` | 只 `import nacl.bindings`，子模块未加载 | 脚本内**显式** `import nacl.public` |
| `ModuleNotFoundError: nacl` | 系统无 pynacl，且不愿污染全局 | `pip install pynacl --target <tmp>` + `PYTHONPATH=<tmp>` |
| secret 更新成功但流水线仍连 22 | `REMOTE_PORT` 为空/未建，action 回落默认值 | 建齐四个；**该 secret 只能改值不能删** |
| `PUT` 返回 404 | 仓库名/owner 拼错，或 PAT 无该仓库权限 | 先 `git remote -v` 校准；Classic PAT 需 `repo` scope |
| 环境级 secret 不生效 | job 未声明 `environment:` | 改配仓库级，或补 `environment:` 声明 |
| 改完仍连旧主机 | 只改了 env、漏改某些 action 的 `host:` | 跑 Step 5 校验脚本，按引用点清单逐个核 |
| 批量替换后部分引用未生效 | 同文件并行 Edit 互相覆盖 | 一次一个 Edit，`replace_all` 处理同类行，逐条验证 |
| 凭据错 vs 网络错分不清 | 两者都表现为超时/拒绝 | 先 banner 实测端口，再单独验密码 |
| 401/403 或 TLS `UNEXPECTED_EOF` 抓 API | curl/urllib 通道不稳定、代理误报 | 换 PowerShell `Invoke-RestMethod` + `SecurityProtocol=3072`（见 `github-release-pipeline`） |

## 4. 幂等与重复执行

- Secret 写入用 `PUT` 覆盖，天然幂等；重复执行只是刷新 `updated_at`，无副作用。
- 工作流对齐是幂等文本替换；重复执行应产生零 diff，可据此判断上次是否真的落盘。
- 换项目复用时**只需换 `<owner>/<repo>` 与四个取值**，脚本与校验流程不变。

## 5. 边界（不做的事）

- 不负责发版链（bump / dispatch / 资产下载 / 二进制验证）→ `github-release-pipeline`。
- 不负责 commit/push 规范与冲突处理 → `git-collaboration-rules`。
- 不保管密码明文：不在回复、日志、commit message 中回显 `REMOTE_PASSWORD`；不在仓库内落 `.env`。
- 建议但不当场执行：root 直连改为专用部署用户 + 私钥（`REMOTE_PRIVATE_KEY`），届时需同步把 `password:` 换成 `key:`。
- **镜像仓库密码不属于本契约**：本机项目走镜像直传（buildx 导 tar → SCP → 服务器 `docker load`），不经过 Docker Hub，因此不配 `REGISTRY_PASSWORD`。直传 workflow 生成见 `docker-direct-deploy`；只有用户明确要求推镜像仓库时才另行配置。

## 6. 变更记录

- 2026-11-07：从 `web-start-vue` 实际配置中抽象（REMOTE_HOST/REMOTE_PORT/REMOTE_USER 迁入仓库级 Secret，端口 18998），补齐无 gh CLI 的 sealed box 通道、机器校验脚本与端口 banner 实测方法。
- 2026-12-12：吸收 tg-video 配置实战（内部更新通道）。新增「0.1 统一取值来源」小节，锁定四要素唯一取值真源（`60-Secrets/server--ssh--cpa-server.yaml`）与不回显纪律；铁律第 3 条补「直连 `secrets.*` 不经 `env` 中转」；边界补「镜像仓库密码不属于本契约，本机走镜像直传」。详见 `workbuddy-absorption-map.md` 与知识库笔记 `20-Knowledge/开发环境/GitHub仓库级ActionsSecret四要素统一口径.md`。
