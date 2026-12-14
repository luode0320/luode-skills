# AddComment

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/comments` — 在业务对象（需求、缺陷、任务等）下添加一条评论，一次只能插入一条数据。
- 参数：`workspace_id`*、`description`*、`author`*、`entry_type`*、`entry_id`*、`root_id`、`reply_id`、`class`、`contenteditable`、`data-userid`、`data-type`（* 为必填）
- 主题：entry_type 取值说明 / @提及（触发通知） / 回复评论 / description 支持的富文本格式 / 请求示例 / 返回示例 / 注意事项
