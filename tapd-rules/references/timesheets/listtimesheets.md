# ListTimesheets

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/timesheets` — 返回符合查询条件的所有花费工时（分页显示，默认一页30条）。
- 参数：`workspace_id`*、`id`、`entity_type`、`entity_id`、`timespent`、`spentdate`、`modified`、`owner`、`include_parent_story_timesheet`、`created`、`memo`、`is_delete`、`limit`、`page`、`order`、`fields`（* 为必填）
- 主题：请求示例 / 按日期查询 / 按对象类型和对象ID查询 / 按花费创建人查询 / 返回示例 / 返回字段说明
