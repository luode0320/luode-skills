# 全局用户风格反例库

本文件是**全局、跨项目、跨会话**的用户代码风格反例库，由 `code-style-consistency-rules` 唯一维护。
任何仓库写代码前都应加载本库，把其中 `active` 条目当作用户明确禁止的写法规避。

## 使用约定

- 条目格式见 `style-case-template.md`；只有 `active` 条目落盘于本文件。
- 写入前必须经用户确认（candidate→active），写入流程见 `style-feedback-workflow.md`。
- 命中同一去重键的重复反馈只更新出现次数与确认时间，不新增条目。
- 本库承载“用户跨项目通用风格偏好”；某个项目专属的一次性风格约定仍写入该项目根目录 `PROJECT_STYLE.md`，由 `memory-rules` 维护。
- `code-conventions-rules` 在写码前的风格契约环节把本库 `active` 条目并入本轮契约的“禁用写法”。

## 反例条目

> 下面第一条为库结构示例条目，演示字段与代码块对照格式；后续用户确认的反例按 `style-case-template.md` 追加。

### STYLE-CASE-GO-001：错误处理禁止吞异常
- id: STYLE-CASE-GO-001
- status: active
- 语言/技术栈: Go
- 适用范围: 错误处理
- 去重键: go|错误处理|吞异常忽略error
- 来源: 库结构示例条目（2026-07-13）
- 反例（禁止这样写）:
  ```go
  data, _ := doSomething()   // 忽略 error
  ```
- 正例（应该这样写）:
  ```go
  data, err := doSomething()
  if err != nil {
      return fmt.Errorf("doSomething 失败: %w", err)
  }
  ```
- 规则一句话: Go 中禁止用 `_` 丢弃 error，必须显式判断并包装返回。
- 首次记录: 2026-07-13
- 确认时间: 2026-07-13
- 出现次数: 1

### STYLE-CASE-GO-002：常量枚举禁止使用 iota
- id: STYLE-CASE-GO-002
- status: active
- 语言/技术栈: Go
- 适用范围: 常量与枚举
- 去重键: go|常量枚举|iota
- 来源: 用户文字反馈（2026-07-13）
- 反例（禁止这样写）:
  ```go
  const (
      StatusInit = iota
      StatusRunning
      StatusDone
  )
  ```
- 正例（应该这样写）:
  ```go
  const (
      StatusInit    = 0
      StatusRunning = 1
      StatusDone    = 2
  )
  ```
- 规则一句话: Go 常量和枚举禁止使用 `iota`，必须显式写出每个常量值。
- 首次记录: 2026-07-13
- 确认时间: 2026-07-13
- 出现次数: 1

### STYLE-CASE-GO-003：函数内局部变量禁止 var 分组声明
- id: STYLE-CASE-GO-003
- status: active
- 语言/技术栈: Go
- 适用范围: 局部变量声明
- 去重键: go|局部变量声明|var分组块声明
- 来源: 用户截图反馈（2026-08-06）；用户文字反馈复发（2026-09-12）
- 反例（禁止这样写）:
  ```go
  var (
      bestGap     int64 // 当前最优候选与服务商完成时间的间隔
      bestTimeTsp int64 // 当前最优候选的上链时间
  )
  ```
- 正例（应该这样写）:
  ```go
  var bestGap int64     // 当前最优候选与服务商完成时间的间隔
  var bestTimeTsp int64 // 当前最优候选的上链时间
  ```
- 正例（带初始化的局部声明同样逐行 var）:
  ```go
  var rows []*model.ExchangeCoinsOrdered
  var err error
  var repo = repository.NewExchangeCoinsOrderedRepo()
  ```
- 规则一句话: Go 函数/方法内部禁止用 `var (...)` 分组声明局部变量，必须逐行 `var` 单独声明，行尾中文注释按列对齐；带初始化赋值的局部声明（`var repo = ...`）同样逐行单独声明，不进分组块。
- 首次记录: 2026-08-06
- 确认时间: 2026-09-12
- 出现次数: 2
- 复发提示: 2026-09-12 二次复发场景为 var 块内"纯声明 + 初始化赋值"混排（rows/err/repo 三行），用户判"这种定义风格是禁止"。逐行 var 约束同样覆盖带初始化声明。单行 var 声明中 `var` 与变量名的分隔以 gofmt 输出为准（单空格），用户示例中的 tab / 双空格对齐属编辑器显示，不作规则要求。

### STYLE-CASE-GO-004：仓储层禁止硬编码表名字符串
- id: STYLE-CASE-GO-004
- status: retired
- 语言/技术栈: Go / GORM（跨 ORM 同理）
- 适用范围: 数据库访问层
- 去重键: go|数据库访问|repository硬编码表名
- 来源: 用户截图反馈（2026-08-21，圈出 model 的 `TableName()` 与 repository 的 `tableName: "coins_browser_url_dict"` 两处同名字面量）
- 反例（禁止这样写）:
  ```go
  func NewCoinsBrowserUrlDictRepo() *CoinsBrowserUrlDictRepo {
      return &CoinsBrowserUrlDictRepo{
          db:        connection.GetDB(),
          tableName: "coins_browser_url_dict", // 与 model.TableName() 重复，两个真相源
      }
  }
  ```
- 正例（应该这样写）:
  ```go
  func NewCoinsBrowserUrlDictRepo() *CoinsBrowserUrlDictRepo {
      return &CoinsBrowserUrlDictRepo{
          db:        connection.GetDB(),
          tableName: model.CoinsBrowserUrlDict{}.TableName(),
      }
  }
  ```
- 规则状态: 用户于 2026-12-28 否定将表名单一定义源作为强制规则；SQL 文件必须可在数据库客户端独立手动执行，不依赖模型或模板变量。
- 首次记录: 2026-08-21
- 确认时间: 2026-08-21
- 出现次数: 1

### STYLE-CASE-GO-005：ORM 模型字段禁止行尾重抄 comment tag
- id: STYLE-CASE-GO-005
- status: active
- 语言/技术栈: Go / GORM（其他 ORM 与 schema description 同理）
- 适用范围: 注释放置 / 数据库模型
- 去重键: go|注释放置|模型字段行尾重复comment tag
- 来源: 用户截图反馈（2026-08-21，`database/model/db/coinsBrowserUrlDict.go` 每行 `comment:xxx` 后又跟 `// xxx`）
- 反例（禁止这样写）:
  ```go
  CType   string `gorm:"column:cType;...;comment:网络类型" json:"cType"`      // 网络类型
  AddrUrl string `gorm:"column:addrUrl;...;comment:钱包地址url" json:"addrUrl"` // 钱包地址url
  ```
- 正例（应该这样写）:
  ```go
  CType   string `gorm:"column:cType;...;comment:网络类型" json:"cType"`
  AddrUrl string `gorm:"column:addrUrl;...;comment:钱包地址url" json:"addrUrl"`
  Enabled int8   `gorm:"column:enabled;...;comment:是否启用" json:"enabled"` // 1=启用 0=禁用
  ```
- 规则一句话: 字段含义已由 `comment:` tag 承载时不写行尾重复注释；tag 缺 `comment:` 时把说明补进 tag 而不是只写行尾；行尾只留元数据放不下的信息（单位、枚举取值、业务约束、为什么）。
- 首次记录: 2026-08-21
- 确认时间: 2026-08-21
- 出现次数: 1

### STYLE-CASE-ALL-001：匿名闭包尽量用具名函数替换
- id: STYLE-CASE-ALL-001
- status: active
- 语言/技术栈: 通用（Go / JS-TS / Python 等，凡能用具名函数替代处）
- 适用范围: 匿名函数 / 闭包写法
- 去重键: 通用|匿名函数闭包|匿名闭包尽量用具名函数替换
- 来源: 用户文字反馈（2026-09-03）；立即执行匿名函数的禁止反馈（2026-12-31）
- 反例（禁止用立即执行匿名函数包裹同步逻辑）:
  ```go
  func() {
      mu.Lock()
      defer mu.Unlock()
      if current == owner {
          updateCache()
      }
  }()
  ```
- 反例（不推荐这样写）:
  ```go
  // 内联匿名函数闭包：一段逻辑被包进匿名函数，函数套函数，读起来要先跳进闭包体
  sorted := slices.SortFunc(items, func(a, b Item) int {
      if a.Priority != b.Priority {
          return b.Priority - a.Priority
      }
      return strings.Compare(a.Name, b.Name)
  })
  ```
- 正例（建议这样写）:
  ```go
  // 抽成具名函数，调用处一眼看懂比较逻辑，也便于单独测试
  func compareByPriorityThenName(a, b Item) int {
      if a.Priority != b.Priority {
          return b.Priority - a.Priority
      }
      return strings.Compare(a.Name, b.Name)
  }

  sorted := slices.SortFunc(items, compareByPriorityThenName)
  ```
- 规则一句话: Go 中禁止用 `func() { ... }()` 立即执行匿名函数包裹同步逻辑，包括为缩小 `defer Unlock` 的作用域而包裹临界区；保留原有锁范围和异常安全，优先按既有规则使用具名函数或清晰的锁操作。其他匿名闭包仍强烈不推荐，尽量抽成具名函数；`defer func()`、`go func()` 和必要回调不因本条立即执行匿名函数禁令而一概禁止。
- 首次记录: 2026-09-03
- 确认时间: 2026-12-31
- 出现次数: 2

### STYLE-CASE-ALL-002：禁用泛型+高阶函数+多回调的过度抽象（抽象收益 < 认知成本）
- id: STYLE-CASE-ALL-002
- status: active
- 语言/技术栈: 通用（Go / JS-TS / Python 等，凡存在泛型/高阶函数/回调抽象处）
- 适用范围: 泛型工具函数 + 高阶函数 + 多回调叠加的过度抽象
- 去重键: 通用|过度抽象|为省少量重复叠泛型高阶多回调宁可直写
- 来源: 用户代码反馈（2026-09-03）
- 反例（不推荐这样写）:
  ```go
  // loadSnapshot[V any] 把"缓存读->未命中->单飞构建->回填"抽象成通用工具，
  // 调用处要传 get/set/build 三个闭包，各自捕获一堆外层变量，读调用处根本看不清每个闭包做什么，
  // 必须先把工具的"契约"装进脑子，再反向拼接每个回调，认知成本被泛型+高阶+单飞三层叠加吞噬。
  loadSnapshot(key, fromBusinessSnapshotCache.Get,
      func(k string, v *FromBusinessSnapshot) {
          fromBusinessSnapshotCache.SetWithTTL(k, v, 1, swapSnapshotTTL)
      },
      func() *FromBusinessSnapshot { return buildFromBusinessSnapshot(gen, ctx, cTypeKeyword) })
  ```
- 正例（应该这样写，仅此一处调用时直写在业务层）:
  ```go
  // 缓存命中直接返回；未命中用具名构建函数平铺出逻辑，读者一行行顺着看即懂，无需理解工具契约。
  if v, ok := fromBusinessSnapshotCache.Get(key); ok {
      return v
  }
  snap, _, _ := snapshotSingleflight.Do(key, func() (any, error) {
      if v, ok := fromBusinessSnapshotCache.Get(key); ok { // 双重检查
          return v, nil
      }
      built := buildFromBusinessSnapshot(gen, ctx, cTypeKeyword) // 具名业务函数，意图自明
      fromBusinessSnapshotCache.SetWithTTL(key, built, 1, swapSnapshotTTL)
      return built, nil
  })
  return snap.(*FromBusinessSnapshot)
  ```
- 规则一句话: 强烈不推荐把仅为消除少量重复的逻辑抽象成"泛型工具函数 + 多回调/高阶函数"包裹，因为读调用处要先理解工具契约再反向拼回调，抽象收益 < 认知成本；当某个工具函数只服务一两处调用、却逼调用方传多个回调或叠泛型时，宁可容忍少量重复在业务层平铺直写，也不要上泛型高阶抽象。仅当工具函数确实有多个调用点、能稳定收敛重复时才允许抽成通用具名工具，且不得以泛型+回调层层包裹牺牲直线可读性。
- 首次记录: 2026-09-03
- 确认时间: 2026-09-03
- 出现次数: 1

### STYLE-CASE-ALL-003：同构语句组内禁止插入多行块注释
- id: STYLE-CASE-ALL-003
- status: active
- 语言/技术栈: 通用（Go / JS-TS / Python 等，凡存在逐行平行同构语句处）
- 适用范围: 注释放置 / 注释风格一致性
- 去重键: 通用|注释放置|同构语句组内插入多行块注释
- 来源: 用户代码反馈（2026-09-08，`internal/provider/buy/init.go` 的 `Init()` 三行服务商注册）；2026-09-10 同场景二次复发（注册区注释膨胀为 4 行反事实推演链）；2026-09-10 用户进一步澄清口径——不需要过程注释，只保留简单的目的注释，不做"压成一行 + 锚点"的折中
- 反例（禁止这样写）:
  ```go
  func Init() {
      onramper.New().Start(true) // 创建并注册交易所onramper
      simplex.New().Start(true)  // 创建并注册交易所simplex
      // moonpay 的注册与 onramper.excludedRamps 里的 moonpay 必须同批上线:
      // ResolveBuyProviderName 按已注册服务商判定归属, 只注册不排除会让 Onramper 仍出 moonpay 报价、
      // 下单却改道到这里, 造成 quoteId 错配
      moonpay.New().Start(true) // 创建并注册交易所moonpay
  }
  ```
- 正例（应该这样写）:
  ```go
  func Init() {
      onramper.New().Start(true) // 创建并注册交易所onramper
      simplex.New().Start(true)  // 创建并注册交易所simplex
      moonpay.New().Start(true)  // 创建并注册交易所moonpay
  }
  ```
- 规则一句话: 注册列表、初始化列表、路由表、枚举常量等逐行平行的同构语句组，一旦已形成统一的行尾短注释风格，就必须整组保持同一形态并按列对齐，禁止在其中某一行上方插入多行块注释。背景、上线顺序、耦合约束和风险权衡写进会话回复或提交说明，**代码里一行都不留**——耦合约束直接删除，不做"压成一行 + 文档锚点"的折中。代码注释只写**目的**（`// 创建并注册交易所moonpay`，这段代码做什么），不写**过程**（为什么这样做、不这样做会怎样）。
- 首次记录: 2026-09-08
- 确认时间: 2026-09-10
- 出现次数: 2
- 复发提示: 该反例已在同一文件同一函数上复发一次；命中"注册/初始化列表 + 多行解释"组合时按硬禁处理，不因"约束看起来很重要"而放宽。用户已明确：这类过程注释**直接删除**即可，代码里只保留一行目的注释。

### STYLE-CASE-GO-006：模型字段上方禁止多行机制/决策块注释
- id: STYLE-CASE-GO-006
- status: active
- 语言/技术栈: Go / GORM（其他 ORM 与 schema description 同理）
- 适用范围: 注释放置 / 数据库模型
- 去重键: go|注解放置|模型字段上方多行机制决策注释
- 来源: 用户文字反馈（2026-09-12，`ToTokenId` 字段上方 3 行机制 + 决策注释）
- 反例（禁止这样写）:
  ```go
  // 空串与非空值都由自动探测写入与解除：采样方向全部失败写空串（整个兑出币不可用），
  // 部分失败则对失败的方向各写一行非空值。人工写入的行目前与自动行不做区分，
  // 会被下一轮探测按同样规则解除（用户 2026-09-12 决定暂不区分来源，做人工下架后台时再加列）。
  ToTokenId string `gorm:"column:to_token_id;...;comment:兑入币种标识，格式同兑出币，空串表示该兑出币的全部兑入方向" json:"toTokenId"`
  ```
- 正例（应该这样写）:
  ```go
  ToTokenId string `gorm:"column:to_token_id;...;comment:兑入币种标识，格式同兑出币，空串表示该兑出币的全部兑入方向" json:"toTokenId"`
  ```
- 规则一句话: 模型字段上方禁止多行块注释；字段语义进 `comment:` tag，运行机制、来源区分决策、未来计划等过程信息一律删除，写进模块文档或提交说明，代码里一行不留。
- 规则权威: `code-conventions-rules` 的「注释」节（注释只留目的）；本库只承载写码前规避用的正反例。
- 首次记录: 2026-09-12
- 确认时间: 2026-09-12
- 出现次数: 1

### STYLE-CASE-CFG-001：配置文件项上方禁止多行过程机制与事故历史注释
- id: STYLE-CASE-CFG-001
- status: active
- 语言/技术栈: 通用（YAML / TOML / JSON 等各类配置文件与配置项声明）
- 适用范围: 配置文件注释 / 配置项注释放置
- 去重键: 通用|配置文件注释|配置项上方堆砌多行过程机制与事故历史注释
- 来源: 用户文字反馈（2026-09-18，YAML 配置项上方堆砌 5 行过程推演、事故要件与状态演进注释）
- 反例（禁止这样写）:
  ```yaml
  # 临时下架币对：单开关同时控制探测任务注册、确认任务注册、下架表从兑入列表生效
  # 已开启：探测出的下架币对经确认任务复核升级后，会真的从兑入列表消失
  # 新增下架先写待确认、不生效，由确认任务 10 分钟后复核仍失败才升级为生效，
  # 共因导致的批量误判在升级前就被速率守卫整批作废（2026-09-17 事故的修复要件）
  # 关掉它是整体停用临时下架，不是回到旧行为——旧的「只入表不生效」观测态已随单开关收敛移除
  tempDelistConfig:
    enabled: true
  ```
- 正例（应该这样写）:
  ```yaml
  # 临时下架币对：单开关同时控制探测任务注册、确认任务注册、下架表从兑入列表生效
  tempDelistConfig:
    enabled: true
  ```
- 规则一句话: 配置文件（YAML/TOML/JSON 等）中的配置项上方禁止堆砌多行过程注释；注释只写目的（单行说明该配置项的作用或控制边界），严禁写入运行时机制细节、推演逻辑、事故历史（如“某日事故修复要件”）以及与旧行为/停用状态的比对过程。如果有复杂的业务逻辑、状态机流转或多任务防护机制，默认在会话回复中说明设计全景、状态时序与边界；确需长期沉淀时写入根 `项目设计.md` 的业务链路章节或用户指定落点，配置文件里一行不留。
- 规则权威: `code-conventions-rules` 统一硬约束（配置文件同等严格，只写目的不写过程，复杂逻辑归位根 `项目设计.md` 或会话说明）。
- 首次记录: 2026-09-18
- 确认时间: 2026-09-18
- 出现次数: 1

### STYLE-CASE-ALL-004：严禁为少改代码而打补丁破坏架构（禁止外围堆flag/双轨兼容）
- id: STYLE-CASE-ALL-004
- status: active
- 语言/技术栈: 通用（Go / Python / JS-TS 等各语言业务代码与状态机）
- 适用范围: 代码改动 / Bug 修复 / 需求变更 / 架构演进
- 去重键: 通用|代码质量|严禁为少改代码打补丁破坏架构堆flag双轨兼容
- 来源: 用户文字反馈（2026-10-05）
- 反例（禁止这样写，为了少改旧逻辑在外围堆 flag 特判与双轨分流）:
  ```go
  // 面对策略参数变更或平仓规则调整，为了“不动旧订单逻辑”，在订单表加 isLegacy，
  // 在状态机到处搞 if-else 双轨分流，严重摧毁代码可读性与架构一致性
  func (s *GridEngine) OnTick(ctx context.Context, order *Order) error {
      if order.IsLegacyStrategy {
          return s.handleLegacyOrderTick(ctx, order) // 双轨历史包袱
      }
      return s.handleNewStrategyTick(ctx, order)
  }
  ```
- 正例（应该这样写，主流程统一模型，流程遗漏在主流程直接补齐）:
  ```go
  // 统一数据与规则模型，业务引擎始终保持单一、干净、自洽的主流水线。
  // 历史数据通过版本迁移脚本升级，或在数据接入层归一化；流程遗漏直接在主状态机补齐。
  func (s *GridEngine) OnTick(ctx context.Context, order *Order) error {
      // 单一主干状态流转，清晰自然
      return s.evaluateGridState(ctx, order)
  }
  ```
- 规则一句话: 改动、改 Bug、改需求严禁用打补丁的方式实现；明显的为了不改动太多而选择打补丁（如堆 flag 特判、搞新旧双轨分流、套壳胶水绕道、下游吞异常兜底）是绝对不可取的，会严重破坏代码可读性与系统架构；正常的流程遗漏（如缺失的状态转移、未处理的边界返回值、缺少必要前置校验）必须直接在原主流程中补齐，保持主干自洽。
- 规则权威: `code-conventions-rules` 统一硬约束（反打补丁与架构优先）+ `bug-rules` + `planning-rules`。
- 首次记录: 2026-10-05
- 确认时间: 2026-10-05
- 出现次数: 1

### STYLE-CASE-ALL-005：过度设计——重复计算、浅封装与过度命名常量
- id: STYLE-CASE-ALL-005
- status: active
- 语言/技术栈: 通用（Go / JS-TS / Python 等）
- 适用范围: 过度设计 / 重复计算与浅封装
- 去重键: 通用|过度设计|重复计算浅封装过度命名常量
- 来源: 用户文字反馈（2026-12-17，EllipalFinance-go 预创建去重 CHG-004 至 CHG-006 的整理诉求）
- 反例（禁止这样写，节选：省略与主题无关的十进制校验与旧单清理分支）:
  ```go
  // 仅做转发的浅封装，且查旧单前就先生成新订单号
  func NormalizePreCreateAmount(amount string) (string, bool) {
      return coins.NormalizePreCreateAmount(amount)
  }

  func PrepareQuotePreOrder(req entity.ReqCreateTransaction, rawAmount string) string {
      newOrderID := "ewtn" + strings.ReplaceAll(uuid.NewString(), "-", "")
      if req.FromAddress == "" || req.ToAddress == "" || !IsPreCreateAmountEligible(rawAmount, req.FromAmount) {
          return ""
      }
      mongoResp := GetPreOrder(req)
      if mongoResp != nil && mongoResp.OrderId != "" && mongoResp.Status != constant.PreCreateOrderStatusTwo {
          return mongoResp.OrderId // 复用了旧单，新单号白生成
      }
      return newOrderID
  }
  ```
- 正例（应该这样写，节选：完整实现与清理分支以项目源码为准）:
  ```go
  func IsPreCreateAmountEligible(rawAmount, finalAmount string) bool {
      // ... 十进制比较后直接复用已有函数，不再多包一层
      _, ok := coins.NormalizePreCreateAmount(finalAmount)
      return ok
  }

  func PrepareQuotePreOrder(req entity.ReqCreateTransaction, rawAmount string) string {
      if req.FromAddress == "" || req.ToAddress == "" || !IsPreCreateAmountEligible(rawAmount, req.FromAmount) {
          return ""
      }
      mongoResp := GetPreOrder(req)
      if mongoResp != nil && mongoResp.OrderId != "" && mongoResp.Status != constant.PreCreateOrderStatusTwo {
          return mongoResp.OrderId // 命中旧单直接返回
      }
      preOrderId := commonUtil.NewOrderID() // 未命中时才生成
      return preOrderId
  }
  ```
- 规则一句话: 动手前先问这层转发、这次提前计算、这个常量名有没有独立价值；没有独立语义、可读性或边界价值的转发/改名浅封装与单调用 helper，应复用已有函数、后移到真正需要的位置或内联，不为不用的分支构造数据，不把单次使用的字面量全提成包级常量；隐藏真实复杂度或稳定边界的 helper 不在此列；简化不得砍掉输入校验、错误处理、安全边界、超时、锁与既有键格式，必须用原有测试与构建证明契约未变。
- 首次记录: 2026-12-17
- 确认时间: 2026-12-17
- 出现次数: 1

### STYLE-CASE-ALL-006：过度使用中间件——单进程短时限频上 Redis

- id: STYLE-CASE-ALL-006
- status: active
- 语言/技术栈: 通用（Go / JS-TS / Python 等；示例为 Go）
- 适用范围: 过度设计 / 中间件选型 / 进程内短时限频
- 去重键: 通用|过度设计|单进程短时限频上共享中间件
- 来源: 用户文字反馈（2026-12-17，EllipalFinance-go 预创建去重 CHG-007）
- 反例（禁止这样写，伪代码；原实现以 Redis `SET NX PX 5000` 做跨实例占位）:
  ```go
  // 5 秒预创建闸门只有单进程限频需求，却依赖 Redis 做跨实例占位
  ok := redisGate.SetNX(ctx, gateKey, "1", 5*time.Second) // 伪代码，示意引入共享中间件
  if err != nil || !ok {
      return nil, nil // 超时或 Redis 异常分支也要处理
  }
  // ...
  ```
- 正例（应该这样写，省略与主题无关的字段；按实际实现保留请求驱动清理）:
  ```go
  var preCreateGate = struct {
      sync.Mutex
      expires   map[string]time.Time
      nextSweep time.Time
  }{expires: make(map[string]time.Time)}

  func tryAcquirePreCreateGate(key string) bool {
      preCreateGate.Lock()
      defer preCreateGate.Unlock()
      now := time.Now()
      if !now.Before(preCreateGate.nextSweep) {
          for k, expiresAt := range preCreateGate.expires {
              if !now.Before(expiresAt) {
                  delete(preCreateGate.expires, k)
              }
          }
          preCreateGate.nextSweep = now.Add(5 * time.Second)
      }
      if now.Before(preCreateGate.expires[key]) {
          return false
      }
      preCreateGate.expires[key] = now.Add(5 * time.Second)
      return true
  }
  ```
- 规则一句话: 选中间件前先问状态是否真的需要跨进程或跨实例共享或持久化；需求只在单进程内的短时限频，优先标准库互斥锁与内存到期表（请求驱动清理过期项），不引入 Redis、客户端依赖、超时分支或后台清理任务；需要跨实例协调或重启后保留状态时仍应使用共享存储；本地化必须保留同进程原子性、窗口、命中不续期和失败占窗，并明确接受各实例独立计时、重启清空这一边界变化。
- 首次记录: 2026-12-17
- 确认时间: 2026-12-17
- 出现次数: 1

### STYLE-CASE-ALL-007：方案过度设计，为完备引入代次/多版本缓存与并发机制
- id: STYLE-CASE-ALL-007
- status: active
- 语言/技术栈：通用（Go / JS-TS / Python 等）
- 适用范围：方案设计 / 缓存与并发模型
- 去重键：通用|方案过度设计|缓存代次多版本 singleflight
- 来源：用户文字反馈（2026-12-23，EllipalFinance-go `cachetask/networks` 简化）
- 反例（禁止这样写）:
  - 缓存按维度引入币种图代次、业务规则代次、singleflight 去重与独立活跃维度表（5 个文件约 550 行）。
- 正例（应该这样写）:
  - 单份共享 `map` + `sync.RWMutex`（2 个文件约 256 行），配合显式 `Clear()` 与定时预热重建，接受旧缓存窗口。
- 规则一句话：方案设计默认用一份共享状态加锁满足当前并发与刷新需求；代次、多版本、singleflight、预热表等机制必须对应当前需求，不能为「更完善」默认加入；简化不得砍掉并发安全、输入校验、错误处理与用户显式要求。
- 首次记录：2026-12-23
- 确认时间：2026-12-23
- 出现次数：1
## 变更记录

- 2026-12-31：用户明确禁止 `func() { ... }()` 立即执行匿名函数包裹同步逻辑，补充至 STYLE-CASE-ALL-001，更新确认时间和出现次数；保留锁范围与异常安全。
- 2026-07-13：建立全局用户风格反例库，写入库结构示例条目 STYLE-CASE-GO-001。
- 2026-07-13：经周期01捕获流程演练，用户确认后写入 active 条目 STYLE-CASE-GO-002（禁用 iota）。
- 2026-08-06：用户截图反馈确认后写入 active 条目 STYLE-CASE-GO-003（函数内禁止 var 分组声明）。
- 2026-08-21：用户截图反馈确认后写入 active 条目 STYLE-CASE-GO-004（仓储层禁止硬编码表名，引用 model 的 `TableName()`）；规则定义权威在 `backend-rules` 的数据访问与表结构约定，本库只承载写码前规避用的正反例。
- 2026-08-21：用户截图反馈确认后写入 active 条目 STYLE-CASE-GO-005（ORM 模型字段行尾禁止重抄 `comment:` tag）；规则权威在 `code-conventions-rules` 的「注释」节，本库同样只承载正反例。
- 2026-09-03：用户文字反馈确认后写入 active 条目 STYLE-CASE-ALL-001（匿名闭包尽量用具名函数替换，语气为强烈不推荐而非绝对禁用，通用/Go/JS-TS/Python）。
- 2026-09-08：用户贴 `internal/provider/buy/init.go` 正反对照并确认后写入 active 条目 STYLE-CASE-ALL-003（同构语句组内禁止插入多行块注释）；规则权威在 `code-conventions-rules` 的「注释」节，本库只承载写码前规避用的正反例，不重复定义规则。
- 2026-09-03：用户贴具体代码并确认"①+②过度抽象"后写入 active 条目 STYLE-CASE-ALL-002（禁用泛型+高阶函数+多回调的过度抽象，抽象收益<认知成本时宁可平铺直写；实例来自 loadSnapshot[V any] 通用快照工具，正例为单点调用时在业务层展开）。
- 2026-09-10（复发）：STYLE-CASE-ALL-003 同去重键二次复发（用户在 `Init()` 注册区再次贴出 4 行反事实推演链，仍判"烂注释"），更新出现次数 1→2、确认时间为 2026-09-10，新增"复发提示"字段。同步在 `code-conventions-rules` 的「注释」节对齐（该 skill 已统一承载原 comment-* 细目）。
- 2026-09-10（口径收敛，撤销折中形态）：用户澄清"就是删除就行了，我们不需要过程注释，有一个简单的目的注释就行了"。据此撤销同日早先引入的"压成一行结论 + 文档锚点"折中形态：`code-conventions-rules` 的注释硬约束改为"注释只留目的，过程一律删除，不设折中形态"，细则同步撤掉"允许一句因果说明"的例外条款。收口口径统一为：**代码注释只有"目的注释"一类合格形态，过程信息（原因、权衡、后果推演、耦合约束）一律直接删除**。
- 2026-09-12：STYLE-CASE-GO-003 同去重键二次复发（用户贴出 var 块内 rows/err/repo 声明与初始化混排并判"这种定义风格是禁止"），出现次数 1→2、确认时间更新为 2026-09-12；正例补充带初始化的逐行 var 写法（`var repo = repository.NewExchangeCoinsOrderedRepo()`），规则一句话同步覆盖"带初始化赋值的局部声明同样逐行单独声明"，新增"复发提示"注明 var 与变量名分隔以 gofmt 输出为准（单空格），用户示例中的 tab / 双空格对齐不作规则要求。规则条文无需改动：`SKILL.md`「Go 局部变量声明风格约定」与 `go-coding-rules.md` 既有 bullet 已完整覆盖。
- 2026-09-12：经用户确认新增 active 条目 STYLE-CASE-GO-006（模型字段上方禁止多行机制/决策块注释；字段语义进 `comment:` tag，运行机制、来源区分决策、未来计划等过程信息一律删除，写进模块文档或提交说明）。去重判定为新增而非复发：GO-005 管"行尾重抄 tag"、ALL-003 前提是"组内已形成行尾短注释风格"，均不覆盖"裸行组上方挂块注释"形态。规则权威在 `code-conventions-rules` 的「注释」节，本库只承载正反例。
- 2026-09-18：经用户文字反馈确认新增 active 条目 STYLE-CASE-CFG-001（配置文件项上方禁止多行过程机制与事故历史注释；只保留单行目的与控制边界说明，运行机制细节、事故由来、状态机推演与关停行为对比等过程信息一律删除，写进 `doc/` 或提交说明）。规则权威在 `code-conventions-rules` 的「注释」节（配置文件同等严格，只写目的不写过程）。
- 2026-10-05：经用户文字反馈确认新增 active 条目 STYLE-CASE-ALL-004（严禁为少改代码而打补丁破坏架构；禁止外围堆 flag 特判、新老双轨分流、套壳胶水绕道、下游吞异常兜底；正向流程遗漏在原主流程直接补齐，主干业务保持统一模型与高可读性）。
- 2026-12-17：经用户文字反馈确认新增 active 条目 STYLE-CASE-ALL-005（过度设计——重复计算、浅封装与过度命名常量；实例来自 EllipalFinance-go 预创建去重 CHG-004 至 CHG-006，简化后保留输入校验、安全边界、超时、锁与既有键格式，并以原有测试与构建验证）。
- 2026-12-17：经用户文字反馈确认新增 active 条目 STYLE-CASE-ALL-006（过度使用中间件——单进程短时限频上 Redis；实例来自 EllipalFinance-go 预创建去重 CHG-007，改为进程内互斥锁与到期表，保留原子性、5 秒窗口、命中不续期和失败占窗）。
- 2026-12-23：经用户文字反馈确认新增 active 条目 STYLE-CASE-ALL-007（方案过度设计，为完备引入代次/多版本缓存与并发机制；实例来自 EllipalFinance-go `cachetask/networks`，简化后为单份共享 `map` + `sync.RWMutex`，保留并发安全、容量上限与预热刷新，接受旧缓存窗口）。
