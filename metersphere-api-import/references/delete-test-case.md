<!-- operation: delete-test-case | DELETE /api/v1/test-cases/{id} | mcp: test_cases_delete -->

# Move a functional test case to the recycle bin

HTTP `DELETE /api/v1/test-cases/{id}`

MCP tool `test_cases_delete`

Requires `test-cases:delete`. Send `?locale=zh-cn&revision=<latest-revision>`. MCP arguments are `locale`, `test_case_id` and `revision`. The case and its versions move to the recycle bin and can be restored in the platform.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/test_case/test_case/)
