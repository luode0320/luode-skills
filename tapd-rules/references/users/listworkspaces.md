# ListWorkspaces

> 字段索引：保留接口路径与参数字段；调用细节以 api-index.md 与实测返回为准。

- 接口：GET `${TAPD_API_ENDPOINT}/open_user_app/workspace_list` — 获取当前用户有权限访问的所有工作空间（项目）列表。当 `TAPD_WORKSPACE_ID` 和 `TAPD_WORKSPACE_IDS` 均未配置时，可用此接口自动获取。
- 参数：`id`、`name`、`pretty_name`
- 主题：请求示例 / 返回示例 / 返回字段说明
