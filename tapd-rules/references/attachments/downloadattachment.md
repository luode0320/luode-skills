# DownloadAttachment

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/attachments/down` — 获取单个附件下载链接。每次只能请求一个附件的下载链接，下载链接默认有效时间300秒。
- 参数：`workspace_id`*、`id`*、`type`、`entry_id`、`filename`、`description`、`content_type`、`created`、`owner`、`download_url`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
