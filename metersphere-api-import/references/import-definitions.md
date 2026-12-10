<!-- operation: import-definitions | POST /api/v1/api-definitions/import | mcp: api_definitions_import -->

# Import HTTP API definitions

HTTP `POST /api/v1/api-definitions/import`

MCP tool `api_definitions_import`

Send `Idempotency-Key` for HTTP or `idempotency_key` in the MCP arguments. Supply `locale`, a `module_id` obtained from definition module lookup, and `definitions` (1–30 items).

```json
{"locale":"en-us","module_id":"root","definitions":[{"name":"Get order","method":"GET","path":"/orders/{id}","description":"Fetch details for the order summary page."}]}
```

Each definition also supports `query` and `headers` arrays of `{name,value,description}`, `json_body`, optional `json_schema`, and `responses` entries with `name`, `status_code`, `headers`, and `json_body`. Use an inline request schema to preserve source-confirmed `properties`, `items`, `required`, `enum`, `pattern`, `format`, examples, defaults and bounds. Reference and composition keywords are not supported by the schema editor. Send `json_body` to prefill the editable example. A schema alone lets the user generate the example in the editor. Use a relative path and describe the endpoint's purpose. Use a new signature and the same idempotency key and payload on retries.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_definition/)
