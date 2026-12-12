# 平台能力地图

公司内网 MeterSphere 对 AI 密钥只暴露 19 个操作,全部由 `GET /api/v1/help` 返回,每项同时给 HTTP 路径、MCP 工具名和文档地址。执行前先拉一次 help 对齐当前契约,平台升级后路径与字段可能变化,不要凭记忆拼。

单篇细节见同目录 `<operation>.md`,文件名与 help 返回的 `operation` 一一对应。

OpenAPI 覆盖不到的三条链路——环境配置(含环境级前置脚本)、公共脚本 CRUD、接口调试执行——见 `environment-and-scripts.md`;统一鉴权签名这类「一次配置、全项目接口生效」的改造必须先读它。

## 契约与签名

| 操作 | HTTP | MCP | 关键约束 |
| --- | --- | --- | --- |
| help | `GET /api/v1/help` | `api_import_help` | HTTP 文档公开;签名规则见 `help.md` |

密钥形如 `msai_v1.<app-id>.<base64url-key>`,末段去填充 Base64URL 解码后作 HMAC 密钥。请求头带 `Authorization: MS-HMAC-SHA256 <app-id>:<小写十六进制签名>`、`X-MS-Timestamp`(Unix 秒)、`X-MS-Nonce`(16 随机字节小写十六进制),项目维操作再加 `X-MS-Project-Id`。

## 项目

| 操作 | HTTP | MCP | 关键约束 |
| --- | --- | --- | --- |
| list-projects | `GET /api/v1/projects` | `api_import_projects_list` | 一把密钥只绑定一个项目,`projects` 最多一条;签名时项目行留空、不带 `X-MS-Project-Id`;`name` 必须精确匹配,不匹配返回空 |

平台没有「创建项目」的对外操作,新建项目只能在平台 Web 界面由有权限的账号完成。

## 接口定义模块

| 操作 | HTTP | MCP | 关键约束 |
| --- | --- | --- | --- |
| list-definition-modules | `GET /api/v1/api-definition-modules` | `api_definition_modules_list` | 返回 `project_id` 与 `modules[{id,name,parent_id,unplanned}]` |
| create-definition-module | `POST /api/v1/api-definition-modules` | `api_definition_modules_create` | 提交 `locale`、`name`、可选 `parent_id`;省略即为顶级模块;返回新模块 ID |

## 接口定义

| 操作 | HTTP | MCP | 关键约束 |
| --- | --- | --- | --- |
| import-definitions | `POST /api/v1/api-definitions/import` | `api_definitions_import` | `definitions` 1–30 条;必须带幂等键;单选 `module_id`,未规划用 `root` |
| list-definitions | `GET /api/v1/api-definitions` | `api_definitions_list` | 需 `Read API definitions`;`page` 默认 1,`page_size` 默认 20 上限 100;返回的 `id` 就是场景步骤里的 `definition_id` |

导入时 `query`、`headers` 为 `{name,value,description}` 数组;`json_body` 预填可编辑示例;`json_schema` 支持 `properties`、`items`、`required`、`enum`、`pattern`、`format`、示例、默认值与边界,**不支持引用与组合关键字**。只给 schema 时由编辑器的示例生成按钮产出示例。

## 接口场景(自动化)

| 操作 | HTTP | MCP | 关键约束 |
| --- | --- | --- | --- |
| list-scenario-modules | `GET /api/v1/scenario-modules` | `api_scenario_modules_list` | 场景模块与接口定义模块是两套,`root` 表示未规划 |
| list-scenarios | `GET /api/v1/scenarios` | `api_scenarios_list` | 分页同上;条目含 `status`、`revision`、`step_count` |
| get-scenario | `GET /api/v1/scenarios/{id}` | `api_scenarios_get` | 返回 `scenario` 与 `steps`(含 `type`、`ref_type`、`resource_id`、`parent_id`、`position`);保留 `revision` |
| create-scenario | `POST /api/v1/scenarios` | `api_scenarios_create` | 步骤上限 100;`steps` 按执行顺序给同项目已有 `definition_id`;每步可带 `name`、`enabled`(默认 true);`module_id` 默认 `root` |
| update-scenario | `PATCH /api/v1/scenarios/{id}` | `api_scenarios_update` | 必须带最新 `revision`;省略 `steps` 保留流程,传数组则整体替换,`[]` 清空;**只有未排期且步骤全是纯 HTTP 定义引用的场景允许替换步骤**;过期 revision 返回 409 |
| delete-scenario | `DELETE /api/v1/scenarios/{id}` | `api_scenarios_delete` | `locale` 与最新 `revision` 走查询串,返回 `{id,recycled:true}`,进回收站 |

`script_hooks` 用当前项目「公共脚本」的精确名称,分 `pre` 与 `post` 两个有序数组;省略某侧保留原引用,传空数组清除该侧。

## 功能用例

| 操作 | HTTP | MCP | 关键约束 |
| --- | --- | --- | --- |
| list-test-case-modules | `GET /api/v1/test-case-modules` | `test_case_modules_list` | 需 `test-cases:read`;`root` 为未规划模块 |
| create-test-case-module | `POST /api/v1/test-case-modules` | `test_case_modules_create` | 需 `test-cases:create`;子模块给 `parent_id`,`root` 不能当父级;返回 201 与新模块 ID |
| list-test-cases | `GET /api/v1/test-cases` | `test_cases_list` | 需 `test-cases:read`;按 `name` 或 `module_id` 过滤;只列回收站外的当前版本 |
| get-test-case | `GET /api/v1/test-cases/{id}` | `test_cases_get` | 需 `test-cases:read`;返回 `test_case`、有序 `steps` 与 `*_html` 原生富文本 |
| create-test-case | `POST /api/v1/test-cases` | `test_cases_create` | 需 `test-cases:create`;必须带幂等键,重试复用同一键但每次重新生成 nonce;`steps` 与 `text_description` 二选一;省略 `module_id` 进未规划 |
| update-test-case | `PATCH /api/v1/test-cases/{id}` | `test_cases_update` | 需 `test-cases:update`;带最新 `revision`;省略字段保留原值,替换 `steps` 要传完整有序列表;清空富文本用空串、清空标签用 `[]` |
| delete-test-case | `DELETE /api/v1/test-cases/{id}` | `test_cases_delete` | 需 `test-cases:delete`;`?locale=zh-cn&revision=<最新>`;用例及其版本一起进回收站 |

富文本字段一律按纯文本提交,读取时用返回的 `prerequisite_html`、`description_html`、`text_description_html`、`expected_result_html` 还原。

## 通用上限与错误

- 导入单批 1–30 条;列表 `page_size` 默认 20、上限 100;场景步骤上限 100。
- 修改场景与用例时 revision 过期返回 HTTP 409,或 MCP `structuredContent.code=REVISION_CONFLICT`,必须先重读最新详情再决定是否重提。
- 权限按操作粒度区分:定义读取 `Read API definitions`;场景需 `Create scenarios` 权限叠加项目 owner 的创建/删除权限;用例需 `test-cases:create|read|update|delete`。缺权限时如实报告缺哪一类。
