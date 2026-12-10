<!-- operation: create-test-case-module | POST /api/v1/test-case-modules | mcp: test_case_modules_create -->

# Create a functional test case module

HTTP `POST /api/v1/test-case-modules`

MCP tool `test_case_modules_create`

Requires `test-cases:create`. Send `locale` and a module `name`. For a child module, set `parent_id` to an existing module ID in this project. Omit the field for a top-level module. The Unplanned entry (`root`) can hold cases, but cannot be a parent.
```json
{"locale":"zh-cn","name":"登录回归","parent_id":"<existing-test-case-module-id>"}
```
HTTP returns 201 with the module `id`, `name`, and `parent_id` (empty for top-level). Use the returned ID as `module_id` when creating a case. A duplicate name under the same parent returns 409. Refresh the module list and use the existing ID if a previous request may already have succeeded.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/test_case/test_case/)
