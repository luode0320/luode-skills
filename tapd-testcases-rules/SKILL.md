---
name: tapd-testcases-rules
description: '【适用】TAPD 测试用例与测试计划任务：用例查询、创建、批量保存、更新、执行与分配，用例目录与字段配置，测试计划查询、关联需求与用例、执行进度，以及 XMind 与 Excel 用例导入。边界：只负责 TAPD 测试用例（tcase）与测试计划（testplan）实体的接口、字段与导入流程；不负责需求实体（归 tapd-stories-rules）、缺陷实体（归 tapd-bugs-rules）、测试策略与用例设计方法（归 test-strategy-rules 与 testing-rules）。触发：用户要求查或改 TAPD 用例、批量导入 XMind 或 Excel 用例、管理测试计划或查看执行进度时使用。'
---

# TAPD 测试用例与测试计划规则

## 入口与边界

- 本 skill 承接 TAPD 测试用例（tcase）与测试计划（testplan）实体的全部接口与字段细则；平台链接解析、CLI 安装与凭据预检、评论回写、任务推进状态机仍以 `tapd-rules` 为准，执行前先按 `tapd-rules` 完成 CLI 与环境预检。
- 强制 `tapd-cli`（或仓库脚本 `tapd-rules/scripts/tapd-cli.cjs`），禁止用浏览器操作 TAPD；Token 绝不回显。

## 常用入口

- 语法：`tapd-cli tcase <subcommand> [key=value]`、`tapd-cli testplan <subcommand> [key=value]`；`workspaceid` 可省略时取 `TAPD_WORKSPACE_IDS` 首个。
- 用例：`get_tcases`、`add_tcase`、`batch_add_tcase`、`update_tcase`、`get_tcase_categories`、`get_tcase_fields_info`；计划：`get_test_plans`、`add_test_plan`、`update_test_plan`、`get_test_plan_details`、`get_test_plan_progress`。
- 批量执行与分配：`execute_tcase_instance`、`assign_tcase_instance`、`remove_tcase_instance`；测试计划关联需求与用例每次不超过 10 条，详见对应 reference。
- XMind / Excel 批量导入流程：先用 `references/tcases/scripts/parse_xmind_tcases.py` 或 `parse_excel_tcases.py` 解析为 JSON，再按用例目录匹配 `category_id`，最后 `POST /tcases/batch_save`（每批不超过 200 条）。

## References 使用

- 用例、目录、测试计划与导入脚本位于 `references/tcases/`，完整清单见 `references/INDEX.md`；调用前必须按索引读取对应 reference，严禁凭记忆拼参数。
