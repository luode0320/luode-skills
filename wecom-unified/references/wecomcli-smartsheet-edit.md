# 智能表格操作参考

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli smartsheet sheets list`、`wecom-cli smartsheet fields list`、`wecom-cli smartsheet records query`、`wecom-cli smartsheet create`、`wecom-cli smartsheet import`、`wecom-cli smartsheet views list`、`wecom-cli smartsheet charts list`、`wecom-cli smartsheet sheets add` 等
- 参数：`docid`*、`sheet_title`*、`new_sheet_title`、`fields`*、`sheet_type`、`records`*、`records[].record_id`、`records[].values`、`errcode`、`views`、`charts`*（* 为必填）
- 主题：命令拼接安全规范 / 场景导航 / 编辑强制规范 / 接口说明 / 典型工作流与示范 / 注意事项 / 参数补全 / 安全提示（最高优先级）
