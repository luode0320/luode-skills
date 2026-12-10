<!-- operation: list-test-cases | GET /api/v1/test-cases | mcp: test_cases_list -->

# List functional test cases

HTTP `GET /api/v1/test-cases`

MCP tool `test_cases_list`

Requires `test-cases:read`. Use `?locale=zh-cn&page=1&page_size=20`. Optionally filter by exact `name` or a `module_id` in this project. Returns `test_cases`, `total`, `page` and `page_size`. Only current versions outside the recycle bin are listed.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/test_case/test_case/)
