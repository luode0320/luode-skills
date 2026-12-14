# 智能表格取数接口参考

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli smartsheet sheets list`、`wecom-cli smartsheet sheets list --json`、`wecom-cli smartsheet records query --docid`、`wecom-cli smartsheet records list --json`、`wecom-cli smartsheet fields list --json`、`wecom-cli smartsheet views list --json`、`wecom-cli smartsheet charts list --json`、`wecom-cli smartsheet records query` 等
- 参数：`docid`*、`url`、`name`、`sheets`、`sheets[].sheet_id`、`sheets[].title`、`sheets[].type`、`sheets[].field_count`、`sheets[].record_count`、`sheets[].chart_count`、`sheets[].fields`、`--docid`*、`--sql`*、`errcode`、`values`、`rows`、`formula`、`date_time`、`checkbox`、`single_select`、`select`、`user`、`wwgroup`、`location`、`lookup`、`two_way_link_records`、`sheet_title`*、`cursor`、`limit`*、`field_titles`、`sort`、`filter_spec`、`field_title`*、`desc`（* 为必填）
- 主题：命令拼接安全规范 / 目录 / 读取前强制规范 / 命令调用格式 / 文档与资源标识 / 取数与验证规范 / 读取操作 / 安全提示（最高优先级）
