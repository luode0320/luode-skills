<!-- operation: create-test-case | POST /api/v1/test-cases | mcp: test_cases_create -->

# Create a functional test case

HTTP `POST /api/v1/test-cases`

MCP tool `test_cases_create`

Requires `test-cases:create`. Send an `Idempotency-Key` header (MCP `idempotency_key`) and reuse it with the same content on retry. Always sign each attempt with a fresh nonce.
The project default case template is used. Omit `module_id` for Unplanned. Optional fields include `tags`, `prerequisite` and `description`. Submit either a nonempty `steps` array or plain `text_description` with optional `expected_result`. Rich text fields are entered as plain text.
```json
{"locale":"zh-cn","name":"正常登录","module_id":"root","prerequisite":"账号已启用","steps":[{"action":"输入有效凭据并登录","expected_result":"进入首页"}],"tags":["smoke"]}
```


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/test_case/test_case/)
