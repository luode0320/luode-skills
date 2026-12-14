# CountTimesheets

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/timesheets/count` — 计算符合查询条件的花费工时数量并返回。
- 参数：`workspace_id`*、`id`、`entity_type`、`entity_id`、`timespent`、`spentdate`、`owner`、`created`、`memo`、`is_delete`、`count`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
