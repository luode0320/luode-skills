---
name: skill-governance-rules
description: '【适用】项目本地 skill 的创建与落点、外部 skill 的吸收裁决、skill 卡片显示名与元数据维护。边界：只负责本地 skill 资产的落点、查重、分层与显示名事实。不负责知识库笔记沉淀（归 knowledge-flow）、skill 字典刷新与描述审计（归各自脚本）、业务规则正文。触发：任务收口要沉淀项目本地 skill、用户要求分析或吸收外部 skill、卡片标题显示英文名或要改显示名。'
---

# Skill 治理

## 项目本地 skill 落点

- 落点：项目根 `skills/project-<slug>-<topic>-rules/`，跨工具通用；`~/.workbuddy/skills/`、`~/.claude/skills/` 等工具专属路径不是落点。本仓库（luode-skills）特例：`project-*` 直接落仓库根。
- 两条通道：任务收口时主动评估是否产生可复用项目经验；用户明确点名要求沉淀时直接进入。
- 查重先行：`ls . | grep '^project-'`，已有同主题则更新而非新建；一个 skill 只做一件事，不把无关主题塞进同一个。
- 分层铁律：换项目就不成立的规则落项目级；通用规则落用户级且不带 `project-` 前缀，项目级只写本项目差异并引用通用层，不复制通用正文。
- 新建用 `.system/skill-creator/scripts/init_skill.py`，完成后跑 `quick_validate.py`；description 四段式【适用】【边界】【不负责】【触发】，必含触发词与边界词。
- 项目本地 skill 不代替 `knowledge-flow` 的知识库笔记沉淀；两者可并行，但落点不同。
- 改动 skill 的 description 或 `##` 标题后，运行 `skill-dictionary/generate_dictionary.py` 刷新 `字典.md` 与 `data.js`。

## 外部 skill 吸收

- 三条通道：外部吸收、内部更新（用户级更新同步到项目本地副本）、执行中 gap 回补。
- 五条设计内核：单一可编辑资产；双重评估棘轮只升不降；独立评分与人在回路；吸收即整理、净增最小；通用不绑单一 agent。
- 三态裁决：保留本地、合并、拒绝——裁决表先给用户确认再落手，一次只推进一个 skill。
- 外部吸收完成后删除本地安装源并登记「已删除源」；吸收与查重记录写入 `workbuddy-absorption-map.md` 与 `source-notes.md`。
- 与通用 skill 冲突时交由本 skill 裁决，不在业务 skill 内私改通用层。

## Skill 卡片显示名（实测事实）

- 卡片标题读 `_skillhub_meta.json` 的 `name` 字段（marketplace 与 user 自建均如此）；SKILL.md 的 `displayName` 无效，已被实测证伪，不要再改它。
- builtin plugin 读 `.codebuddy-plugin/plugin.json` 的 `name`，微件被托管、升级会回写，只能作临时补丁。
- 不改 `slug`/`name`（那是调用关键字）；改完重启应用后生效。自建 skill 的 `_skillhub_meta.json` 中 `source` 标 `user-self-built`。
- 中文名优先级：`SLUG_TO_ZH_OVERRIDES` → `agents/openai.yaml` 的 `interface.display_name`（含中文）→ SKILL.md H1（含中文）→ 英文名 → 目录名；`github`、`TAPD`、`WSL Chrome CDP` 等专有名保留原名。
- 工具目录 `~/.workbuddy/.displayname-patch-tool/`：`scan_skills.py`、`patch_meta.py`、`create_meta.py`、`cleanup_skillmd.py`；`apply_patch.py` 已废弃。
