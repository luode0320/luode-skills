# AddTask

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/tasks` — 在项目下创建一条任务（Task），一次只能插入一条数据。
- 参数：`workspace_id`*、`name`*、`description`、`creator`、`owner`、`cc`、`begin`、`due`、`story_id`、`iteration_id`、`priority_label`、`priority`、`effort`、`label`、`custom_field_*`、`cus_{自定义字段别名}`（* 为必填）
- 主题：常用字段候选值 / 请求示例 / 返回示例 / 注意事项
