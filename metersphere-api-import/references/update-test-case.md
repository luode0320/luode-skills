<!-- operation: update-test-case | PATCH /api/v1/test-cases/{id} | mcp: test_cases_update -->

# Update a functional test case

HTTP `PATCH /api/v1/test-cases/{id}`

MCP tool `test_cases_update`

Requires `test-cases:update`. Send `locale`, the latest `revision`, and the fields to change, for example `{"locale":"zh-cn","revision":1770000000000,"description":"覆盖正常登录流程"}`. MCP also takes `test_case_id`. Omitted fields are kept. Pass all ordered steps when replacing `steps`, or use `text_description` and `expected_result` for text mode. Use an empty string to clear a rich text field or an empty array to clear tags. A stale revision returns HTTP 409 with `code=REVISION_CONFLICT` and `conflicts`. MCP returns the same object in `structuredContent` with `isError=true`. A conflict lists the expected/current revision and changed fields when the earlier snapshot is available. Re-read the record and review the changes before submitting again.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/test_case/test_case/)
