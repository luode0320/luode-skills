# SCM 提交关键字（get_scm_copy_keywords）

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET ``${TAPD_API_ENDPOINT}/svn_commits/get_scm_copy_keywords``
- 参数：`workspace_id`*、`object_id`*、`type`*（* 为必填）
- 主题：获取提交关键字 / 通用调用（使用 tapd_client_stdlib.py） / 用途
