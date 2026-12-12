---
name: metersphere-api-import
description: '操作公司内网 MeterSphere 测试平台：接口定义导入、接口模块查询与创建、接口测试场景编排、功能测试用例维护，HTTP OpenAPI v1 与 Streamable HTTP /mcp 双通道等价。触发于用户要求把接口导入测试平台、同步接口文档或维护平台用例时。只负责 MeterSphere 平台操作，不负责接口契约与命名设计（api-contract-rules）与 TAPD 平台操作（tapd-cli）；凭据真源是知识库 60-Secrets，命中后先做环境预检再发请求。'
descriptions:
  zh-Hans: "内网 MeterSphere 测试平台:接口定义导入、场景编排、功能用例维护与版本冲突处理。"
displayNames:
  zh-Hans: "测试平台接口导入"
---

# 内网 MeterSphere 接口导入

## 定位

- 平台是公司内网的 MeterSphere 实例,同时提供两套等价能力:HTTP OpenAPI v1 与 Streamable HTTP `/mcp`。
- 能力范围:接口定义导入、接口模块查询与创建、接口测试场景编排、功能测试用例维护。
- 凭据真源是知识库 `60-Secrets/apitoken--metersphere--main.env`,里面只有 `METERSPHERE_BASE_URL` 与 `METERSPHERE_API_KEY` 两个变量。按路径引用读取,不把值复制进脚本、配置或项目 `.env`。

## 环境预检

命中本 skill 后、发任何请求前按序执行:

1. 取 `METERSPHERE_BASE_URL` 与 `METERSPHERE_API_KEY`:进程环境变量优先,缺失时读 `60-Secrets/apitoken--metersphere--main.env` 载入。原因:签名对 target 与 body 逐字节敏感,凭据来源分散会让同一请求复现出不同签名。
2. `METERSPHERE_BASE_URL` 缺失时只问平台地址这一个问题,不猜内网域名、不拿相近服务顶替。
3. `METERSPHERE_API_KEY` 缺失或不是 `msai_v1.<AppID>.<SigningKey>` 三段式时,请用户到平台「AI 密钥」页重新取,不伪造、不打补丁绕过。
4. 预检只判断变量是否存在,**禁止回显密钥明文**;需要指代时写 `<见 60-Secrets/apitoken--metersphere--main.env>`。
5. 平台证书由公司内部 CA(`ELLIPAL Internal Auth CA`)签发,系统根存储不认它。内网测试平台不强制校验证书,默认(`METERSPHERE_TLS` 缺省)直接连通。需要恢复完整链校验时,在同一凭据文件里写 `METERSPHERE_TLS=strict` 并配 `METERSPHERE_CA_BUNDLE=<内部 CA PEM 绝对路径>`。两种模式都不回退到 http。

## 执行入口

签名与发送统一交给 `scripts/metersphere_client.py`,不要每次手写签名代码。手写时最容易错的是 message 九行顺序、body 序列化参数和 target 里的原始查询串,错一位服务端就判签名不匹配。

```shell
# 按项目名查项目,取 projects[0].id
python scripts/metersphere_client.py projects --name <项目名>

# 查接口模块(project_id 缺省时用签名空行的无项目通道)
python scripts/metersphere_client.py modules --project-id <id>

# 新建接口模块
python scripts/metersphere_client.py create-module --project-id <id> --name <模块名> [--parent-id <父模块id>]

# 批量导入接口定义,defs.json 里是 definitions 数组
python scripts/metersphere_client.py import --project-id <id> --module-id <id|root> --definitions-file defs.json

# 任意通道调用(场景、用例等),路径必须与 /api/v1/help 返回的目录一致
python scripts/metersphere_client.py request --project-id <id> --method GET --path "/api/v1/scenarios?locale=zh-cn"

# 切换到另一个项目的密钥(每个 profile 对应 60-Secrets 里一个绑定项目的凭据文件)
python scripts/metersphere_client.py --profile exchange projects --name exchange

# 签名自检,不发网络请求
python scripts/metersphere_client.py selftest
```

脚本固定 HTTPS,不回退 http;证书校验默认跳过(内网自签 CA 不在系统根存储),`METERSPHERE_TLS=strict` 时启用完整链校验。

## 通道选择

1. 默认走 HTTP。它每条请求都能单独签名,不需要维持会话。
2. 只有用户明确要求用 MCP,或当前客户端能对每条 JSON-RPC 单独签名时,才走 Streamable HTTP `/mcp`;每条 JSON-RPC 请求各自签名,初始化、`tools/list`、工具调用分开签。
3. 客户端只支持静态请求头时,MCP 通道不可用,退回 HTTP,不要拼一次签名复用多次。
4. 同一批操作只用一条通道,不混着走,否则幂等键与 revision 的语义会在两边打架。

MCP 工具名与 HTTP 的对应关系:`api_import_projects_list` 对 `GET /api/v1/projects`,`api_definition_modules_list` / `api_definition_modules_create` 对 `/api/v1/api-definition-modules`,`api_definitions_import` 对 `POST /api/v1/api-definitions/import`;场景用 `api_scenario_modules_list` / `api_scenarios_list` / `api_scenarios_get` / `api_scenarios_create` / `api_scenarios_update` / `api_scenarios_delete`;用例用 `test_cases_list` / `test_cases_get` / `test_cases_create` / `test_cases_update` / `test_cases_delete`,`test_case_modules_list` / `test_case_modules_create`。MCP 侧的导入工具在 HTTP 请求体基础上多一个 `idempotency_key`。

## 能力地图与文档

平台对外只暴露 19 个操作,完整清单、字段与约束见 `references/index.md`,单篇细节见 `references/<operation>.md`(文件名与 help 的 `operation` 同名)。执行前先拉一次 help 对齐路径,平台升级会改契约,不凭记忆拼路径或字段。

公开 OpenAPI 之外还有三条只能走 Web UI 内部接口的链路:**环境配置(环境级前置脚本)、公共脚本 CRUD、接口调试执行**,路径、快照语义与 BeanShell / JMeter 硬坑见 `references/environment-and-scripts.md`。要做「所有接口统一鉴权」这类改造时先读这篇,不要逐个接口写死签名。

最容易踩的硬约束:

- 导入单批 1–30 条;列表 `page_size` 默认 20、上限 100;场景步骤上限 100。
- 一把密钥只绑定一个项目,`projects` 最多返回一条,`name` 必须精确匹配;平台没有对外「创建项目」操作,新建项目只能在 Web 界面完成。
- 场景模块与接口定义模块是两套独立体系,不要混用 ID。
- 更新场景只允许「未排期 + 步骤全是纯 HTTP 定义引用」,且必须提交完整新顺序,`[]` 表示清空。
- 删除场景和用例时 `revision` 走查询串(`?locale=zh-cn&revision=<最新>`),不放在 body。
- 权限按操作粒度区分:定义读取需 `Read API definitions`,场景需 `Create scenarios` 加 owner 的创建/删除权限,用例需 `test-cases:create|read|update|delete`。

## 导入接口定义

1. 先确认用户给了目标项目名。没有就先问并等待,不要拿仓库名或当前分支名猜项目。
2. `projects --name` 查项目,取返回的 `projects[0].id` 供后续签名与模块查询使用。查不到时请用户核对项目名和这把密钥对应的项目范围,不要换成另一把密钥继续试。
3. 按仓库规则读路由、请求参数和响应,组装每条定义:`name` 只写接口名称(如「查询订单」),禁止包含完整 URL、路由路径或 HTTP 方法;方法大写写进 `method`;以 `/` 开头的相对路径写进 `path`;接口用途写进 `description`。
4. 查询模块,按名称和父级确认目标模块。用户要求新建子模块时创建并带上 `parent_id`;用户明确选「未规划接口」时 `module_id` 传 `root`。
5. 每批最多 30 条。重试同一批时保留原业务内容和幂等键,只重新生成时间戳、nonce 和签名(脚本每次调用自动重算),不要连业务字段一起改。
6. 回报项目、模块、成功数量和失败项。操作范围只到保存接口定义,不顺带改别人的接口。

### description 写法

每条都填 `description`(最多 1000 字符)。首句写清接口做什么、在哪个场景使用;随后补已从代码确认的关键入参、返回内容或副作用。用途要通过路由注释、处理器及其调用的业务逻辑核实,不凭接口名推断。只有部分信息能确认时,写清已确认的行为并把剩余部分标「待确认」。源码基线、文件与行号、处理器名放最后作为溯源。

### 请求体与 schema

- `json_body` 放脱敏示例,按源码实际绑定类型构造,包含嵌套字段和数组;确认没有请求体时才省略,无法确认的字段标「待确认」。
- `json_schema` 按源码填类型、嵌套字段、必填、枚举 `enum`、格式 `format` 和正则 `pattern`。枚举取值必须有源码依据(枚举定义、映射表或验证规则),不自行编造取值。
- 数字字符串保留 `type: string` 并补 `pattern`;IP 用 `ipv4`、`ipv6` 或平台格式 `ip`。
- `responses` 每项写 `name` 与 `status_code`,可按源码补 `headers` 与 `json_body`。

## 场景编排

创建前先查项目,再用 `api_definitions_list`(或 `GET /api/v1/api-definitions`)找到项目内已有 HTTP 定义的 ID。场景的真实路径是 `GET /api/v1/scenarios`、`GET /api/v1/scenarios/{id}`、`POST /api/v1/scenarios`、`PATCH /api/v1/scenarios/{id}`、`DELETE /api/v1/scenarios/{id}`,场景模块是 `GET /api/v1/scenario-modules`;这些路径要现查 `GET /api/v1/help` 确认,不凭记忆拼。调用 `api_scenarios_create`(即 `POST /api/v1/scenarios`)时按预期顺序填 `steps`,每项传 `definition_id`,可选 `name` 和 `enabled`。读场景用 `api_scenarios_list` / `api_scenarios_get`,更新或移入回收站前先取最新 `revision`;改步骤时提交完整的新顺序,不做增量拼接。

场景创建和更新支持 `script_hooks`:在 `pre` 和 `post` 数组里按顺序填当前项目「公共脚本」的精确名称,名称必须与项目里已有脚本一字不差。省略某一侧表示保留原引用,传空数组表示清除该侧引用。签名等凭据由执行器的安全配置提供,不写进脚本钩子正文。

## 功能用例管理

1. 先在平台「AI 密钥」页给这把密钥开启需要的接口查询、导入、场景或测试用例权限。缺权限时如实报告缺哪一类,不去申请、也不改走别的账号。
2. 按项目名解析项目 ID,再用 `GET /api/v1/test-case-modules` 或 `test_case_modules_list` 找模块。
3. 新建功能用例模块用 `POST /api/v1/test-case-modules` 或 `test_case_modules_create`:先按名称与层级定位父节点,传 `locale`、`name`、`parent_id`;省略父 ID 表示建顶级模块。建模块需要「新建测试用例」权限。`root` 这种「未规划用例」占位只能用于用例的 `module_id`,不能当模块父级。
4. 用例接口:`/api/v1/test-cases` 用 GET/POST,`/api/v1/test-cases/{id}` 用 GET/PATCH/DELETE。
5. 创建时提交 `locale`、`name` 和按顺序排列的 `steps`,每步填 `action` 与 `expected_result`;也可以用 `text_description` 加 `expected_result` 写文本步骤。可补 `prerequisite`(前置条件)、`description`(备注)、`tags`、`module_id`。
6. 创建使用幂等键;修改和移入回收站前读取最新 `test_case.revision`;调整步骤时提交完整顺序;只有用户明确要求删除才移入回收站。

## 版本冲突

修改或删除场景、用例时带上读取到的 `revision`。HTTP 返回 409,或 MCP `structuredContent.code` 为 `REVISION_CONFLICT` 时:先读最新详情并查看 `conflicts`,确认双方改动互不影响才重新提交;同字段冲突、步骤顺序冲突、删除冲突一律交用户裁决,不自行合并。

## 输出规范

回报里固定包含:目标项目(名称 + ID)、目标模块、成功数量、失败项(接口名 + 状态码 + 错误信息)。导入清单逐条列出「接口名 — 方法 — 路径」,让用户能直接对账。全程不出现 `METERSPHERE_API_KEY` 的值、签名串或 nonce。

## 失败处理

| 情形 | 处理 |
| --- | --- |
| 证书校验失败(`CERTIFICATE_VERIFY_FAILED`) | 只在 `METERSPHERE_TLS=strict` 下出现;回到默认模式或补 `METERSPHERE_CA_BUNDLE`,不换 http |
| 地址连不通 | 报告地址不可达,请用户确认内网连通性与端口 |
| 401 / 403 | 密钥无效或权限未开启,指出缺的是哪一类权限,请用户在「AI 密钥」页补齐 |
| 404 | 项目名或模块 ID 不存在,重新查项目与模块,不猜 ID |
| 409 / `REVISION_CONFLICT` | 按「版本冲突」处理 |
| 5xx | 同一请求最多重试一次并保留幂等键;仍失败则报告原始状态码与响应体 |
| 单批超过 30 条 | 拆批,不一次性提交 |

## Windows 平台注意

统一写 `python scripts/metersphere_client.py ...`,不用 `python3`。路径含空格时用双引号包住。脚本只用标准库,不需要额外安装依赖。

Git Bash 会把 `--path "/api/v1/help"` 这类纯 Unix 路径改写成 `C:/Program Files/Git/api/v1/help`（Git for Windows 系统固定前缀,此处为反例展示,非本机配置路径）。脚本已自动剥离该前缀还原,更稳的写法是加前缀 `MSYS_NO_PATHCONV=1`。带查询串的路径(`?locale=zh-cn`)不受影响。
