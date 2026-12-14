# 工作流示例：邮件发送

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli mail send`、`wecom-cli mail send --json`
- 参数：`to`*、`to.emails`、`to.userids`、`cc`、`bcc`、`subject`*、`file_path`、`content_type`、`attachments`、`inline_images`、`reply.last_mail_id`、`reply.reply_all`*、`forward.last_mail_id`、`schedule`、`meeting`（* 为必填）
- 主题：执行前必读 / 请求参数表 / 步骤一：获取邮件内容 / 步骤二：解析收件人/抄送人 / 步骤三：写正文到本地文件 / 可选步骤四：处理附件（有附件时执行） / 可选步骤五：处理内嵌图片（有内嵌图时执行） / 可选步骤六：组装日程参数（当用户需要发送日程邀约或会议邮件时） / 步骤七：预览并发送邮件 / 关键注意点
