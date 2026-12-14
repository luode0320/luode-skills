# 视图类型（ViewType）完整参考

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli smartsheet views list --json`、`wecom-cli smartsheet views update --json`
- 参数：`view_id`、`view_title`、`view_type`、`property`、`property_gantt`、`property_calendar`、`col_infos`、`start_date_field_title`、`end_date_field_title`、`field_title`、`width`、`checkbox`、`number`、`autonumber`、`currency`、`percentage`、`progress`、`phone_number`、`barcode`、`date_time`（紧凑格式）`、`created_time`（紧凑格式）`、`modified_time`（紧凑格式）`、`date_time`（宽松格式）`、`created_time`（宽松格式）`、`modified_time`（宽松格式）`、`created_user`、`modified_user`、`email`、`single_select`、`select`、`user`、`attachment`、`image`、`reference`、`two_way_link_records`、`wwgroup`、`formula`、`lookup`、`url`、`location`、`text`、`auto_sort`、`sort_spec`、`group_spec`、`filter_spec`、`is_field_stat_enabled`、`field_visibility`、`frozen_field_count`、`color_config`、`sort_infos`、`desc`、`groups`、`conjunction`、`conditions`、`field_type`、`operator`、`string_value`、`number_value`、`bool_value`、`user_value`、`date_time_value`、`value`、`type`、`id`、`color`、`condition`（* 为必填）
- 主题：命令拼接安全规范 / View（视图结构） / ViewParam（视图操作参数） / ViewType 枚举 / 特殊视图属性 / ViewProperty（视图属性） / FilterSpec（过滤设置） / 通用枚举值 / 填色设置 / 其他通用结构
