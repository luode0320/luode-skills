---
name: tapd-stories-rules
description: '【适用】TAPD 需求（Story）任务：需求列表查询、创建、更新、状态流转、字段候选值与自定义字段、分类、关联关系、需求关联缺陷与用例、时间关联与批量处理。边界：只负责 TAPD Story 实体的接口、字段与操作规范；不负责缺陷实体（归 tapd-bugs-rules）、测试用例与测试计划（归 tapd-testcases-rules）、评论回写与任务推进状态机（归 tapd-rules）。触发：用户要求查或改 TAPD 需求、流转需求状态、查需求字段或关联关系、批量创建或更新需求时使用。'
---

# TAPD 需求（Story）规则

## 入口与边界

- 本 skill 承接 TAPD 需求（Story）实体的全部接口与字段细则；平台链接解析、CLI 安装与凭据预检、评论回写、任务推进状态机仍以 `tapd-rules` 为准，执行前先按 `tapd-rules` 完成 CLI 与环境预检。
- 强制 `tapd-cli`（或仓库脚本 `tapd-rules/scripts/tapd-cli.cjs`），禁止用浏览器操作 TAPD；Token 绝不回显。

## 常用入口

- 语法：`tapd-cli story <subcommand> [key=value]`，`workspaceid` 可省略时取 `TAPD_WORKSPACE_IDS` 首个；`-` 与 `_` 等价。
- 查询：`get_stories`、`get_stories_count`、`get_stories_by_query_token`、`get_stories_by_view_conf_id`；创建：`add_story`、`copy_story`；更新：`update_story`、`batch_update_story`；字段与候选值：`get_story_fields_info`、`get_story_custom_fields_settings`。
- 状态流转与工作流映射见 `references/stories/update_story.md` 与 `tapd-rules/references/workflows.md`；短 ID 转长 ID 与自定义字段前置检查见 `tapd-rules/references/id-conversion.md`。
- 需求关联缺陷、需求关联用例分别走 `create_story_bug`、`create_story_tcase`；跨实体操作仍遵守对应实体子 skill 的字段规则。

## References 使用

- 全部接口与字段文档位于 `references/stories/`，完整清单见 `references/INDEX.md`；调用前必须按索引读取对应 reference，严禁凭记忆拼参数。
- 文档为字段字典：保留接口路径与参数字段，调用细节以实测返回为准。
