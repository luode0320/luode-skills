# ListTasks

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/tasks` — 返回符合查询条件的所有任务（分页显示，默认一页30条）。
- 参数：`workspace_id`*、`id`、`name`、`description`、`creator`、`created`、`modified`、`status`、`label`、`owner`、`cc`、`begin`、`due`、`story_id`、`iteration_id`、`priority`、`priority_label`、`progress`、`completed`、`effort_completed`、`exceed`、`remain`、`effort`、`custom_field_*`、`limit`、`page`、`order`、`fields`、`release_id`（* 为必填）
- 主题：任务状态(status)字段说明 / 任务优先级(priority)字段说明 / 请求示例 / 返回示例 / 返回字段说明
