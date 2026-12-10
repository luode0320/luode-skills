<!-- operation: help | GET /api/v1/help | mcp: api_import_help -->

# External AI API help and signing

HTTP `GET /api/v1/help`

MCP tool `api_import_help`

HTTP help and documentation are public and return the contract for each route. `api_import_help` is also available for signed MCP clients.

Use HTTPS with certificate verification. An API key has the form `msai_v1.<app-id>.<base64url-key>`. Decode the last component to obtain the HMAC key. Send `Authorization: MS-HMAC-SHA256 <app-id>:<lowercase-hex-signature>`, `X-MS-Timestamp` (Unix seconds), `X-MS-Nonce` (16 random bytes in lowercase hex), and `X-MS-Project-Id` when required. Missing project ID is allowed for project lookup, MCP setup and MCP help only.

Sign the following UTF-8 lines joined by LF, with no trailing newline.

```text
MS-HMAC-SHA256
<app-id>
<project-id or blank>
<uppercase HTTP method>
<encoded path and raw query string>
<timestamp>
<nonce>
<Idempotency-Key or blank>
<MCP-Protocol-Version or blank>
<SHA-256 of the exact request body in lowercase hex>
```

The timestamp must be within 300 seconds. Use a fresh nonce and signature for each request. GET uses an empty body. For MCP, sign each JSON-RPC POST separately. The MCP `structuredContent` property contains the operation result.


## Operations

- [Find the project authorized by this key](https://192.168.2.18:19446/api/v1/docs/list-projects)
- [List API definition modules](https://192.168.2.18:19446/api/v1/docs/list-definition-modules)
- [Create an API definition module](https://192.168.2.18:19446/api/v1/docs/create-definition-module)
- [Import HTTP API definitions](https://192.168.2.18:19446/api/v1/docs/import-definitions)
- [Find HTTP definitions for scenario steps](https://192.168.2.18:19446/api/v1/docs/list-definitions)
- [List scenario modules](https://192.168.2.18:19446/api/v1/docs/list-scenario-modules)
- [List scenarios](https://192.168.2.18:19446/api/v1/docs/list-scenarios)
- [Read a scenario and its flow](https://192.168.2.18:19446/api/v1/docs/get-scenario)
- [Create a scenario with ordered HTTP steps](https://192.168.2.18:19446/api/v1/docs/create-scenario)
- [Update a scenario or replace its ordered steps](https://192.168.2.18:19446/api/v1/docs/update-scenario)
- [Move a scenario to the recycle bin](https://192.168.2.18:19446/api/v1/docs/delete-scenario)
- [List functional test case modules](https://192.168.2.18:19446/api/v1/docs/list-test-case-modules)
- [Create a functional test case module](https://192.168.2.18:19446/api/v1/docs/create-test-case-module)
- [List functional test cases](https://192.168.2.18:19446/api/v1/docs/list-test-cases)
- [Read a functional test case](https://192.168.2.18:19446/api/v1/docs/get-test-case)
- [Create a functional test case](https://192.168.2.18:19446/api/v1/docs/create-test-case)
- [Update a functional test case](https://192.168.2.18:19446/api/v1/docs/update-test-case)
- [Move a functional test case to the recycle bin](https://192.168.2.18:19446/api/v1/docs/delete-test-case)

For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
