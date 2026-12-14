# ListIterations

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/iterations` — 返回符合查询条件的所有迭代（分页显示，默认一页30条）。
- 参数：`workspace_id`*、`id`、`name`、`description`、`startdate`、`enddate`、`workitem_type_id`、`plan_app_id`、`status`、`creator`、`created`、`modified`、`completed`、`locker`、`custom_field_*`、`limit`、`page`、`order`、`fields`、`lock_info`（* 为必填）
- 主题：迭代状态(status)字段说明 / 请求示例 / 返回示例 / 返回字段说明
