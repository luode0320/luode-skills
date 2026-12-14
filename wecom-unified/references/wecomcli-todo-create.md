# 创建待办 — `wecom-cli todo create`

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli todo create`、`wecom-cli todo create --json`
- 参数：`items`*、`title`*、`description`、`follower_ids`、`deadline`、`remind_at_deadline`、`success`、`todo_id`、`followers`、`extra_info`、`errmsg`（* 为必填）
- 主题：意图前置判断（在调用接口之前必须做） / 命令 / 参数 / 从用户消息推断字段 / 示例入参 / 返回 / 给用户的反馈
