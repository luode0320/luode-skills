<!-- operation: list-scenarios | GET /api/v1/scenarios | mcp: api_scenarios_list -->

# List scenarios

HTTP `GET /api/v1/scenarios`

MCP tool `api_scenarios_list`

Pass `locale`, optional exact `name`, `page` (default 1), and `page_size` (default 20, max 100). Returns `items`, `total`, `page`, and `page_size`. Items contain `id`, `name`, `description`, `module_id`, `status`, `revision`, and `step_count`.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_automation/)
