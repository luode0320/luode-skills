---
name: docker-direct-deploy
description: >-
  生成"镜像直传服务器部署"的 GitHub Actions workflow（.github/workflows/*.yml）。
  在 CI 里用 docker buildx 把镜像导出为 tar 包，经 scp 上传到远程服务器，再用
  docker load + docker run 启动，全程不经过 Docker Hub（不 login / 不 push / 不 pull）。
  当用户要新建或修改 .github/workflows 下的部署 workflow，或提到"镜像直传"、
  "直接上传镜像到服务器"、"不经过 Docker Hub"、"上传 tar 部署"、"服务器用上传的
  镜像启动"、"自动构建部署到服务器"、"部署 workflow" 时触发；也用于把现有
  push/pull 模式部署改造成直传模式。触发后读取本 skill 与 assets 模板快速生成。
---

# 镜像直传部署 Workflow 生成

## 何时使用（触发条件）

- 用户要新建 `.github/workflows/` 下的部署 workflow（例如"给 XX 加个自动部署""创建构建部署流水线"）。
- 用户提到：镜像直传、直接上传镜像到服务器、不经过 Docker Hub、docker load、上传 tar 部署、服务器用上传的镜像启动、把现有 push/pull 部署改成直传。
- 用户引用了现有直传 workflow（如 new-api 的 `.github/workflows/docker-deploy.yml` 或桌面参考文件）要求照此生成。

如果用户只是问原理 / 对比，不要求生成文件，则只说明、不落盘。

> 上传包与悬空镜像的回收规则、`if: always()` 收尾写法、失败时是否 prune、以及 8 条桩测断言，统一由 `deploy-upload-artifact-cleanup` 拥有。本 skill 只保证 workflow 结构，清理部分以那份 skill 为准，改动任一侧都要回看另一侧。

## 生成步骤

1. 收集参数（见"参数清单"）。用户没给全时：
   - 能从仓库上下文推断的（项目名、默认分支、Dockerfile 位置、端口等）直接推断；
   - 无法推断的关键参数（镜像命名空间、远程服务器凭据 Secrets、SQL_DSN 等）向用户确认，不要猜。
2. 读取模板 `assets/direct-deploy-workflow.template.yml`，按参数替换占位符（`<PROJECT_SLUG>`、`<BRANCH>`、`<IMAGE_NAMESPACE>` 等）。
3. 写到 `.github/workflows/<PROJECT_SLUG>-deploy.yml`（文件名可按用户指定）。
4. 按"校验"章节做本地校验；通过后交付。
5. 提示用户：真实部署需在 GitHub 仓库配置 Secrets `REMOTE_HOST`、`REMOTE_PASSWORD`（SSH 用户 / 端口非默认时还需 `REMOTE_USER` / `REMOTE_PORT`），然后推送触发分支或手动触发 workflow。

## 存量仓库改造（目标 workflow 已存在时）

不要整篇重写，按下面的缺口清单逐条补齐，缺哪条补哪条：

1. 部署脚本头部 `cleanup_tar() { rm -f "${TAR_PATH}" || true; }` + `trap cleanup_tar EXIT`，且**排在脚本里第一个 `exit` 之前**（包是 scp 先上传、ssh 后执行的，所以从 ssh 脚本第一行起就该被兜住）。
2. 成功路径末尾 `rm -f` + `docker image prune -f` + `docker system df` + `df -h "${APP_DIR}"`。
3. 末尾一个 `if: always()` 的清理步骤，删除明确命名的本次包及临时文件，逐项回读并按状态执行 prune。
4. **只补一条不算改造完**：只加 `trap` 而没有 `always()` 步骤，ssh 被 KILL 时照样留包；只加 `always()` 而没有 `trap`，中间 `exit 1` 的那一版仍要等到收尾步骤才删，且收尾步骤自身失败就全漏。三样一起补。
5. 改造前先看现有 workflow 的 Secrets 命名（例如本仓库用 `secrets.REMOTE_*` 直连而不是 job `env` 默认值），新增步骤必须沿用同一套，不能自造新变量名。

## 参数清单

| 参数 | 说明 | 默认 / 推断 |
| --- | --- | --- |
| `PROJECT_SLUG` | 项目名；同时作为容器名、tar 名、builder 名、远程子目录基准 | 仓库名，必填 |
| `IMAGE_NAMESPACE` | 镜像命名空间 / 用户名，仅用于给本地 load 的镜像打标签，不推送 | 必填 |
| `BRANCH` | 触发分支 | 仓库默认分支（main / master） |
| `REMOTE_BASE_DIR` | 远程放置 tar 与数据目录的根路径 | `/usr/local/src` |
| `TARGET_OS` / `TARGET_ARCH` | 目标平台 | `linux` / `amd64` |
| `REMOTE_USER` / `REMOTE_PORT` | SSH 用户与端口 | `root` / `22` |
| `DOCKER_RUN_ARGS` | `docker run` 参数块（`--network` / `--restart` / `-e` / `-v` / `--add-host` 等） | 必填，按项目实际 |
| `DOCKER_RUN_CMD` | 镜像名之后的容器命令（ENTRYPOINT 尾参），无则空串 `""` | 空 |
| 挂载目录 | 需预创建的 data / logs 等目录 | 与 `DOCKER_RUN_ARGS` 里的 `-v` 对应 |
| 部署 Secrets | 仓库 Secrets 名 | `REMOTE_HOST` / `REMOTE_PASSWORD` |

## 硬规则（为什么）

- **不得出现 `docker login` / `docker push` / `docker pull`，也不得引用 `REGISTRY_PASSWORD` 之类注册表密码**：直传模式镜像不经过任何镜像仓库，服务器直接用上传的 tar 启动，出现即视为错误。
- 用 `docker buildx build --output "type=docker,dest=<slug>.tar"` 导出单平台 tar，配合 `docker/setup-qemu-action@v3` 支持跨架构（`TARGET_OS` / `TARGET_ARCH`）。
- 名称全部由 `PROJECT_SLUG` 派生（`IMAGE` / `IMAGE_TAR` / `BUILDER_NAME` / `APP_DIR` / `CONTAINER`），避免相似前缀重复维护；派生结果写入 `GITHUB_ENV` 供后续步骤与 SSH 脚本复用。
- `DOCKER_RUN_ARGS` 用块标量（`|`）+ 行尾反斜杠续行，保留原始 `docker run` 写法；SSH 脚本内用引号 heredoc（`<<'EOF'`）原样注入，再 `eval "docker run ..."` 拼接。**块内禁止写 `#` 注释**（会原样传给 `docker run`）。
- `DOCKER_RUN_CMD` 承载镜像名之后的尾参（如 `--log-dir /app/logs`），追加在 `"${IMAGE}"` 之后；无尾参时设空串，展开后为空、不影响命令。
- 部署脚本顺序固定：校验 tar 存在 → `mkdir -p` 预建挂载目录 → 打印旧镜像 hash → `rm` 旧容器 / 旧镜像 → `docker load` → 打印新镜像 hash → `docker run` → `docker ps` 校验 → 清理 tar。每步都为了"能看出远端是否真的切到新内容"。
- **上传的 tar 与悬空镜像必须在"每一次退出"上清掉，不能只写在脚本末尾**（2026-11-28 在 web-xiaoshuo 吃过这个亏）。`rm -f` 挂在脚本末行等于「只有成功才删」：`set -euo pipefail` 下任何一次 `exit 1`（探活失败、版本不符、健康检查挂）都会跳过它，ssh 被 cancel 时更是整段不执行。服务器是长期机器，几百 MB 的包就一直躺着，失败一次叠一层。三处兜底，缺一不可：
  1. **部署脚本 `trap cleanup EXIT`**：同进程内任何退出（成功 / `exit 1` / 收到 TERM）都先删包。`trap` 里的命令一律加 `|| true`，否则清理失败会改写真实退出码。
  2. **成功路径额外 `docker image prune -f`**：每次 `docker load` + 把在跑镜像重打成 `:prev`，都会把上一版顶成 `<none>`，Docker 永不自动回收——它比 tar 更占地方，一次部署漏一个。只清悬空（不加 `-a`），`:latest` / `:prev` 与容器引用的镜像都安全；顺手打 `docker system df` 与 `df -h`，下次"磁盘怎么又满了"能直接从日志看出来。
  3. **workflow 末尾一个 `if: always()` 的清理步骤**：`if: failure()` 的回滚步骤不能兼职清理（它自己也只在失败时跑）。ssh 被掐断时进程可能收到 KILL、`trap` 不执行，这一刀必须由 workflow 补；服务器上还没有清理脚本时（首次部署、上传脚本那一步就失败）就地 `rm -f` 由 `PROJECT_SLUG` 派生的固定包名。
  清理脚本要回读确认目录里真的没有 tar，剩一个就 `exit 1` 让流水线红：`rm` 的返回码不能当证据（权限、占用会让它一声不响地留下东西）。删包失败**不要**在部署脚本里判红（容器已经起来，红会把 `if: failure()` 的回滚分支一起拉起来），由末尾那个 `always()` 步骤持续失败时才红。
  回读必须逐项检查本次包及明确约定的临时文件，并同时用 `-e` 与 `-L` 检查目录及悬空符号链接；不得按名称前缀扫描或删除其他文件。
- 触发分支、`concurrency`、`permissions` 按项目需要保留；默认 `permissions: contents: read`。
- 多 Dockerfile 时在 buildx build 里保留 `-f Dockerfile`；单 Dockerfile 可去掉。

## 校验

生成后本地校验（不连接任何服务器）：

- YAML 可解析：`python -c "import yaml; yaml.safe_load(open(r'.github/workflows/<file>',encoding='utf-8')); print('YAML_OK')"`
- 无 Docker Hub 残留：`grep -nE "docker (login|push|pull)|REGISTRY_PASSWORD|docker\.io|index\.docker" .github/workflows/<file>` 必须无匹配（退出码 1）
- 关键结构齐全：模板中的 setup-qemu / buildx / scp-action / ssh-action / `docker load` / `docker run` / `docker ps` 均存在
- 清理三件套齐全（缺一即为不合格）：`grep -n 'trap ' .github/workflows/<file>` 有 `trap ... EXIT`；`grep -n 'image prune' .github/workflows/<file>` 有成功路径的悬空镜像回收；`grep -n 'if: always()' .github/workflows/<file>` 有末尾收尾步骤，且它排在 `if: failure()` 回滚步骤之后
- 回读判据合规：逐项检查固定包及其明确临时文件，目录与悬空符号链接残留时均判红。
- 清理脚本本地实测（用假 `docker` 打桩，不连服务器）：把几个假 tar 放进临时 `APP_DIR`，跑一次删干净且不动非 tar 文件；再造一个删不掉的目标（`mkdir x.tar`）确认脚本如实 `exit 1`（这一条同时是回读判据的变异测试——用 `ls` 的版本在这里会假通过）；把 `trap` 那行删掉重跑，确认失败路径真的会留下垃圾——不做这一步就等于没验证
- 校验通过才交付；失败则修正后重跑。

## 模板

- 完整模板：`assets/direct-deploy-workflow.template.yml`（含全部步骤与中文注释，直接替换占位符即可用）。
- 参考实例：new-api 的 `.github/workflows/docker-deploy.yml`（本模板的来源，可直接对照）。

## 与相邻 skill 的边界

- 产物回收的规则正文、检查表、桩测脚本归 `deploy-upload-artifact-cleanup`；本 skill 只负责生成的 workflow **结构**里必须带上那三处兜底，判定口径以该 skill 为准。改任何一侧的清理判据（尤其回读判据）都要回看另一侧，避免两套口径分叉。
