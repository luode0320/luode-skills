<!-- operation: create-definition-module | POST /api/v1/api-definition-modules | mcp: api_definition_modules_create -->

# Create an API definition module

HTTP `POST /api/v1/api-definition-modules`

MCP tool `api_definition_modules_create`

JSON body and tool arguments: `{"locale":"en-us","name":"Orders","parent_id":"<optional parent id>"}`. Omit `parent_id` for a top-level module. Returns the module and its ID.


For signed operations see [request signing](https://192.168.2.18:19446/api/v1/docs/help).

[MeterSphere or MCP reference](https://metersphere.io/docs/v3.x/user_manual/api_test/api_definition/)
