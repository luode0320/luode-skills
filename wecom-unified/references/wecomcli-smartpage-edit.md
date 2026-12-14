# 智能文档编辑 API 参考

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli smartpage pages get --json`、`wecom-cli smartpage images upload`、`wecom-cli smartpage files upload`、`wecom-cli smartpage images upload --json`、`wecom-cli smartpage files upload --json`、`wecom-cli smartpage pages update --json`、`wecom-cli smartpage pages append --json`、`wecom-cli smartpage pages overwrite --json` 等
- 参数：`docid`*、`url`、`content_type`*、`page_id`*、`file_path`*、`media_id`、`create_page`、`create_page.page_name`*、`create_page.parent_page_id`、`create_page.index`、`delete_page`、`delete_page.page_id`*、`rename_page`、`rename_page.page_id`*、`rename_page.new_name`*、`move_page`、`move_page.page_id`*、`move_page.new_parent_page_id`、`move_page.index`、`update_page_layout`、`update_page_layout.page_id`*、`update_page_layout.layout`*、`table_name`、`method`*、`mdx`、`block_id`、`block_ids`、`status`、`inserted_block_ids`、`deleted_block_ids`、`new_block_id`（* 为必填）
- 主题：命令拼接安全规范 / 读取所有页面内容 (smartpage pages get) / 上传附件到文档空间 / 修改页面结构 (smartpage pages update) / 追加内容到页面 (smartpage pages append) / 覆盖页面内容 (smartpage pages overwrite) / 获取关联的数据表信息 (smartpage databases get) / 编辑页面 Block (smartpage blocks update) / 各操作类型调用示例 / 工作流一: 管理智能文档页面结构 / 工作流二: 读取并修改已有智能文档内容 / 安全提示（最高优先级）
