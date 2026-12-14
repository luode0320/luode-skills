# ListWikis

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/tapd_wikis` — 返回符合查询条件的所有 Wiki（分页显示，默认一页30条）。
- 参数：`workspace_id`*、`id`、`name`、`modifier`、`creator`、`note`、`view_count`、`created`、`modified`、`limit`、`page`、`order`、`fields`、`description`、`markdown_description`、`parent_wiki_id`、`author`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
