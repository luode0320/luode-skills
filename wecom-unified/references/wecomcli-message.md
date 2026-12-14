# 企业微信发送消息

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli identity whoami`、`wecom-cli message aibot sessions list`、`wecom-cli message aibot send`、`wecom-cli message aibot send --json`
- 参数：`sessions`、`sessions[].chat_id`、`sessions[].chat_name`、`sessions[].chat_type`、`sessions[].last_msg_time`、`sessions_count`、`chat_id`*、`msg_type`*、`markdown`、`image`、`file`、`voice`、`video`、`video.media_id`*、`video.title`、`video.description`（* 为必填）
- 主题：适用范围 / 能力依赖 / 获取能发送消息的会话列表 / 发送消息 / 关键约束
