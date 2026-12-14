# 操作参考：查询会议列表

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli meeting list --json`、`wecom-cli meeting get --json`
- 参数：`begin_time`、`end_time`、`cursor`、`limit`、`meeting_ids`*、`meeting_ids[].meeting_id`*、`meeting_ids[].sub_meeting_id`（* 为必填）
- 主题：命令 / 请求参数（list） / 返回字段（list） / 请求参数（get） / 返回字段（get） / 约束 / 工作流 / 翻页策略 / 示例请求 / 典型场景 / 安全提示（最高优先级）
