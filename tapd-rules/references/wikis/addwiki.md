# AddWiki

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/tapd_wikis` — 在项目下创建一条 Wiki，一次只能插入一条数据。
- 参数：`workspace_id`*、`name`*、`creator`*、`description`、`markdown_description`、`note`、`parent_wiki_id`、`id`、`author`、`view_count`、`created`、`modified`、`modifier`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明 / 注意事项
