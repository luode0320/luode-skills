# Go 工具包用法 Recipe

> 字段索引：保留每个工具包的目录位置、import 路径、包别名、函数清单与注意事项；完整示例见版本历史。

## convert：字符串与数字互转
- 目录位置：`utils/convert/`
- Go import：`<module>/utils/convert`
- 包别名：无（`convert` 不与标准库冲突）
- 关联 skill：`code-conventions-rules`
- 函数：`ParseInt64`、`FormatInt64`、`ParseFloat64`、`FormatFloat64`
- 业务层应优先使用 `convert` 包，避免在 controller/service 中散写 `strconv`。
- 入参合法性检查和出参默认值封装在 `convert` 层，调用方不需要再判断 err。
- 关联 `code-conventions-rules` 的"7 天冻结"策略：超过 7 天后只能新增不能改既有行为。

## time：时间转换与 timeUtil
- 目录位置：`utils/time/`
- Go import：`<module>/utils/time`
- 包别名：`timeUtil`（避免与标准库 `time` 冲突）
- 关联 skill：`time-util-rules`、`code-conventions-rules`
- 函数：`GetNow`、`ParseTime`、`TimeToString`、`FormatYYYYToTimestamp`
- 业务代码必须优先复用 `timeUtil`，禁止散写 `time.Now().In(...)`、`time.Date(...)` 或裸日期格式串。
- 日/月边界、自然日/月统计区间统一由 `timeUtil` 提供。
- 如果 `timeUtil` 不够用，先补 `timeUtil`，再改业务调用；关联 `time-util-rules`。

## cache/redis：Redis 缓存适配与连接边界
- 目录位置：`utils/cache/redis/`
- Go import：`<module>/utils/cache/redis`
- 包别名：无
- 关联 skill：`code-conventions-rules`
- 函数：`NewClient`
- Redis 连接初始化统一放在 `database/connection/`，`utils/cache/redis/` 只做缓存适配。
- Redis Key、Hash、缓存值等数据模型定义在 `database/model/redis/`。
- 业务侧不得直接创建 Redis 客户端，必须通过 `database/connection/` 或 `global/` 已装配引用。
- 关联 `database-query-rules` 的本地连接红线：只允许 local 配置。

## json：JSON 序列化与反序列化
- 目录位置：`utils/json/`
- Go import：`<module>/utils/json`
- 包别名：`jsonUtil`（避免与标准库 `encoding/json` 冲突）
- 关联 skill：`code-conventions-rules`
- 函数：`Marshal`、`Unmarshal`、`ToJSONString`、`PrettyPrint`
- 统一使用 `jsonUtil`，避免业务代码直接 import `encoding/json`。
- 数据脱敏、日志字段、响应序列化等统一封装在 `jsonUtil`。
- 关联 `code-conventions-rules` 的复用红线：已存在公共实现时禁止重复封装。

## log：统一日志框架封装
- 目录位置：`utils/log/`
- Go import：`<module>/utils/log`
- 包别名：`logUtil`（避免与标准库 `log` 冲突）
- 关联 skill：`code-conventions-rules`
- 函数：`Info`、`Error`、`Debug`、`WithContext`
- 项目唯一日志调用入口是 `utils/log/`，业务代码不得直接使用第三方日志库。
- 日志字段、脱敏、trace/span 传递统一由 `logUtil` 处理。
- 关联 `logging-trace-rules`：日志等级、字段、脱敏、上下文信息必须符合项目规则。

## http：通用 HTTP Client
- 目录位置：`utils/http/`
- Go import：`<module>/utils/http`
- 包别名：`httpUtil`（避免与标准库 `net/http` 冲突）
- 关联 skill：`code-conventions-rules`
- 函数：`NewClient`
- 通用 HTTP 只能位于 `utils/http/`，禁止 `utils/api/http/`。
- 第三方 API 客户端（如 Binance、微信）进入 `utils/api/<provider>/`，复用 `httpUtil` 但不得绕过其超时/错误处理。
- 关联 `code-conventions-rules`：已有公共封装时禁止重复实现。

## decimal：Decimal 高精度数值类型
- 目录位置：`utils/decimal/`
- Go import：`<module>/utils/decimal`
- 包别名：`decimalUtil`（避免与 `decimal` 标准库名冲突，与其余工具包保持统一 `xxxUtil` 命名风格）
- 关联 skill：`code-conventions-rules`、`database-query-rules`、`database-schema-rules`
- 函数：`Max`、`Min`、`NewDecimalFromFloat64`、`NewDecimalFromString`、`NewDecimalFromInt64`、`NewDecimalFromDecimal`
- Go 中 `utils/decimal/` 的 package 声明使用 `decimalUtil` 别名，避免与 `decimal` 标准库名冲突。
- 业务模型字段应使用 `decimalUtil.Decimal` 类型，配合 GORM 的 `type:decimal(...)` 标签实现数据库映射。
- 金额计算必须使用 `decimalUtil.Decimal`，禁止使用 `float64` 直接进行金额运算。
- 创建 Decimal 的首选入口是 `NewDecimalFromString`（字符串解析，推荐用于外部输入）和 `NewDecimalFromInt64`（整数，推荐用于内部计算）。

## recipe 持续扩展示例框架
- 关联 skill 的编码规则已明确
