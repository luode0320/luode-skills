<!-- operation: get-scenario | GET /api/v1/scenarios/{id} | mcp: api_scenarios_get -->

# Read a scenario and its flow

HTTP `GET /api/v1/scenarios/{id}`

MCP tool `api_scenarios_get`

Pass `locale` and the scenario ID in the HTTP path or as MCP `scenario_id`. The response includes `scenario` and `steps`. Each entry in `steps` gives `type`, `ref_type`, `resource_id`, `enabled`, `parent_id`, and its sibling `position`. Keep `scenario.revision` for updates and deletion.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_automation/)
