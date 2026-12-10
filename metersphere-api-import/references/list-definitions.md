<!-- operation: list-definitions | GET /api/v1/api-definitions | mcp: api_definitions_list -->

# Find HTTP definitions for scenario steps

HTTP `GET /api/v1/api-definitions`

MCP tool `api_definitions_list`

The key needs Read API definitions permission. Pass `locale`, optional exact `name`, `page` (default 1), and `page_size` (default 20, max 100). Returns `items` with `id`, `name`, `method`, `path`, plus `total`, `page`, and `page_size`. Copy a returned `id` to `definition_id` in a scenario step.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_definition/)
