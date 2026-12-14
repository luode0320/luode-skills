# Releases（发布计划）

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET ``${TAPD_API_ENDPOINT}/releases``
- 参数：`workspace_id`*、`id`、`name`、`startdate`、`page`（* 为必填）
- 主题：查询发布计划列表 / 通用调用（使用 tapd_client_stdlib.py） / 用途
