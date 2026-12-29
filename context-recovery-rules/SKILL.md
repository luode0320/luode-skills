---
name: context-recovery-rules
description: >-
  当新会话第一轮、上下文压缩后需要恢复，或项目规则与记忆文件（`AGENTS.md`、`.gitattributes`、`.editorconfig`、`PROJECT_MEMORY.md`）缺失或受管章节未同步时触发。会话上下文准备与恢复的唯一 owner。`rule-bootstrap` / `memory-bootstrap` 路由：新会话第一轮默认触发，`AGENTS.md`、`.gitattributes`、`.editorconfig` 或`PROJECT_MEMORY.md`任一缺失或受管章节未同步时幂等补齐，保留用户手写内容。`recent-context-bootstrap` 路由：新会话或上下文压缩后如需近期事实，从近 3 天 git 提交、工作区改动与根目录 `项目设计.md` 补取。同时拥有规则文件与记忆文件的生成脚本。不负责记忆与风格记忆内容（归 `memory-rules`）或跨项目知识沉淀（归 `knowledge-flow`）。
---

# 上下文准备与恢复

## 有损前提（最高优先级）

上下文压缩有损且时机不可预测；压缩后不得假定还能访问此前的计划、状态、决策或证据。

- 优先核验当前用户消息、工作区和已有任务材料；宿主任务列表和压缩摘要只作定位线索。
- 关键数值、路径、命令和结论需要回到实际来源确认后再引用。

## 路由一：自举（`rule-bootstrap` / `memory-bootstrap`）

唯一入口 `scripts/bootstrap_agents.sh [--repo PATH] [--target default|codex]`，幂等创建或同步规则文件与记忆骨架，保护非受管内容。

- 仓库只维护 `AGENTS.md` 一份规则文件，所有 AI 工具统一读取它，`--target claude|both` 直接报错。确切文字以脚本内 heredoc 为唯一权威源（索引 `references/规则文件模板/agents-md-sections-index.md`）。
- 受管章节共 17 节（红线与入口），由脚本 `MANAGED_SECTION_TITLES` 与 `sync_agents_file` 维护：每次同步先用 `remove_managed_sections` 把旧版已退役标题与当前受管标题整章移除，再按固定顺序调用 `sync_section` 重建；手写章节原样保留，重复运行字节不变。要调整受管章节只改脚本，禁止在各仓库规则文件里手改。
- 环境隔离章节由脚本 `BODY_LOCAL_ONLY_CONNECTION` 维护：MySQL 写操作默认允许使用项目已有的 local、apifox、tmp 环境配置以及由用户授权提供的数据库环境；其他目标连接需用户明确指定目标连接与操作范围并授权，仍须遵守独立安全限制。写操作环境按 local → apifox → tmp 环境配置 → 由用户授权提供的数据库环境 顺序选择：local 已满足时优先 local，不满足时依次检查后续环境并使用第一个能满足的，用户指定环境优先。MySQL 只读查询及其他连接无需环境隔离，但非 local 只读不得高并发刷读。
- 仅需同步根目录 MySQL 连接章节时，执行 `bash scripts/bootstrap_agents.sh --repo PATH --root-mysql-section-only`：仅更新根目录已有 `AGENTS.md` 的该章节，保留其他内容与换行，不创建文件、不遍历子目录；目标章节缺失或重复时失败。
- 子目录规则文件含独占一行 `<!-- bootstrap-agents:skip-managed-sections -->` 时跳过；根目录始终同步。`.gitattributes` / `.editorconfig` 缺失时创建最小版本，已存在不覆盖。
- 记忆文件只管存在性、结构与 UTF-8；容量上限、事实抽取与风格记忆内容归 `memory-rules`。
- 必须真实执行脚本并逐文件输出新建 / 更新 / 跳过及原因；脚本失败、部分完成、覆盖非受管内容均阻断。
- Godot 项目额外核对 `Godot 项目工具配置` 与 `图像生成配置`。未装 `codegraph` 时安装并 `codegraph init`，失败回退不阻塞。
- 凭据与服务器信息（密钥、密码、token、私钥、连接串、SSH 主机/端口/账号）由项目代码、配置、环境变量或普通维护文档自行控制，可有意持久化真实凭据并随项目 Git 提交；知识库 `60-Secrets/` 只作集中备份，备份口径是「没有就备份、有变化就更新」（值没有变化时不重复写），读取备份按索引表定位，禁止在过程性输出中回显原值。受管正文由脚本 `BODY_SECRETS_VAULT` 维护。
- 规则文件提到的 skill 当前确实缺失时，默认去本仓库 `https://github.com/luode0320/luode-skills` 安装，装到当前项目本地 `skills/` 目录，默认自动执行不需逐次确认；安装命令以仓库内 `.system/skill-installer/scripts/install-skill-from-github.py` 为准。受管正文由脚本 `BODY_SKILL_INSTALL_FROM_REPO` 维护。

## scripts 清单与调用契约

| 脚本 | 触发时机 | 输入 | 输出 | 失败处置 |
|---|---|---|---|---|
| `scripts/bootstrap_agents.sh` | 路由一自举：创建或同步规则文件与记忆骨架（受管章节 + 文件级前言） | `[--repo PATH] [--target default|codex]` | 逐文件的新建 / 更新 / 跳过及原因 | 脚本失败、部分完成、覆盖非受管内容即阻断；受管章节按脚本内 heredoc 原位替换 |

命令行用法示例：

```bash
# 自举：同步规则文件与记忆骨架
bash scripts/bootstrap_agents.sh --repo . --target default
```

## 路由二：压缩恢复（`recovery`）

只在压缩已经发生后触发。按 `references/context-recovery-contract.md` 的固定顺序执行：重读规则文件 → `PROJECT_MEMORY.md` → 按需核验已有任务材料与工作区→ 恢复阶段、主域 Owner、必命中 skill、写集与最大推进边界 → 恢复编码许可（`confirmed` / `not-confirmed` / `unknown`，非 `confirmed` 禁止编码）→ 判定近期事实三态。

- 只有 `recent_context_state=missing` 才条件调用路由三；`sufficient` 直接继续，`uncertain` 先核验现有来源，不得把「发生压缩」等同于「必须预热」。有既有任务计划时可用其状态和下一动作核验中断点，不因恢复额外建立状态文档。
- 存在未完成必需项时必须继续执行或输出显式中断点（已完成 + 剩余 + 下一动作 + 重入入口）。
- `Plan Mode` 不持久化执行期活动 projection，默认通过原生计划流程展示细化步骤；恢复期间禁止生成总结型收尾，恢复后继续由 `planning-rules` 生成原计划。
- 恢复完成后立即交还主域；用户明确停止时只形成最小收口。恢复中确认的事实由主域写回对应载体。细节见 `references/compression-playbook.md`、`references/trigger-signals.md`、`references/recovery-boundary.md`。

## 路由三：近期预热（`warmup`）

新会话缺少近期事实、或被路由二以 `missing` 调用时触发；扫描限近 3 天，按需读 skill frontmatter 建最小索引，`项目设计.md` 只作弱参考。输出来源、补齐项、仍缺项与交接点后立即让路，不因预热恢复或扩大任何授权。细节见 `references/bootstrap-sources.md`、`references/warmup-boundary.md`、`references/warmup-output-format.md`。
