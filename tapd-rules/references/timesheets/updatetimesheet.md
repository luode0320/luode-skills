# UpdateTimesheet

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/timesheets` — 更新花费工时，返回花费工时更新后的数据。每次只允许更新一条数据。
- 参数：`id`*、`workspace_id`*、`timespent`、`timeremain`、`memo`、`entity_type`、`entity_id`、`spentdate`、`owner`、`created`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
