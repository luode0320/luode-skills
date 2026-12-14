# 工作流示例：邮件回复

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli mail search`、`wecom-cli mail get`、`wecom-cli mail send`、`wecom-cli mail send --json`
- 主题：执行前必读 / 步骤一：定位被回复邮件 / 步骤二：获取回复正文 / 步骤三：解析收件人 / 步骤四：写正文到本地文件（必做，无例外） / 步骤五：处理附件和内嵌图片（如有） / 步骤六：构造回复主题 / 步骤七：预览并回复邮件 / 关键注意点
