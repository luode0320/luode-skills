# 来源记录（source-notes）

> 归属 owner：`github-repo-env-config`。登记本 skill 历次调整的来源与落点，与 `workbuddy-absorption-map.md` 配套。

## 2026-12-12：内部更新——四要素统一取值来源与直传边界

- **调整类型**：内部更新通道。
- **调整诉求**：把 GitHub 仓库级 Actions Secret 四要素重新写入知识库，未来所有项目要用 GitHub 流水线时都用这一套；同时把实战经验吸收到用户级 skill。
- **触发场景**：为 `luode0320/tg-video`（新建空仓库）配置部署流水线。四要素已写入仓库级 secret，`updated_at` 刷新到当日；连通性实测通过（18998 banner 正常、22 超时、paramiko 密码登录成功）。过程中暴露三处缺口：取值来源无处可查、知识库镜像仓库密码是占位文本（Docker Hub 登录 401，本机 Docker Desktop 未安装、凭据管理器 OAuth 令牌 2026-11-22 过期且 refresh 被拒）、同域 `docker-direct-deploy` 模板自带 `REMOTE_USER: root` / `REMOTE_PORT: 22` 明文默认值导致机器校验 FAIL。
- **落点**：
  - 主定义：`github-repo-env-config/SKILL.md`「0.1 统一取值来源（本机唯一部署目标）」小节
  - 边界补充：同文件「5. 边界（不做的事）」补「镜像仓库密码不属于本契约」
  - 联动修正：`../docker-direct-deploy/assets/direct-deploy-workflow.template.yml`（删除明文默认值，action 入参改直连 `secrets.*`）
  - 登记：`../github-repo-env-config/workbuddy-absorption-map.md` 2026-12-12 段落
  - 知识库：`D:/谷歌云盘/知识库/20-Knowledge/开发环境/GitHub仓库级ActionsSecret四要素统一口径.md`（新建）
  - 知识库凭据：`D:/谷歌云盘/知识库/60-Secrets/server--ssh--cpa-server.yaml` 新增 `github_actions_secrets` 映射块，`_SECRETS_INDEX.md` 第 2 行同步更新
- **裁决依据**：见 `../github-repo-env-config/workbuddy-absorption-map.md` 2026-12-12 段落（三态裁决表 5 条）。
- **未落盘内容**：Docker Hub 密码——本机不可得且本项目走直传，不需要，故未沉淀任何镜像仓库凭据。
- **外部源**：无（内部更新通道）。
