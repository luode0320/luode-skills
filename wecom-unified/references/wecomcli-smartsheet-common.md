# 智能表格文件级公共接口参考

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli smartsheet create --json`、`wecom-cli smartsheet import --json`
- 参数：`name`*、`sheet_title`、`fields`、`fields[].field_title`、`fields[].field_type`、`errcode`、`errmsg`、`url`、`docid`、`doc_name`、`passwd`、`media_id`*、`task_id`、`task_status`（* 为必填）
- 主题：命令拼接安全规范 / 场景导航 / 接口说明 / 注意事项 / 参数补全（跨能力协作）
