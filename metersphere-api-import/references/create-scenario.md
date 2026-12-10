<!-- operation: create-scenario | POST /api/v1/scenarios | mcp: api_scenarios_create -->

# Create a scenario with ordered HTTP steps

HTTP `POST /api/v1/scenarios`

MCP tool `api_scenarios_create`

Requires Create scenarios permission on the key and the owner's create permission. Send `Idempotency-Key` for HTTP or `idempotency_key` for MCP. In `steps`, supply existing same-project HTTP `definition_id` values in execution order. A step supports optional `name` and `enabled` (default true). `module_id` defaults to `root`. Up to 100 steps are accepted. Optional `script_hooks` attaches existing project common scripts by exact name, as ordered `pre` and `post` arrays. The key owner also needs permission to read project common scripts.

```json
{"locale":"en-us","name":"Order summary check","description":"Read the order and its summary.","module_id":"root","steps":[{"definition_id":"<first-definition-id>"},{"definition_id":"<second-definition-id>","enabled":true}]}
```


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_automation/)
