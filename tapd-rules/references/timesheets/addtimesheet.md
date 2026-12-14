# AddTimesheet

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：POST `${TAPD_API_ENDPOINT}/timesheets` — 新建花费工时，返回新建花费工时的数据。一次插入一条数据。注意同一 entity_type、entity_id、spentdate、owner 只能有一条工时记录。
- 参数：`workspace_id`*、`entity_type`*、`entity_id`*、`timespent`*、`owner`*、`timeremain`、`spentdate`、`memo`、`id`、`created`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
