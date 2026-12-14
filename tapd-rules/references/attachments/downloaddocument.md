# DownloadDocument

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/documents/down` — 获取单个文档下载链接。每次只能获取一个文档下载链接。
- 参数：`workspace_id`*、`id`*、`name`、`type`、`folder_id`、`creator`、`modifier`、`created`、`modified`、`download_url`（* 为必填）
- 主题：请求示例 / 返回示例 / 返回字段说明
