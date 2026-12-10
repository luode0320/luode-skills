<!-- operation: update-scenario | PATCH /api/v1/scenarios/{id} | mcp: api_scenarios_update -->

# Update a scenario or replace its ordered steps

HTTP `PATCH /api/v1/scenarios/{id}`

MCP tool `api_scenarios_update`

Send `locale`, the latest `revision`, and any of `name`, `description`, `module_id`, `steps`, or `script_hooks`. MCP also requires `scenario_id`. Omit `steps` to keep the flow. Send the entire ordered step list to replace it, or `[]` to clear it. Only unscheduled scenarios with plain HTTP definition references allow step replacement. A stale revision returns 409. Read the scenario again before retrying.

To attach existing project common scripts, send `"script_hooks":{"pre":["Sign request"],"post":["Check response"]}`. Use the exact script names and list each in execution order. An omitted side keeps its settings. An empty array clears common-script references from that side. Inline scripts and other processors are preserved. The key owner needs permission to read project common scripts.
A revision conflict returns HTTP 409 with `code=REVISION_CONFLICT` and `conflicts`, or the same object in MCP `structuredContent` with `isError=true`. Review the current record and the changed fields before resubmitting.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_automation/)
