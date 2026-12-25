# Go 编码规则清单

## 用途

用于沉淀团队在 Go 编码中反复出现、需要显式约束的局部编码规则。

## 规则格式

后续新增规则统一使用 bullet 追加：

- 规则内容。

## 当前规则

- 字符串去除首尾空格不是默认防御动作；只有业务规则明确要求输入归一化、外部数据已知存在首尾脏空格、或比较 / 判空 / 入库前必须统一口径时，才使用 `strings.TrimSpace`。
- 禁止在没有明确必要性的情况下，对 `item.ID`、`order.TxHash` 等字段随手包裹 `strings.TrimSpace(...)`；这类多余操作会隐藏真实数据形态，也会增加无意义的代码噪音。
- Go 常量和枚举禁止使用 `iota`，必须显式写出每个常量值；可视化和长期维护优先于少写几行代码。
- 根 `utils/` 下的工具包目录名与 Go 标准库包名冲突时（如 `time`、`json` 对应 `encoding/json`、`log`、`http` 对应 `net/http`），目录名保持不变，但该目录内 `.go` 文件的 `package` 声明必须使用带 `Util` 后缀的别名（`package timeUtil`、`package jsonUtil`、`package logUtil`、`package httpUtil`），避免调用方同时导入标准库和本工具包时出现标识符冲突。
- `utils/cron` 不与标准库冲突，但为了和上述几个工具包保持统一的 `xxxUtil` 内部命名风格，同样使用别名 `package cronUtil`；其余目录（如 `async`、`convert`）package 名与目录名保持一致，不强制加 `Util` 后缀。
- Go 函数或方法内部禁止使用 `var (...)` 分组声明局部变量，必须逐行单独 `var` 声明（如 `var bestGap int64`）；多条相邻声明的行尾中文注释按列对齐。本条只约束函数/方法内局部变量，不改动包级 `var (...)` 历史写法。
- Go 项目已有适用的公共异步封装时，业务调用层启动后台任务必须复用该封装，不得用裸 `go` 绕过统一的 panic 恢复与日志处理。以 EllipalFinance-go 为例，使用 `utils/promise` 的 `promise.New` 异步启动，`RunRounds` 保持同步；常驻任务的初始化入口不调用 `.Done()`，以免阻塞启动。若参数来自可变配置，应在启动前取值，保留原有参数求值时点。

  反例（直接启动裸协程）：

  ```go
  go crontask.RunRounds(context.Background(), warmupCfg.Sleep, warmup)
  ```

  正例（复用项目已有的 `promise.New`；`warmupCfg` 为启动前取得的配置副本）：

  ```go
  promise.New(func(_ ...interface{}) (interface{}, error) {
      crontask.RunRounds(context.Background(), warmupCfg.Sleep, warmup)
      return nil, nil
  })
  ```

- Go 文件内布局顺序：import 块之后先集中放本文件的包级声明（如 `var preCreateDedup = ...`、`const`、本文件专属私有 `type`），不要把包级 `var` 夹在两个函数中间；随后是方法/函数，先放导出入口（如 `Create`、`CreateTransactionFromProvider`），再放私有实现（如 `createTransactionFromProvider`、`create`、`quoteRange`、`quoteRate`）。同组新增方法追加在该组末尾，纯调整顺序时只移动函数与注释块，不改函数体。

## Go 专属风格约定

> 本节从 SKILL.md 下沉；原二级节降为三级节，内容逐字保留。主件只留 Go 专属风格的定位摘要与路由。

### Go 路由风格约定

- `internal/router` 中统一使用单行注册格式：`group.POST("/path", controller.Method)`。
- 参数间保留 `gofmt` 标准空格，不做手写去空格风格。
- 路由说明注释放在调用上一行，避免 inline 注释导致调用被拆成多行。
- 同一函数步骤中存在多条连续路由注册时，统一使用代码块 `{ ... }` 包裹注册语句，强化步骤边界与可读性。

### Go 局部变量声明风格约定

- 函数或方法内部需要预声明变量时，禁止使用 `var (...)` 分组声明。
- 局部变量应逐行单独声明，例如 `var order *model.AdminTenantOrder`、`var err error`。
- 多条相邻的逐行 `var` 声明，行尾中文注释按列对齐，保持视觉列齐整。
- 本约定只约束函数/方法内局部变量声明，不强制改动包级 `var (...)` 历史写法。

### Go 函数签名风格约定

- 函数或方法签名默认使用单行参数声明，不使用“每个参数一行”的多行签名写法。
- 若参数数量或语义复杂度过高导致单行可读性明显下降，优先定义参数结构体（如 `HandleStageFailureParams`）并传入该结构体。
- 避免把“参数过多”问题直接转化为多行参数列表；应通过收敛参数模型提升可读性。

### Go 代码排版补充约定

- 多参数函数调用与格式化日志调用都优先保持单行。
- 只有在单行明显过长时才换行，且换行目标要保持语义边界清楚。
- 多参数函数调用若必须换行，优先按“函数名一行、参数下一行”的方式收口；参数本身再换行时应按参数分隔符续行，可按语义分组，不要求每个参数单独一行。
- 格式化日志调用若必须换行，遵循“日志模板一行、参数下一行”的两段式写法；参数可按语义分组续行，不要求每个参数单独换行。
- 参数列表若必须继续换行，优先在参数分隔处续行，避免把同一条调用拆成多段交错块。
- 只要模板还能保留在首行，就不要把模板和第一个参数一起推到下一行。
- 反例：把 `applog.Errorf(...)`、函数调用参数、或者函数签名拆成多层碎片换行，只会增加阅读成本，不视为更优雅的风格。

### Go 编码规则清单

> 上文「当前规则」已收录 TrimSpace 与 iota 三条约束，本节不重复；此处只保留团队追加约定与正反例代码块。

- 后续团队补充 Go 编码约定时，优先追加到 `references/go-coding-rules.md` 的清单中，保持“一条规则一条 bullet”的格式。

推荐示例：

```go
applog.Infof("SEND阶段开始，order_id=%s status=%d(%s) retry_count=%d tx_hash_len=%d",
	order.OrderID, order.OrderStatus, orderStatusText(order.OrderStatus), order.RetryCount, len(strings.TrimSpace(order.TxHash)))
```

推荐示例（需要换行时）：

```go
applog.Errorf("上游接口请求失败，order_id=%s stage=%s endpoint=%s timeout_ms=%d latency_ms=%d err=%v",
	orderID, stage, resolved.URL,
	timeout.Milliseconds(), time.Since(startAt).Milliseconds(), err,
)
```

反例：

```go
applog.Errorf(
	"上游接口请求失败，order_id=%s stage=%s endpoint=%s timeout_ms=%d latency_ms=%d err=%v",
	orderID,
	stage,
	resolved.URL,
	timeout.Milliseconds(),
	time.Since(startAt).Milliseconds(),
	err,
)
```
