---
name: golang-patterns
description: Go 语言惯用模式、最佳实践与编码约定，用于构建健壮、高效、可维护的 Go 应用。编写、评审或排查 Go 代码时启用；提供并发、接口、错误处理等模式指引与陷阱速查清单（goroutine 泄漏、nil interface、错误链等高频坑）。只提供通用 Go 模式与陷阱速查，不代替具体场景的专项加固（如 HTTP 超时走 `go-http-timeout-hardening`）、项目架构设计或代码审查结论。
metadata:
  origin: ECC
---

# Go 开发模式

本 Skill 提供 Go 语言常用工程模式与最佳实践，目标是：代码可读、行为可预测、易维护。

## 何时启用

- 编写新的 Go 代码
- 评审 Go 代码
- 重构已有 Go 代码
- 设计 Go 包与模块边界

## 核心原则

### 1. 简单与清晰优先

Go 倾向简单直接，避免“聪明但难懂”的写法。

### 2. 零值可用

类型设计应让零值就能安全使用，尽量减少额外初始化负担。

### 3. 接口输入、结构体输出

函数参数优先接收接口，返回值优先返回具体类型，减少不必要抽象。

### 4. 错误是值（error as value）

错误必须显式处理，不要忽略或滥用 panic。

### 5. 清晰的数据流和依赖注入

避免包级可变全局状态，尽量通过构造函数注入依赖。

## 错误处理模式

### 包装错误并补上下文

```go
func LoadConfig(path string) (*Config, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("load config %s: %w", path, err)
	}

	var cfg Config
	if err := json.Unmarshal(data, &cfg); err != nil {
		return nil, fmt.Errorf("parse config %s: %w", path, err)
	}
	return &cfg, nil
}
```

### 使用 `errors.Is` / `errors.As`

- `errors.Is`：判断哨兵错误（如 `sql.ErrNoRows`）
- `errors.As`：判断具体错误类型（自定义错误）

### 不要忽略错误

- 禁止无理由 `result, _ := ...`
- 若确实可忽略，写出明确注释说明原因

## 并发模式

### Worker Pool

适用于可并行任务批量处理，配合 `sync.WaitGroup` 管理生命周期。

### Context 驱动取消与超时

- I/O / 网络调用应使用 `context.Context`
- 使用 `context.WithTimeout` 设置上限

### 优雅停机

- 捕获 `SIGINT` / `SIGTERM`
- 使用 `server.Shutdown(ctx)` 平滑下线

### `errgroup` 协调并发

- 并行任务中任一失败可统一中断
- 适合聚合多个外部请求

### 防止 goroutine 泄漏

- channel 写入用 `select` + `ctx.Done()` 兜底
- 必要时使用带缓冲 channel
- 写 `go func()` 前先检查项目是否已有统一协程封装；有则优先复用项目既有风格，避免在同一工程里出现多套并发启动写法

### goroutine 必须做 panic 保护

- 所有 `go func()` / 后台 goroutine 都必须在入口处加 `defer func(){ if r := recover(); r != nil { ... } }()`
- 不允许让 panic 直接从 goroutine 向外逃逸；必须在 goroutine 边界转成日志、错误回传或告警
- 公共异步封装也必须内部 recover，不能默认调用方自己兜底

## 接口设计

### 接口小而专注

- 倾向单一职责小接口（如 `io.Reader`）
- 通过组合扩展能力

### 接口定义在使用方

- 在消费侧定义“我需要什么能力”
- 实现侧只负责实现，不强绑定上层接口

## 包结构与命名

### 命名约定

- 避免冗余后缀（如 `userService`）

## 常量与枚举

- 常量、状态码、枚举值必须使用显式赋值。
- 禁止使用 `iota` 定义常量和枚举，避免因插入/调整顺序造成语义漂移，也避免读码时需要按位置推导实际值。
- 当状态需要跨包、跨模块、跨接口长期复用时，必须给出可读的显式数值和注释说明，而不是依赖位置隐式生成。

### 避免包级可变状态

- 不要在 `init()` 中创建全局数据库连接并共享
- 通过构造器注入依赖更清晰可测

## 结构体与 API 设计

### Functional Options

适用于可选参数较多的构造函数。

### 避免转发式冗余封装

导出函数体只有一行、只是把参数原样或做简单转换后转发给一个只有这一个调用方的私有函数（通常私有函数只是加了 `Match`/`Impl` 之类后缀），而这层拆分没有带来复用、独立测试或真实语义转换的价值时，只是"看起来分层"，只会让读者多跳一层才能看懂逻辑，应直接内联。

```go
// 反例：getEffectiveChannelByMatch 只有这一个调用方，拆出来没有独立价值
func GetEffectiveChannel(channel, id string) string {
	return getEffectiveChannelByMatch(channel, isMatched(id))
}

func getEffectiveChannelByMatch(channel string, matched bool) string {
	if !matched {
		return channel
	}
	return channel + suffix
}
```

```go
// 正例：直接内联，逻辑一目了然，少一层跳转
func GetEffectiveChannel(channel, id string) string {
	if !isMatched(id) {
		return channel
	}
	return channel + suffix
}
```

判断要不要拆出私有函数，看这次拆分本身是否有独立存在的理由，而不是看"看起来更分层"：

- 私有函数被多处调用，值得拆分复用
- 私有函数需要独立编写单元测试覆盖其行为，值得拆分
- 私有函数做的是真实的语义/签名转换（如适配某个接口），不是简单转发，值得拆分
- 以上都不满足，只是套一层同名转发，应直接内联到导出函数里

本规则不是要求消灭所有私有 helper 函数：只要私有函数承担独立语义、有独立测试价值或被多处复用，就应该继续保留，不要为了"少一个函数"把不相关逻辑硬塞进一个大函数。

### 组合优于继承

使用 embedding 复用能力，但要避免语义混乱。

## 性能与内存

### 预分配 slice

已知大小时用 `make([]T, 0, n)`，减少扩容次数。

### 热点场景复用对象

高频分配可考虑 `sync.Pool`，但不要过度使用。

### 字符串拼接

循环拼接优先 `strings.Builder` 或 `strings.Join`。

## 工具链与质量门禁

### 常用命令

```bash
go build ./...
go test ./...
go test -race ./...
go vet ./...
golangci-lint run
go mod tidy
gofmt -w .
goimports -w .
```

### 推荐实践

- 本地与 CI 都执行格式化和 lint
- 优先修复 `errcheck`、`staticcheck`、`govet` 关键问题

## 快速记忆

- 接口入参，结构体返回
- 错误必须处理
- 上下文贯穿 I/O 调用
- 尽早返回，减少嵌套
- 代码要“无聊但可靠”

## 陷阱速查（Traps Checklist）

编码或评审 Go 代码时，把高频坑当「上线前检查表」逐类过一遍。完整清单见 [references/go-traps-checklist.md](references/go-traps-checklist.md)，重点三类高发区：

| 陷阱类别 | 高发点 | 一句话要点 |
|---|---|---|
| Goroutine 泄漏 | 无退出条件、for range 无人 close、ctx 取消不生效 | 写 `go func()` 前先想清退出条件，循环内检查 `ctx.Done()` |
| nil interface | nil 指针放入接口 ≠ nil 接口 | 接口为 nil 当且仅当 type 与 value 同时为 nil |
| 错误链 | sentinel 每次 new、忘记 Unwrap | 哨兵 `var ErrX` 定义一次，包装后必须 `errors.Is/As` |
| Defer | 参数立即求值、循环内累积、LIFO | 需要延迟取值就包闭包，`defer mu.Unlock()` 紧跟 Lock |
| Channel | nil/closed channel、select 随机、只有 sender 能 close | make 后再用，close 责任唯一化 |
| 集合 | slice 共享底层数组、map 写 nil panic、并发不安全 | 需要独立就复制；并发访问用 `sync.Map` 或加锁 |
| 构建 | go:embed 相对源文件、init 顺序非直觉 | 嵌入路径写相对源文件目录，init 不做依赖顺序敏感的事 |

## 常见反模式

- 长函数中使用裸返回（`return`）
- 用 panic 做业务分支控制
- `go func()` 里不加 recover 就直接执行复杂逻辑
- 把 `context.Context` 放进 struct 字段
- 同一类型混用值接收者和指针接收者但无明确规则
- 导出函数只做一行转发到近乎同名的私有函数（如 `GetX` → `getXMatch`），无复用、无独立测试、也无实质语义转换

## 最终要求

当存在多个可行写法时，优先选择：

1. 更可读
2. 更显式
3. 更容易测试
4. 更容易定位问题

记住：Go 的优秀代码通常不是“技巧最多”，而是“最容易让团队看懂并稳定迭代”。
