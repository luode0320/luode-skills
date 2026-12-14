# GetAttachmentsByEntity

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/attachments` — 根据传入的实体类型（entity_type）和实体ID（entity_id），查询该实体下的附件列表。支持按缺陷、需求等业务对象查询其关联的附件。
- 参数：`workspace_id`*、`type`*、`entry_id`*、`filename`、`owner`、`limit`、`page`、`id`、`content_type`、`created`（* 为必填）
- 主题：type 字段常用值说明 / 请求示例 / 查询某缺陷下的所有附件 / 查询某需求下的所有附件 / 返回示例 / 返回字段说明
