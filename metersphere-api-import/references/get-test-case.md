<!-- operation: get-test-case | GET /api/v1/test-cases/{id} | mcp: test_cases_get -->

# Read a functional test case

HTTP `GET /api/v1/test-cases/{id}`

MCP tool `test_cases_get`

Requires `test-cases:read`. HTTP uses `?locale=zh-cn`; MCP arguments are `locale` and `test_case_id`. The response includes `test_case` (ID, number, module, version, step mode, tags and revision), ordered `steps`, and the native rich text as `prerequisite_html`, `description_html`, `text_description_html` and `expected_result_html`. Use its latest `test_case.revision` for changes.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/test_case/test_case/)
