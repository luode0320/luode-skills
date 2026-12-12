# 吸收裁决表（workbuddy-absorption-map）

> 归属 owner：`github-repo-env-config`（本表由 github-repo-env-config 维护）。
>
> 本 skill 登记针对本 skill 的内部更新与外部吸收。所有调整沿用 `skill-absorption-rules` 的三态裁决、整理去重与同域扫描要求；只增不减视为不合格。

## 2026-12-12：内部更新——四要素统一取值来源与直传边界

- **来源**：内部调整：`github-repo-env-config`，调整诉求 = "把 GitHub 仓库级 Actions Secret 四要素重新写入知识库，未来所有项目要用 GitHub 流水线时都用这一套"。
- **形态**：内部更新通道（无外部源可删）。
- **触发场景**：为 `luode0320/tg-video` 配置部署流水线时，实战暴露三处口径缺口：四要素取值来源无处可查、知识库镜像仓库密码是占位文本（401 不可用）、同域 `docker-direct-deploy` 模板自带的明文默认值与四要素铁律冲突。
- **拆解原子条目数**：5 条。

| # | 内部诉求 | 本地现状 | 裁决 | 落点 / 理由 |
|---|---------|---------|------|------------|
| 1 | 四要素要有唯一取值来源，供全部项目复用 | SKILL.md 只写「四要素名称固定」，未写值从哪取；每个项目各自摸索主机与端口 | 合并 | `github-repo-env-config/SKILL.md` 新增「0.1 统一取值来源」小节，锁定 `60-Secrets/server--ssh--cpa-server.yaml` 为唯一真源 |
| 2 | 值不得四处散落，且要能防泄漏 | SKILL.md 第 5 节已声明不回显，但未给「批量写入 + 用完删中间文件」的可执行动作 | 合并 | 同上小节补充写入纪律；知识库侧由 `check_secrets.py` 机器守门 |
| 3 | 工作流必须直连 `secrets.*`、不留明文默认值 | SKILL.md 第 4 节要求「直连不经 env」，但同域 `docker-direct-deploy` 模板自带 `REMOTE_USER: root` / `REMOTE_PORT: 22`，机器校验实跑 FAIL | 合并 | 修 `docker-direct-deploy/assets/direct-deploy-workflow.template.yml`（属同域兄弟 skill，本轮联动修正） |
| 4 | 本机项目不走镜像仓库，`REGISTRY_PASSWORD` 不配 | SKILL.md 只说「镜像仓库凭据不在本契约内」，未说明本机默认形态是直传，容易被误配 | 合并 | `github-repo-env-config/SKILL.md` 第 5 节边界补一条，指向 `docker-direct-deploy` |
| 5 | 实战踩坑要能复用（占位密码 / 过期令牌 / 桩测口径） | 无任何 skill 覆盖 | 合并 | 落知识库笔记 `20-Knowledge/开发环境/GitHub仓库级ActionsSecret四要素统一口径.md`「踩坑记录」节（不放 skill，避免 skill 膨胀） |

- **落盘改动**：
  - 修改 `github-repo-env-config/SKILL.md`：新增「0.1 统一取值来源」小节（约 900 bytes）；铁律第 3 条补半句；边界补一条；变更记录追加一行。
  - 修改 `docker-direct-deploy/assets/direct-deploy-workflow.template.yml`：删除 `REMOTE_USER: root` / `REMOTE_PORT: 22` 两个明文默认值，4 处 action 入参由 `env.REMOTE_*` 改为 `secrets.REMOTE_*`（含 scp-action 1 处、ssh-action 3 处）。
  - 新增 `github-repo-env-config/references/source-notes.md`（新建）。
  - 新增知识库笔记 `20-Knowledge/开发环境/GitHub仓库级ActionsSecret四要素统一口径.md`（新建，7,119 bytes，不含明文凭据值）。
- **整理去重**：
  - `docker-direct-deploy/assets/direct-deploy-workflow.template.yml` 原有的 `REMOTE_USER: root` / `REMOTE_PORT: 22` 与 `github-repo-env-config` 铁律第 3 条重复且互相矛盾 → 收敛为「四要素单一权威 = `github-repo-env-config`」，模板侧删除明文默认值、只保留 `secrets.*` 引用。
  - `github-repo-env-config/references/execution-flow-order.md` Step 4 原以 `web-start-vue` 为例说明「直连 secrets 不经 env」，本轮不重复叙述，只在 SKILL.md 增补取值来源与纪律；两处无重复段落，保留分工（SKILL.md = 契约，reference = 执行细则）。
- **同域扫描结论**：范围 = GitHub 部署域 4 个 skill（`github-repo-env-config` / `docker-direct-deploy` / `deploy-upload-artifact-cleanup` / `github-release-pipeline`）+ 1 个市场 skill（`github__skillhub`）。关键词扫描 `REMOTE_HOST|REMOTE_PORT|REMOTE_USER|REMOTE_PASSWORD|REGISTRY_PASSWORD|docker login|docker push`：命中 `github-repo-env-config`（契约权威）、`docker-direct-deploy`（workflow 本体）、`github-release-pipeline`（发版链，不同职责）、`github__skillhub`（市场来源，不动）。发现 0 处重复段落、0 处门控层叠、0 处散落产物；`deploy-upload-artifact-cleanup` 只持有清理判据，不涉四要素命名，无需改。**PASS**。
- **环境依赖登记**：新增 1 项——四要素取值真源路径 `D:/谷歌云盘/知识库/60-Secrets/server--ssh--cpa-server.yaml`（Google Drive 同步目录，换机需重新挂载）。自检能力：写入前后各跑一次 `knowledge-flow/scripts/check_secrets.py`（校验命名、索引对齐、id 一致、泄漏、gitignore），索引漂移即 FAIL。
- **净增体积**：`github-repo-env-config/SKILL.md` 6,052 → 约 7,300 bytes（+约 1,250）；`docker-direct-deploy` 模板净减 2 行、替换 4 处引用（体积基本持平）；新增知识库笔记 7,119 bytes（活动区，非 skill 体积）。
- **验证**：
  - `validate_workflow_secrets.py` 对修正后模板 → PASS（修正前 FAIL，4 项）。
  - `check_secrets.py` → SECRETS: PASS（12 个凭据文件，5 项全 OK）。
  - 泄漏自检：知识库笔记内不含 SSH 密码明文、不含非白名单 IP。
  - 实测连通性：18998 banner 正常 / 22 超时 / paramiko 密码登录成功。
