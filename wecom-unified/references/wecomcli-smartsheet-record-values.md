# 记录值（Record Value）类型参考

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli smartsheet records add`、`wecom-cli smartsheet records query`、`wecom-cli smartsheet images upload`、`wecom-cli smartsheet files upload`、`wecom-cli smartsheet images upload --json`、`wecom-cli smartsheet files upload --json`
- 参数：`text`、`number`、`checkbox`、`date_time`、`image`、`attachment`、`user`、`url`、`select`、`progress`、`phone_number`、`email`、`single_select`、`reference`、`location`、`autonumber`、`currency`、`wwgroup`、`percentage`、`barcode`、`media_id`*、`docid`*、`userId`、`userName`、`link`、`title`、`imageUrl`、`fileUrl`、`id`、`source_type`、`latitude`、`longitude`、`address`、`record_id`、`chat_id`（* 为必填）
- 主题：命令拼接安全规范 / 上传附件到文档空间 / 各类型 CellValue 详细结构
