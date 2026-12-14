# ListAttachments

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/attachments` — 返回符合查询条件的所有附件（分页显示，默认一页30条）。
- 参数：`workspace_id`*、`id`、`type`、`entry_id`、`filename`、`owner`、`limit`、`page`、`content_type`、`created`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
