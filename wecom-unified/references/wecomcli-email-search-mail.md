# 邮件搜索与浏览（mail search）

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli mail get`、`wecom-cli mail search --json`
- 参数：`keywords`、`sender`、`receiver`、`begin_time`、`end_time`、`only_subject`、`only_unread`、`folder_names`、`tag_names`、`has_attachments`、`has_star`、`only_reminder`、`cursor`、`limit`、`notice`、`next_cursor`、`has_more`、`cumulative_count`、`mails_count`、`total_count`、`mails[].mail_id`、`mails[].subject`、`mails[].send_time`、`mails[].sender.name`、`mails[].sender.email`、`mails[].receivers[].name`、`mails[].receivers[].email`、`mails[].is_read`、`mails[].is_not_reminder`、`mails[].folder_name`（* 为必填）
- 主题：执行前必读 / 命令格式 / 请求参数 / 返回字段 / 使用说明 / 输出约束 / 安全提示（最高优先级）
