<!-- operation: delete-scenario | DELETE /api/v1/scenarios/{id} | mcp: api_scenarios_delete -->

# Move a scenario to the recycle bin

HTTP `DELETE /api/v1/scenarios/{id}`

MCP tool `api_scenarios_delete`

Pass `locale` and the latest `revision` as HTTP query parameters, or pass `locale`, `scenario_id`, and `revision` to MCP. Requires the owner's delete permission. The result is `{id,recycled:true}`. Restore through the platform recycle bin if needed.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_automation/)
