<!-- operation: list-definition-modules | GET /api/v1/api-definition-modules | mcp: api_definition_modules_list -->

# List API definition modules

HTTP `GET /api/v1/api-definition-modules`

MCP tool `api_definition_modules_list`

Pass `locale` in the query or tool arguments, plus the signed project header. The result contains `project_id` and `modules` with `id`, `name`, `parent_id`, and `unplanned`.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_definition/)
