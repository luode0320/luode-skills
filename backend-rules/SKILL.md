---
name: backend-rules
description: '【适用】后端接口契约、数据库访问与结构迁移、日志与链路、错误处理、配置持久化、Redis 操作、时间处理、MeterSphere 平台操作。边界：只负责这些后端实现约束与取证动作本身。不负责业务规则、schema 之外的业务口径与前端实现；根因裁决归 bug-rules，部署与发布归 ops-rules。触发：新增或修改 controller、路由、DTO、SQL、表结构、迁移、logger、trace、异常处理、重试降级、配置写入、Redis 连接或备份、时间处理、swag 注解、MeterSphere 接口导入。'
---

# 后端规则

## 接口契约

- 所有接口一律 POST + JSON body，不用 GET/PATCH/PUT/DELETE，不用 path 参数（`:id`/`{id}`）与 query 参数。
- 请求与响应解析一律用明确 DTO；不用 `map[string]interface{}`、`any`、`json.RawMessage` 作为绑定或解析入口。
- 成功与错误响应都包含状态码、状态、消息、数据四字段；响应解析同样用明确 DTO。
- 入口以 Catalog 返回的 controller/router 为准，不用 handler 包名；Go 批量路由注册用 `{ ... }` 收口，路由 path 硬编码，接口注释放注册语句上一行。
- 路径语义清晰、用路径区分操作（如 `/orders/get`、`/orders/del`）；接口代码、请求模型、响应模型与文档同步，同一项目只保留一套 Swagger/OpenAPI 主方案。
- 错误处理、swag 文档产物、鉴权与 trace 透传不混入请求模型设计。

## swag / OpenAPI 文档链路

- 当前代码是唯一真相源，不凭历史记忆或猜测补字段；`swag/` 是唯一正式输出目录。
- 自有接口：`swag/openapi.yaml` 全量总文件 + 每接口一份可独立导入的完整 YAML；单接口 YAML 不写 operation `tags`（避免 Apifox 导入新增父目录），文件名「路径名 + 中文摘要」，先剥离序号噪音；`operationId` 保持 path + method。
- 上游出站接口：每个服务独立 `swag/<vendor-slug>/`（自带 openapi、manifest、单接口文件），manifest 标 `source_type: upstream`、`coverage: partial`，只覆盖实际调用子集；根总 YAML 不聚合上游，清理不跨目录。
- `.swag-manifest.yaml` 记录路由到文件的映射、来源、summary/summary_source、更新时间与生成标记；只清理自己生成的旧文件。
- `securitySchemes` 按鉴权中间件真实校验方式生成（自定义签名头走 `apiKey` + 真实头名，description 写清算法、参与字段与密钥来源，不写密钥值）；口径变更属全量重生成范围。
- 校验：`python backend-rules/scripts/validate_openapi_yaml.py --swag-dir swag` + `git diff --check`；存在历史 `doc/5-tests/基线/` 时只读提示 `interface-inventory.yaml`，不再要求新增。

## 数据库

- 访问层：SQL 标识符（表名、字段名、索引名）统一反引号；GORM 查询、统计、更新、创建、保存显式 `Model(&models.X{})`，不依赖 `Find(&slice)` 类型推导；所有 SQL 脚本必须可在目标数据库客户端独立手动执行；表名等标识符直接写入 SQL，不依赖应用模型、模板变量或运行时替换。
- 单点使用的简单查询条件直接写在 `Where`/`Join`/`Raw` 使用处，不抽 const/var；查询默认简单，进程内可可靠完成的关联优先进程内处理，拆分先批量取数再按键组合，不得循环逐条查询（N+1）；拆分不得改变筛选、排序、分页、去重、统计、权限或事务语义；数据量失控时保留必要 JOIN 并核对索引与扫描量。
- 事务边界、锁粒度、批量分批与幂等需明确；「慢查询用技巧解决」「一致性靠大事务解决」都不是默认答案。
- 结构变更：自动迁移只执行表、字段、索引等结构 DDL，只做加法、不动存量列，不用 `AutoMigrate` 管理存量表；数据库初始化数据、回填、修复及其他业务数据写入一律手工执行，不进入自动迁移或迁移账本；自动建库、建表、建索引收口为同一条幂等链路（先查后建、显式补建索引、建库失败阻断启动其余记错）；字段必须有 `NOT NULL`、`DEFAULT`、`COMMENT` 三件套，DDL 含 `CHARSET=utf8mb4`、`ENGINE=InnoDB`，标识符反引号。
- 金额字段用 VARCHAR/CHAR 字符串；每表含 `created_at`、`updated_at`、冗余毫秒级创建时间字段与逻辑删除字段；禁物理外键，逻辑外键列建索引。
- 文件边界：一张表一个模型文件、迁移独立文件、索引独立文件；GORM tag 的 `ON UPDATE CURRENT_TIMESTAMP` 不得放进 `default:`，须并入 `type:` 或依赖 autoUpdateTime。
- 存量表纳入自动迁移前先完成五段等价性验证（含真实环境结构 dump）；schema 未稳定前不进入访问层实现。

## 日志与错误

- 写侧：一律用项目日志框架（Go 统一 `utils/log/`），不调用 `fmt.Println`、`println`、`console.log` 等控制台打印；级别、路径、轮转、输出目标来自配置文件；初始化顺序 `LoadConfig` → `InitLogger`，仅初始化一次，不写 `Init(config.LogConfig{})` 这类空配置预初始化。
- 业务日志默认中文，仅协议字段、固定 key、第三方原文可保留原文；开头用 `[业务简要说明]` 前缀（如 `[失败回调]`）；每条含可反查稳定标识（request-id / trace-id / 订单号），纯本地任务用业务键。
- 错误文案使用英文：包括 `errors.New`、`fmt.Errorf` 自写的错误消息，以及直接对外返回的错误文案。业务日志正文使用中文；日志附带错误时，用中文描述业务上下文，保留必要的错误原文。
- 排版：`Infof/Errorf/Warnf` 能一行则一行；需要换行时模板独占首行、参数从下一行起连续排列，不交错拆分。
- 用户要求补日志时，只收敛当前未提交的改动文件；改动文件内与改动上下文相关的既有日志须一并复核。
- 读侧（取证）：先按约定定位日志文件与当日文件，不凭记忆猜路径；按 request-id/trace-id 反查一次请求全链路；时间窗 + 关键词过滤取证；DEBUG 级别切换与调试窗口记录并回收恢复；取证片段带时间戳、文件路径与行号；核心字段脱敏；读日志只做取证，根因裁决归 `bug-rules`。
- 错误处理：先分输入错误、业务错误、依赖错误、系统错误；再定局部还是全局处理；重试、超时、降级、fallback 各有适用条件，不一概重试、吞掉或降级；`go func()`、worker、后台任务入口须 recover。

## 配置持久化写入安全

- 不做「读出 → 二次序列化 → 写回」；不要把读接口响应体直接回灌写接口（先核对写接口形状契约，做首字符与必需顶层键冒烟）；不用整篇覆盖解决单点问题。
- 写优先走应用提供的配置写入 API；需直写存储时用 hex 编码，写完立即回读：字节层（长度、真实换行数、md5）+ 语义层（可被解析器解析、必需顶层键非空、无意外新增键），任一不过即回滚。
- 故障判据：端口漂移 + 关键路由 404 + 内容塌缩成单行；先定位写入源再修复；容器单文件绑定用 `stat` 比对 inode/size 判断是否脱钩，恢复用 `docker restart` 重建绑定，预防优先目录挂载。
- 生产写操作需先声明目标与影响并取得确认；凭据、连接串不回显到日志、报告或回复。

## Redis、时间与 MeterSphere

- Redis：连接取 `REDIS_HOST/REDIS_PORT/REDIS_DB/REDIS_PASSWORD`（缺省 `127.0.0.1:6379/0`），禁硬编码；先 `PING` 校验；读前 `TYPE <key>` 分发并展示 TTL，不要一律 `GET`；备份行格式 `TYPE|key|ttl|值`；`FLUSHDB` 先展示待删数量并键入 `YES FLUSH` 双确认；生产实例无确认禁 `MONITOR`、`KEYS '*'`；每步留审计记录。缓存 key 设计、过期策略与并发保护不在本域。
- 时间：业务时间统一复用 `timeUtil`：`GetNow()`、日月边界工具、`ParseTime`/`TimeToString`/`SecondsToTime`/`MillisecondsToTime`/`FormatYYYYToTimestamp`；不在业务主逻辑散写 `time.Now().In(...)`、`time.Date(...)` 与裸日期格式串；能力不足先补 `timeUtil` 再改调用方。
- MeterSphere：凭据由项目配置 / 进程环境变量自行控制，备份见 `60-Secrets/apitoken--metersphere--main.env`（`METERSPHERE_BASE_URL`、`METERSPHERE_API_KEY`），进程环境变量优先、缺失时载入备份，绝不回显；密钥须为 `msai_v1.<AppID>.<SigningKey>` 三段式。签名与发送统一走 `python backend-rules/scripts/metersphere_client.py`（projects / modules / create-module / import / request / selftest），默认 HTTP OpenAPI v1；仅用户明确要求且每请求单独签名时才走 `/mcp`，同批只用一条通道。
- MeterSphere 约束：执行前先拉 `/api/v1/help` 对齐路径；单批导入 1 到 30 条、`page_size` ≤100、场景步骤 ≤100；`name` 只写接口名，`method`、`path` 分开填；枚举值须有源码依据；修改或删除带读取到的 `revision`，遇 409 / `REVISION_CONFLICT` 不自行合并、交用户裁决；5xx 最多重试一次并保留幂等键。
