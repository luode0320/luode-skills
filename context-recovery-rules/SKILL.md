---
name: context-recovery-rules
description: >-
  当新会话第一轮、上下文压缩后需要恢复，或项目规则与记忆文件（`AGENTS.md`、`CLAUDE.md`、`.gitattributes`、`.editorconfig`、`PROJECT_*` 四件套）缺失或受管章节未同步时触发。会话上下文准备与恢复的唯一 owner。`rule-bootstrap` / `memory-bootstrap` 路由：新会话第一轮默认触发，`AGENTS.md`、`CLAUDE.md`、`.gitattributes`、`.editorconfig` 或项目记忆四件套（`PROJECT_CURRENT.md`、`PROJECT_MEMORY.md`、`PROJECT_HISTORY.md`，`PROJECT_STYLE.md` 按需）任一缺失或受管章节未同步时幂等补齐，保留用户手写内容。`recent-context-bootstrap` 路由：新会话或上下文压缩后如需近期事实，从近 3 天 `doc/`、git 提交与项目文档补取。同时拥有规则文件与记忆文件的生成脚本。不负责代码风格记忆（归 `project-style-rules`）或跨项目知识沉淀（归 `knowledge-flow`）。
---

# 上下文准备与恢复

## 有损前提（最高优先级）

上下文压缩有损且时机不可预测；未落盘的计划、状态、决策、偏差和证据在压缩后一律视为已丢失。

- 磁盘是唯一可靠记忆：按执行顺序命名的任务计划文档、`doc/` 工程文档、项目记忆文件、知识库。会话上下文、聊天输出、思考过程、宿主 UI 任务列表都不是事实源。
- 写入纪律先于恢复纪律：每个状态变更点先写盘（节奏见 `../autonomous-execution-rules/references/state-persistence-and-task-granularity.md`），压缩恢复只是最后防线。
- 恢复只认磁盘：压缩摘要只作线索，数值、路径、命令、结论必须回读文件确认后才可引用，禁止凭记忆续做。

## 路由一：自举（`rule-bootstrap` / `memory-bootstrap`）

唯一入口 `scripts/bootstrap_agents.sh [--repo PATH] [--target default|claude|both]`，幂等创建或同步规则文件与记忆骨架，保护非受管内容。

- 规则文件按当前 AI 选择：Codex 用 `AGENTS.md`，Claude Code 用 `CLAUDE.md`；`--target both` 以 `AGENTS.md` 为唯一正文源。受管章节缺失时追加、已存在时原位更新，确切文字以脚本内 heredoc 为唯一权威源（索引 `references/规则文件模板/agents-md-sections-index.md`）。
- 首段受管小节由脚本 `BODY_PREFACE` 维护：标题 `用户托付与 PUA 施压规则（最高优先级）`，内含「用户把重要的任务交给你，是因为他相信你」的托付基调，以及要按独立 skill `pua-rules` 执行施压的引用。它固定落在文件头（`# 标题` 与引言块）之后、首个其它 `##` 章节之前，全文唯一一份。
- 该小节走 `sync_section` 的 `top` 模式：先移除同名章节再插到首个 `##` 之前，因此重复运行字节不变、位置稳定；多个 `top` 章节的先后由调用顺序决定，越晚调用越靠前。要调整这段文字只改脚本 `BODY_PREFACE`，禁止在各仓库规则文件里手改。
- 环境隔离章节由脚本 `BODY_LOCAL_ONLY_CONNECTION` 维护：仅 MySQL 使用项目已有 local 配置，其他连接无需环境隔离；同步时原位替换旧章节，保留非受管内容。
- 子目录规则文件含独占一行 `<!-- bootstrap-agents:skip-managed-sections -->` 时跳过；根目录始终同步。`.gitattributes` / `.editorconfig` 缺失时创建最小版本，已存在不覆盖。
- 记忆文件只管存在性、结构与 UTF-8；容量上限与事实抽取归 `project-memory-rules`，风格归 `project-style-rules`。
- 必须真实执行脚本并逐文件输出新建 / 更新 / 跳过及原因；脚本失败、部分完成、覆盖非受管内容、`PROJECT_CURRENT.md` 超限均阻断。
- Godot 项目额外核对 `Godot 项目工具配置` 与 `图像生成配置`。未装 `codegraph` 时安装并 `codegraph init`，失败回退不阻塞。
- 凭据与服务器信息（密钥、密码、token、私钥、连接串、SSH 主机/端口/账号）的默认来源与默认落点都是知识库 `60-Secrets/`，读取也从该目录经索引表取；项目代码 / 配置只作回退，禁止在过程性输出中回显原值。受管正文由脚本 `BODY_SECRETS_VAULT` 维护。
- 规则文件提到的 skill 当前确实缺失时，默认去本仓库 `https://github.com/luode0320/luode-skills` 安装，装到当前项目本地 `skills/` 目录，默认自动执行不需逐次确认；安装命令以仓库内 `.system/skill-installer/scripts/install-skill-from-github.py` 为准。受管正文由脚本 `BODY_SKILL_INSTALL_FROM_REPO` 维护。

## scripts 清单与调用契约

| 脚本 | 触发时机 | 输入 | 输出 | 失败处置 |
|---|---|---|---|---|
| `scripts/bootstrap_agents.sh` | 路由一自举：创建或同步规则文件与记忆骨架（受管章节 + 文件级前言） | `[--repo PATH] [--target default|claude|both]` | 逐文件的新建 / 更新 / 跳过及原因 | 脚本失败、部分完成、覆盖非受管内容即阻断；受管章节按脚本内 heredoc 原位替换 |
| `scripts/archive_project_current.py` | `PROJECT_CURRENT.md` 超 40,000 字节或出现 3 个日期小节时，收口归档 | 仓库内 `PROJECT_CURRENT.md` 与 `PROJECT_HISTORY.md` | 归档后的当前交接正文与历史归档节 | 归档后必须回读 `PROJECT_CURRENT.md` 确认体积与小节数已回落，未回落视为未完成 |

命令行用法示例：

```bash
# 自举：同步规则文件与记忆骨架
bash scripts/bootstrap_agents.sh --repo . --target both

# 归档：PROJECT_CURRENT.md 超限或日期小节过多时执行
python scripts/archive_project_current.py --apply
```

## 路由二：压缩恢复（`recovery`）

只在压缩已经发生后触发。按 `references/context-recovery-contract.md` 的固定顺序执行：重读规则文件 → `PROJECT_CURRENT.md` → `PROJECT_MEMORY.md`（`PROJECT_HISTORY.md` 默认不读）→ 恢复阶段、主域 Owner、必命中 skill、写集与最大推进边界 → 恢复编码许可（`confirmed` / `not-confirmed` / `unknown`，非 `confirmed` 禁止编码）→ 判定近期事实三态。

- 只有 `recent_context_state=missing` 才条件调用路由三；`sufficient` 直接继续，`uncertain` 先核验现有来源，不得把「发生压缩」等同于「必须预热」。恢复偏移按磁盘任务计划文档的状态字段与「下一动作」指针确认，文档缺失先补建落盘再继续。
- 存在未完成必需项时必须继续执行或输出显式中断点（已完成 + 剩余 + 下一动作 + 重入入口）。
- `Plan Mode` 不持久化执行期活动 projection，默认通过原生计划流程展示细化步骤；恢复期间禁止生成总结型收尾，恢复后继续由 `implementation-planning-rules` 生成原计划。
- 恢复完成后立即交还主域；用户明确停止时只形成最小收口。恢复中确认的事实由主域写回对应载体。细节见 `references/compression-playbook.md`、`references/trigger-signals.md`、`references/recovery-boundary.md`。

## 路由三：近期预热（`warmup`）

新会话缺少近期事实、或被路由二以 `missing` 调用时触发；扫描限近 3 天，按需读 skill frontmatter 建最小索引，`项目设计.md` 只作弱参考。输出来源、补齐项、仍缺项与交接点后立即让路，不因预热恢复或扩大任何授权。细节见 `references/bootstrap-sources.md`、`references/warmup-boundary.md`、`references/warmup-output-format.md`。
