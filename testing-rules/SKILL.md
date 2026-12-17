---
name: testing-rules
description: '【适用】测试程序编写、功能验证、回归验证、接口事实基线与手工测试用例交付的统一规则入口：真实运行才算验证过、夹具不依赖漂移快照、测试不污染生产代码。【边界】只负责测试侧判据与落点：测试代码放根 test/ 的 ASCII 源码镜像、证据与用例表放 doc/5-tests/、长期接口基线放 doc/5-tests/基线/；测试优先级大盘与污染扫描脚本归 test-strategy-rules，真实请求执行通道归 apifox。【不负责】不负责业务实现、需求边界与上线放行结论，也不负责代跑 apifox 或 TAPD 导入。【触发】新增或修改测试程序、夹具、守卫、基线清单，需要验证功能或回归，或在无 C 工具链环境下验证 cgo 插件、交付手工测试用例表时使用。'
---

# 测试规则（验证 / 回归 / 基线 / 用例交付）

测试侧唯一入口。测试优先级大盘、测试资产治理与污染扫描归 `test-strategy-rules`，本 skill 只保留执行时真正会踩到的判据。

## 真实运行才算验证过

- 功能验证默认走真实运行：接口用 apifox 真实请求（environment 指向 localhost），页面用浏览器真实交互，移动端用目标平台模拟器，导出与提交类入口从真实入口触发一次；仅 build、lint、静态搜索、读代码或审查结论不能作为「功能已验证通过」的证据。
- 环境、授权、样本不足时结论标「未完成真实验证 / 待人工验证」，并写原因、人工验证步骤与已做的静态检查；不得包装成可用。
- 每个验证项标 `真实运行验证` / `仅静态验证` / `未验证`；`limited` 与 `not_applicable` 要写明未覆盖项。纯后端改动三条件同时成立才可记 `not_applicable`：不影响前端可见行为、不涉及前端调用的接口，并附检索依据。

## 测试资产落点

- 测试代码、mock、stub、fake、fixture、helper 一律放根 `test/` 的 ASCII 源码镜像目录（源文件 `internal/service/x.go` → `test/internal/service/`）；跨源码复用的模拟能力放 `test/shared/`。
- `doc/5-tests/` 只放中文测试主文档与不可执行的证据（截图、日志、报告、脱敏样例），不得承载任何可执行测试或模拟程序。
- Go 源码目录不允许出现 `*_test.go`；进入 `go test ./...` 或 import path 的路径必须 ASCII；临时数据放 `test/<skill>/temp/`，收口时清理并回读确认。
- 白盒同包诉求不得靠改生产代码换可测性，按「黑盒验证 → local 真实端到端 → 记待补测风险」三级降级。

## 不污染生产代码

- 禁止为测试向生产代码新增仅测试调用的函数、静态数据、结构体字段或仅测试可达分支。
- 判据是引用面：生产目录符号若非定义引用全部来自 `test/` 且生产引用为 0，即判污染；污染时测试结论无效。
- 改动生产代码或提交前跑 `python test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only`；生产重构只能以生产价值立项，理由需独立成立，为便于测试而改生产代码一律不收。

## 夹具与守卫稳健性

- 夹具与守卫只依赖当场推导的事实：时间相对当下取值或注入时钟；引用仓库内文件要动态发现或紧邻存在性断言；数据结构复用生产解析入口，不手抄副本；广域扫描忽略口径集中一处；基线写明更新触发条件；绝对日期不得当「近期 / 仍有效」用，基线不得记录已不存在的状态。
- 修正同类写法要全仓扫一遍，不只修报错的那一处。

## 回归与修复型验证

- 回归只回答「这次改动有没有把旧能力带坏」，当前需求本身是否做对归功能验证；修复型回归先写修复前失败测试，再重跑原始场景确认通过。
- 接口回归在 apifox 用 `test-suite` / `test-case run` 执行，用例落「AI 团队」对应项目；本地 `go test` / `pytest` 只跑代码级回归。
- 回归范围未稳定前不宣告可交付；未覆盖项与遗留风险写进测试主文档。
- 本次未提交改动中因方案调整被废弃的行为，其专属测试用例一并删除；仍有回归价值的断言与覆盖幸存契约的用例不得删除，也不得为让测试通过而删用例。判据归 `code-conventions-rules`。

## 写接口测试脚本日志

- 最小过程日志：开始、样本来源、每样本执行前、每样本执行后、门禁汇总、结束、失败点；日志带 ISO 毫秒时间戳，userId、token、手机号、身份证号、银行卡号、地址、订单号必须脱敏，错误原文截断到 80 字符，`UNEXPECTED_FAIL` 要输出可重放信息（脱敏参数、URL、接口标识、调用时间）。
- 写接口样本按四级矩阵取（历史成功 / 历史失败生命周期 / 历史在途 / 当前可用），`UNEXPECTED_FAIL=0`；读接口至少 2 个场景并补异常路径。

## cgo 插件隔离验证（无 C 工具链）

- `CGO_ENABLED=0` 下 `go vet` / `go test` 报 `undefined: xxx` 或 `IgnoredGoFiles` 时，复制非 cgo 源文件到仓库内 `.test-tmp/<name>/` 隔离目录，写 `shim.go` 补最小符号后 `go test -v ./...`，用完删除（cpa-plugin 仓库有一键脚本 `scripts/cgo-shim-build.py`）；用哨兵测试（临时必失败用例）确认新测试真的进入编译集，`go test -race` 在无 C 编译器时不可用，`gofmt -e` 可做纯语法校验，真实 cgo 构建留给 CI。

## 接口事实基线（doc/5-tests/基线/）

- 长期资产库落 `doc/5-tests/基线/`：`interface-inventory.yaml`、`dependency-graph.yaml`、`parameter-sources.yaml`、`reusable-params.yaml`、`scenario-catalog.yaml`、`script-adapter.yaml`、`execution-history.yaml`、`README.md`；`swag/.swag-manifest.yaml` 与 `interface-inventory.yaml` 是双索引，任一缺失或接口集合不一致时先从当前代码双刷新再测，接口新增、删除、路径、方法、鉴权或结构漂移要先回写基线。
- 可复用参数状态只允许 `candidate` / `reusable` / `stale` / `invalid` / `quarantined` / `retired`；接口漂移后受影响项先标 `stale`；基线资产不得保存明文 token、密码、手机号、身份证号、银行卡号、密钥或非 local 连接信息。本 skill 只维护接口事实，不负责执行测试、判定响应或放行结论。

## 手工测试用例交付

- 读者是没看过代码的同事：写「打开哪个页面、点哪里、看到什么」，不写函数名、字段名、枚举、返回值、文件行号与实现层词汇。
- 默认 6 列固定顺序：`用例标题`（`模块-场景`）、`等级`（P0/P1/P2）、`前置条件`、`步骤描述类型`（固定 `步骤`）、`步骤描述`、`预期结果`；编号用 `1、`，多行同格真实换行。
- 能跑 Python 时输出 `.xlsx`（表头加粗、冻结首行、三列自动换行、`测试用例` + `统计` 两表），否则降级 UTF-8 CSV 并说明。
- 交付前自检 `python testing-rules/scripts/check_testcase_echo.py <文件> --contract default`；ERROR 必须改写，WARN 逐条说明。
- 用例表目标可自动定位：`--latest` 取 `doc/5-tests` 内最新一份用例表，`--staged` 取暂存区内唯一一份，与位置参数互斥、缺省仍要求显式指定；零候选输出 `SKIP` 且退出码 0，来源非法或多候选失败关闭（退出码 2）。详见 `git-collaboration-rules/references/target-auto-location.md`。
- 只能改代码或数据库才能触发的分支不入表，单列「建议单测覆盖」清单；用例表交付不等于已验证通过。
