<!-- operation: list-projects | GET /api/v1/projects | mcp: api_import_projects_list -->

# Find the project authorized by this key

HTTP `GET /api/v1/projects`

MCP tool `api_import_projects_list`

Query parameters and tool arguments: `locale` (`zh-cn` or `en-us`) and optional `name` (exact project name). Omit `X-MS-Project-Id` and leave the project signature line blank. `projects` contains at most one `{id,name}`. If the name does not match, the list is empty.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_definition/)
