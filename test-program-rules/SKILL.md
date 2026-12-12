---
name: test-program-rules
description: '适用于新增或修改测试程序、模拟程序、验证脚本、夹具、守卫 / 校验器、基线清单时。边界：只负责测试程序的职责划分与辅助代码边界；测试目录落点与散落资产治理归 `test-strategy-rules` 的 test-asset-governance 条件路由，禁止为测试污染生产代码。'
---

# 测试程序规则

只在“测试程序本身应该怎么拆、怎么组织职责”这个问题上使用这个 skill。
如果当前争议是测试目录放哪里、目录散落到错误位置、测试名称怎么起或补测试文档，请统一转交 `test-strategy-rules 的 test-asset-governance 条件路由`。

**重要：本 skill 只处理真实测试代码。测试代码、mock、stub、fake、fixture 和 helper 都是活动测试资产，统一放根 `test/` 的 ASCII 源码镜像目录；每个源文件的模拟程序必须与测试程序使用同一相对源码路径镜像，只有跨源码复用的模拟能力才放 `test/shared/`。中文说明、截图、日志和报告只放 `doc/5-tests/` 的时间戳测试主文档，该目录不得承载任何可执行测试或模拟程序。**

## 活动模拟程序落点（强制）

> 测试程序、mock、stub、fake、fixture 和 helper 的落点与 `doc/5-tests/` 职责，统一遵循 `test-strategy-rules` 的 `test-asset-governance` 单一权威来源 `../test-strategy-rules/references/test-asset-governance.md`，本 skill 不重复展开。

## 测试程序职责与适用场景
- 作为测试资源管理链的第三道规则，在落点和命名稳定后统一测试程序结构。
- 统一正式测试程序、mock、stub、fake、数据构造脚本、初始化脚本和共享测试辅助代码的职责边界。
- 统一 Go 白盒/黑盒/集成测试的程序落点矩阵，避免出现“白盒例外”。
- 防止临时验证代码、一次性排障脚本和测试辅助逻辑混入生产目录。
- 防止把中文目录名带入 Go 可编译路径，破坏 `go test ./...` 或 import path。
- 提升测试程序的可读性、可维护性和可追溯性。
- 统一测试脚本的控制台日志输出，让执行过程可见、失败位置可快速定位。
- 在第三方 API 文档不完整时，提供"先脚本探测响应 -> 再结构体建模"的标准流程。
- 约定临时测试数据（fixture、生成文件）的落点路径，与 `test-strategy-rules` 的 `test-asset-lifecycle` 条件路由联动，确保收口时能被清理。

## 测试程序触发信号
- 新增或修改测试程序、mock server、stub、fake、数据构造脚本、初始化脚本、清理脚本。
- 需要决定某段验证逻辑应该进入正式测试代码、共享测试辅助代码还是一次性调试资产。
- 发现测试程序准备放到 `testing/`、`doc/5-tests/`、仓库根目录、业务目录、中文测试主文档或其他非根 `test/` 位置。
- 发现 Go 测试目录准备使用中文路径，可能直接导致工具链失败。
- 发现 Go 白盒单测诉求，准备在源码目录创建同包 `*_test.go`。
- 发现一个测试脚本同时承担环境初始化、数据构造、执行、断言、报告生成等多种职责。
- 发现测试脚本只有最终成功/失败结果，没有关键过程控制台日志，导致测试过程不可见。
- 接入第三方 API 时只有 curl 示例，缺少响应结构文档，需要先探测真实返回体。
- 新增或修改夹具、验证脚本、守卫 / 校验器、基线清单时；或发现夹具与守卫的参照物是外部事实的快照——硬编码日期当“近期”用、硬编码仓库内路径当输入、手抄一份生产数据结构副本、广域扫描未声明忽略口径、基线记录已不存在的状态。

## 测试程序前置检查
1. 先确认测试资产落点和命名已经遵循 `test-strategy-rules 的 test-asset-governance 条件路由` 与 `test-strategy-rules 的 test-asset-governance 条件路由`；若资产原本散落，还需先完成 `test-strategy-rules 的 test-asset-governance 条件路由` 的迁移。
2. 确认当前真实测试资产位于根 `test/` 的 ASCII 真实代码路径镜像目录中，而不是 `doc/5-tests/` 或中文测试主文档中。
3. 找出当前测试程序对应的真实代码路径，例如源文件是 `internal/service/history_client.go`，则测试资产默认镜像到 `test/internal/service/`。
4. 区分当前对象属于正式测试文件、mock / stub / fake、数据构造脚本、初始化脚本、清理脚本还是共享测试辅助代码，并核对其是否与被测源码使用同一镜像目录。
5. 判断当前代码是长期保留的正式测试资产，还是只用于临时定位问题的调试资产。
6. 若产生临时测试数据（fixture、生成文件、截图等），约定放在 `test/<skill>/temp/` 目录，该目录在收口时由 `test-strategy-rules` 的 `test-asset-lifecycle` 条件路由自动清理。
7. 检查脚本是否定义了最小控制台过程日志（开始、关键步骤、结束、失败点）。
8. 若第三方 API 响应结构不明确，先规划“调用脚本 + 原始响应留痕 + 结构体草模”三步。
9. 测试程序或数据构造需要连接真实环境时，按 `test-strategy-rules` 的「本地环境配置发现与连接」执行；接口级测试遵循《接口测试执行通道（强制）》。

## 测试程序执行流程
1. 默认先读 `references/program-types-and-splitting.md`，确认测试程序类型和拆分原则。
2. 再读 `../artifact-storage-rules/references/path-map.yaml`、`../artifact-storage-rules/references/naming-templates.md` 与 `../artifact-storage-rules/references/update-policy.md`，确认根 `test/` ASCII 镜像路径、时间戳测试主文档的复用边界。
3. 如果发现测试程序与生产代码、调试代码或文档职责混用，再读 `references/program-boundaries.md`。
4. 对 Go 项目必须应用白盒/黑盒/集成测试同一落点矩阵：无论类型都不得在源码目录落地 `*_test.go`；白盒诉求按 `../test-strategy-rules/references/production-test-pollution.md` 的三级替代出路降级，不得改动生产代码。
5. 如果需要判断当前拆分方式是否合理，再读 `references/program-examples.md` 对照正反例。
6. 为测试脚本补齐控制台过程日志：至少包含测试开始、关键步骤、步骤结果、测试结束；失败时打印失败步骤与错误摘要。
7. 若第三方 API 响应结构不明确，先产出探测脚本并执行，记录原始响应（必要脱敏）和响应样例来源，再回流编码阶段定义结构体。
8. 若无法通过文档或探测脚本确认响应结构，暂停并反馈用户提供响应结构说明，不进入盲写解析阶段。
9. 输出推荐的程序拆分方案、镜像路径建议、控制台日志建议、禁止保留的临时实现和最小改动建议。
10. 测试程序结构未稳定前，不进入 `test-strategy-rules 的 test-asset-governance 条件路由`、`functional-validation-rules` 和 `test-regression-rules`。

## 测试程序职责边界
- 只负责测试程序的职责划分和辅助代码边界，不负责决定测试目录落点，那属于 `test-strategy-rules 的 test-asset-governance 条件路由`；散落资产治理属于 `test-strategy-rules 的 test-asset-governance 条件路由`，Go 可编译路径约束见本 skill《Go 测试编译路径（强制）》节。
- 只负责测试程序结构，不负责测试目录和文件命名，那属于 `test-strategy-rules 的 test-asset-governance 条件路由`。
- 不负责测试文档章节和记录方式，那属于 `test-strategy-rules 的 test-asset-governance 条件路由`。
- 不负责功能是否通过验证，也不负责回归范围判定，那属于 `functional-validation-rules` 和 `test-regression-rules`。
- 如果当前代码只是为定位问题而临时加的日志、断言、探针或一次性脚本，应优先转交 Bug 域或联调域 skill。

## 测试程序暂停条件
- 当前程序既像正式测试资产，又像一次性排障脚本，保留策略不清。
- 一个脚本承担过多职责，拆分后会影响大量既有引用，但影响面尚未确认。
- 当前镜像路径无法对应到真实代码路径，导致测试资产归属不清。
- 计划把中文目录用于 Go 可编译路径，可能直接破坏自动化测试链路。
- 计划通过在源码目录新增 `*_test.go`，或通过在生产代码新增测试专用入口来满足白盒诉求。
- 第三方 API 的响应结构既无文档也无法通过探测脚本获得，继续编码将只能基于猜测写 map 解析。

## 测试程序通过标准
- 通过：正式测试程序、mock、stub、fake、数据构造脚本和辅助代码职责清晰，且都落在根 `test/` 的 ASCII 真实代码路径镜像目录中；源码专属模拟程序与测试程序保持同一镜像目录，跨源码共享模拟能力才进入 `test/shared/`；会被 Go 编译的目录保持 ASCII；Go 白盒/黑盒/集成都未在源码目录落地 `*_test.go`；生产代码未因测试新增任何函数、静态数据、字段、分支或第二构造器；（建议）测试脚本输出关键过程日志便于定位失败；第三方 API 文档缺失响应模型时，已通过探测脚本获取真实响应并形成结构化建模依据；没有把测试逻辑或可执行模拟程序混入生产目录、`doc/5-tests/` 或中文测试主文档。
- 驳回：测试程序继续散落在业务目录、仓库根目录、中文测试主文档或随意目录中；把中文引入 Go 可编译路径；通过源码目录 `*_test.go` 或生产代码测试专用入口处理白盒诉求；临时调试脚本长期滞留并伪装成正式测试资产；第三方 API 响应结构不明时直接跳过探测脚本、盲写 map 解析；或为测试目的向生产代码新增测试专用方法、测试专用数据、测试专用结构体字段。
- 通过：夹具与守卫的参照物均当场自证——时间相对当下取值或注入时钟；引用的仓库内文件动态发现，或保留显式路径但紧邻存在性前置断言；数据结构复用生产解析 / 校验入口；广域扫描的忽略口径集中一处；基线写明更新触发条件。
- 驳回：夹具把绝对日期当“近期 / 仍有效”使用；夹具引用仓库内既有文件却让存在性不受自己保证，且无前置断言；夹具、守卫或解析器手抄生产数据结构副本；守卫广域扫描的忽略口径散落在多个扫描点；基线记录的是已不存在的状态且无更新说明。

## 测试程序归档要求
- 将测试程序拆分结论记录到 `artifact-storage-rules` 约定的测试主文档中。
- 在测试主文档中写清真实测试资产所在的 ASCII 镜像路径。
- mock、stub、fake、fixture、测试脚本和 helper 都归位到根 `test/` 的 ASCII 真实代码路径镜像目录，并与被测源码保持同一相对路径；截图、日志、报告和脱敏样例等非可执行证据归档在 `doc/5-tests/` 的当前时间戳测试主文档。
- 测试主文档位置、命名模板和同一轮测试的复用策略统一遵循 `../artifact-storage-rules/references/path-map.yaml`、`../artifact-storage-rules/references/naming-templates.md` 与 `../artifact-storage-rules/references/update-policy.md`。
- 同一需求的多轮独立验证应分别创建多个 `doc/5-tests/` 时间戳测试主文档；活动测试代码继续在根 `test/` 维护，不复制为多份时间戳脚本。
- 进入最终回复前，必须联动 `artifact-delivery-gate-rules`，核对测试程序拆分结论、ASCII 镜像路径和相关资产落点是否已经真实记录到测试主文档并归位到对应目录；未落盘不得判定测试程序整理完成。

## 测试程序参考文件
- 默认先读 `references/program-types-and-splitting.md`。
- 在定位根 `test/` 镜像、时间戳测试主文档或判断是否继续沿用同一份测试主文档时，先读 `../artifact-storage-rules/references/path-map.yaml`、`../artifact-storage-rules/references/naming-templates.md` 与 `../artifact-storage-rules/references/update-policy.md`。
- 只有在职责边界混淆时，再读 `references/program-boundaries.md`。
- 只有在需要正反例时，再读 `references/program-examples.md`。
- 当争议涉及运行时 Mock（本地开发替代不可用上游）的落点、命名或构建标签装配时，读 `references/runtime-mock-pattern.md`，并按 `references/mock-factory-pattern.md` 的 DI 工厂与 `-tags mock` 装配方案落地。
- 新增或修改夹具、验证脚本、守卫 / 校验器、基线清单时，读 `references/fixture-and-guard-robustness.md`，按时间 / 路径 / 结构 / 范围 / 基线五类硬约束自检参照物是否会长歪。
- 测试资产落在 Go 仓库、需要判断测试文件能否放源码目录或路径是否进入 `go test ./...` 编译链路时，读 `references/go-test-compile-path.md`。
- 编写写接口测试脚本、需要确认最小过程日志清单与脱敏格式时，读 `references/interface-test-logging.md`。

## Go 测试编译路径（强制）

> 触发条件：测试资产落在 Go 仓库、需要判断测试文件能否放源码目录或路径是否进入 `go test ./...` 编译链路时，按本节结论执行。

- Go 源码目录绝对不允许出现 `*_test.go`。
- 会被 Go 编译链路扫描的测试目录路径必须保持 ASCII，禁止中文进入 `go test ./...` 或 import path。
- 白盒同包诉求不得靠改生产代码换取可测性，按三级替代出路降级后再把资产放回根 `test/` 的 ASCII 镜像路径。

本节细则（违规处置、与 test-strategy-rules 的条件路由、通过/驳回判据）见 references/go-test-compile-path.md，按需读取。

## 写接口测试脚本的过程日志约定（默认放行项，计划冻结可升级硬判）

> 触发条件：编写 createTransaction、createOrder、cancelOrder、refund 等写接口测试脚本时，按本节确认过程日志是否齐全。

- 写接口测试脚本默认必须输出最小控制台过程日志：开始、样本来源、每样本执行前、每样本执行后、门禁汇总、结束、失败点。
- 每条日志带 ISO 毫秒时间戳；userId、token、手机号、身份证号、银行卡号、地址、订单号必须脱敏；错误原文截断到 80 字符。
- 缺过程日志默认必须补齐后才进入正式测试；实施计划冻结为硬判时升级为硬阻断。
- `UNEXPECTED_FAIL` 样本必须输出可重放信息（脱敏请求参数、目标 URL、接口标识、调用时间）。

本节细则（7 项日志清单全文、格式要求、与既有控制台日志的关系、回放要求）见 references/interface-test-logging.md，按需读取。
