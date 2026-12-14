# ListComments

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/comments` — 返回符合查询条件的所有评论（分页显示，默认一页30条）。
- 参数：`workspace_id`*、`id`、`title`、`description`、`author`、`entry_type`、`entry_id`、`created`、`modified`、`root_id`、`reply_id`、`limit`、`page`、`order`、`fields`（* 为必填）
- 主题：entry_type 取值说明 / 请求示例 / 返回示例 / 返回字段说明 / 评论树结构说明
