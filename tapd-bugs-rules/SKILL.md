---
name: tapd-bugs-rules
description: '【适用】TAPD 缺陷（Bug）任务：缺陷列表查询、创建、更新、批量处理、状态流转、字段候选值、关联需求、合并复制、密级缺陷与系统字段配置，以及 Bug 版本与当前迭代查询规则。边界：只负责 TAPD Bug 实体的接口、字段与操作规范；不负责需求实体（归 tapd-stories-rules）、测试用例与测试计划（归 tapd-testcases-rules）、根因分析与代码修复（归 bug-rules）。触发：用户要求查或改 TAPD 缺陷、填写 Bug 版本或当前迭代、批量处理缺陷、查缺陷字段或关联关系时使用。'
---

# TAPD 缺陷（Bug）规则

## 入口与边界

- 本 skill 承接 TAPD 缺陷（Bug）实体的全部接口与字段细则；平台链接解析、CLI 安装与凭据预检、评论回写、任务推进状态机仍以 `tapd-rules` 为准，执行前先按 `tapd-rules` 完成 CLI 与环境预检。
- 强制 `tapd-cli`（或仓库脚本 `tapd-rules/scripts/tapd-cli.cjs`），禁止用浏览器操作 TAPD；Token 绝不回显。
- Bug 严禁修改原始描述；创建人只能是 Token 绑定的真实员工（服务端只读，误建只能作废）。

## 常用入口

- 语法：`tapd-cli bug <subcommand> [key=value]`，`workspaceid` 可省略时取 `TAPD_WORKSPACE_IDS` 首个；`-` 与 `_` 等价。
- 查询：`get_bugs`、`get_bugs_count`、`get_bugs_by_query_token`、`get_bugs_by_view_conf_id`；创建：`add_bug`；更新：`update_bug`、`batch_update_bug`；字段与候选值：`get_bug_fields_info`、`get_bug_custom_fields_settings`。
- Bug 版本字段每次写入前实时查询所属项目当前迭代，细则见 `references/bug-version-and-current-iteration.md`，吸收记录见 `references/case-current-bug-version.md`。
- 关联需求 `get_related_stories`，关联缺陷 `link_bugs`，复制 `copy_bug`，合并 `merge_bug`，密级字段见对应 reference。

## References 使用

- 缺陷接口与字段文档位于 `references/bugs/`，两份版本与迭代规则在 `references/` 顶层；完整清单见 `references/INDEX.md`，调用前必须按索引读取对应 reference，严禁凭记忆拼参数。
