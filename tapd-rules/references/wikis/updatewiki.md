# UpdateWiki

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/tapd_wikis` — 更新一条 Wiki，返回更新后的数据。每次只允许更新一条数据。
- 参数：`workspace_id`*、`id`*、`name`、`description`、`markdown_description`、`note`、`parent_wiki_id`、`author`、`creator`、`view_count`、`created`、`modified`、`modifier`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明 / 注意事项
