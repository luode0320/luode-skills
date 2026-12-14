# UpdateTask

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/tasks` — 更新任务，返回任务更新后的数据。每次只允许更新一条数据。
- 参数：`id`*、`workspace_id`*、`name`、`description`、`creator`、`status`、`owner`、`current_user`、`cc`、`begin`、`due`、`story_id`、`iteration_id`、`priority_label`、`priority`、`effort`、`auto_complete_effort`、`label`、`custom_field_*`、`cus_{自定义字段别名}`（* 为必填）
- 主题：常用字段候选值 / 请求示例 / 返回示例 / 注意事项
