---
schema_version: 1
template_version: 1
doc_id: "IMP-CYCLE-20261216-01"
doc_type: implementation_cycle
source_ids: ["SRC-MSP-EXCHANGE-001", "REQ-MSP-EXCHANGE-001", "AC-01", "AC-02", "AC-03", "AC-04", "AC-05", "AC-06", "CYCLE-01"]
status: "confirmed"
version: "v1.0"
current_slice: "CYCLE-01"
updated_at: "2026-12-16 14:02:46"
complexity: "L2"
baseline_commit: "847b3174ac6f23855d5b7b3cfa32ced150ce3df7"
reader_level: "business_general"
writing_style: "plain_chinese"
appendix_policy: "preserve_existing_or_one_terminal_appendix"
style_regression: "required_after_tests"
---

# MeterSphere exchange 测试计划低通过率归因与复验实施计划

结论：本轮以平台现查数据为基线，把 14 条连接超时失败用例、9 条未达只读 B 层接口、30 条写候选边界和全局调试开关状态整理为可直接开工的取证与复验计划，当前不执行任何写接口；影响：测试计划通过率 72.55% 的归因从猜测转为可证伪的假设裁决，并明确执行节点侧网络证据缺口；范围：测试计划 1783560125434126336 的 51 条用例归因、9 条只读接口复验路径、30 条写候选只配置不执行边界和 100032 开关状态核实；非范围：不改平台配置、不执行写请求、不改通过阈值或删改失败用例、不修改外部项目代码；变化：把来源验收记录的状态差异、当前报告差异与降级缺口写入实施周期；完成标准：三个机器门禁全部退出码为零，计划逐条覆盖 14 条失败、9 条只读未达、30 条写候选与 100032 边界；术语说明：连接超时指平台执行节点向上游建立连接时在超时阈值内未完成握手，只读 B 层指接口在平台内执行并取得成功报告；验证状态：平台统计、用例与报告已在本轮平台现查取证，节点侧探针受通道限制保持受限。

## 当前周期目标

| 项目 | 内容 |
| --- | --- |
| 周期定位 | `CYCLE-01`，第一期，对应需求 `REQ-MSP-EXCHANGE-001` 与来源对象 `SRC-MSP-EXCHANGE-001` |
| 只做这一件事 | 把测试计划 `1783560125434126336` 的低通过率归因、9 条只读未达接口、30 条写候选边界与 `100032` 状态不确定性落成可直接执行的取证与复验计划 |
| 来源主文档 | 同目录 `2026-12-15_110257_MeterSphere_exchange接口执行验收.md`（仓库路径 `doc/3-实施/2026-12-15_110257_MeterSphere_exchange接口执行验收.md`） |
| 交付物 | 本计划文档、风格回归记录 `doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md`、`PROJECT_CURRENT.md` 顶部交接段 |
| 本周期不做 | 不新增或修改生产代码、不改仓库规则与脚本、不提交或推送 Git、不改平台测试计划与环境、不改通过阈值、不删失败用例、不放宽断言、不改 `EXT-001` |
| 写操作红线 | 不执行任何写接口；30 条写候选保持只配置不执行；不执行 `100032` 翻转或恢复；不执行 `100022`、`100029`、`100030`、`100021` 的恢复动作 |

## 图片资产决策与边界

- 图片资产决策：N/A（原因：本周期交付物为实施计划与闭环记录，流程、假设裁决与证据关系用 Mermaid 和表格即可表达，无截图、UI 原型、视觉对比或真实产物图片需求；证据：本计划含 2 张 Mermaid 图与 12 张以上 Markdown 表，覆盖任务依赖、假设裁决、证据矩阵与追踪关系）。
- Mermaid 边界：任务依赖、假设裁决流程与复验时序仍用 Mermaid 表达，图片不替代流程图或门禁图。
- 生成与引用：本周期不生成图片，不引用任何 Markdown 图片；如后续确需图片，按 delivery-rules 图片策略使用 `doc/data/images/` 相对路径并登记 `IMG-*`。

## 进入条件与收口条件

| 类型 | 条件 | 证据或命令 | 状态 |
| --- | --- | --- | --- |
| 进入 | 来源验收文档存在且可读，主仓库基线提交等于 `847b3174ac6f23855d5b7b3cfa32ced150ce3df7` | `git rev-parse HEAD`；`ls doc/3-实施/2026-12-15_110257_MeterSphere_exchange接口执行验收.md` | 满足 |
| 进入 | 平台只读统计、计划用例分页与报告回读成功，51 条用例与 14 条失败集合稳定 | `POST /test-plan/statistics`；`POST /test-plan/api/case/page`；`GET /test-plan/api/case/report/get/{reportId}` | 满足 |
| 进入 | 写操作红线已冻结：不发起 30 条写候选、不翻转 `100032`、不改平台配置 | 本文档写操作红线条款 | 满足 |
| 收口 | `TASK-01` 至 `TASK-05` 全部完成或在 `GAP-*` 处明确停止并交接，所有证据回写本计划 | 周期追踪矩阵与 `EVD-TASK-01` 至 `EVD-TASK-05` | 执行期验证 |
| 收口 | 真实测试与 6-review 风格回归记录闭环，G8 三个文档闸门退出码均为 0 | `TEST-07`、`TEST-08` 与风格回归记录 | 执行期验证 |
| 收口 | 临时脚本、浏览器标签组与后台任务清理完毕并回读确认 | `TEST-08` 清理清单与回读命令 | 执行期验证 |

图形目的：展示本周期从进入条件到单任务闭环再到收口或停止的门禁；关联 ID：`CYCLE-01`、`TASK-01`、`AC-01`、`FEAS-01`。

```mermaid
flowchart TD
  A["进入条件：来源文档与平台基线已冻结"] --> B["TASK-01：平台基线回读与差异登记"]
  B --> C["TASK-02：14 条失败用例假设裁决"]
  C --> D["TASK-03：9 条只读未达取证"]
  D --> E["TASK-04：30 条写候选与 100032 边界"]
  E --> G["TASK-05：受限复验与证据回写"]
  G --> F{"AC-01 至 AC-06 全部通过"}
  F -->|是| H["周期收口：真实测试与 6-review 通过"]
  F -->|否| I["记录 GAP 并停止，禁止扩大执行范围"]
```

## 当前代码/文档基线

### 仓库与文档基线

| 基线项 | 值 | 验证方式 |
| --- | --- | --- |
| 主仓库路径 | `G:/home/luode/luode-skills` | 只读 `git rev-parse` |
| 主仓库分支与基线 | `main`，`847b3174ac6f23855d5b7b3cfa32ced150ce3df7` | `git rev-parse --abbrev-ref HEAD`；`git rev-parse HEAD` |
| 来源文档 | 同目录 `2026-12-15_110257_MeterSphere_exchange接口执行验收.md`，633 行，86111 字节，UTF-8 无 BOM，LF | 本轮只读回读 |
| 新计划文档 | `doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md` | 本文档 |
| 风格回归记录 | `doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md` | 新建并过 `style_regression` 校验 |
| 外部只读项目 | `EXT-001`，`G:/home/luode/EllipalFinance-go`，分支 `dev`，提交 `303889b6b212e0a773cdfea975b98d56d0aac107` | 只读 `git rev-parse` 与源码检索 |
| 工作树其他改动 | 主仓库存在其他会话未提交改动与未跟踪来源文档；本周期不整理、不回退、不提交 | `git status --short` |

### 平台现查基线（2026-12-16）

| 项目 | 现查值 |
| --- | --- |
| 平台与项目 | `https://192.168.2.18:19446`；`orgId=1774829281554931712`；exchange 项目 `1776279657651150848`；测试计划 `1783560125434126336`（界面显示 ID `100001`） |
| 计划统计 | `status=COMPLETED`、`passThreshold=100.00`、`passRate=72.55`、`executeRate=100.00`、`successCount=37`、`errorCount=14`、`fakeErrorCount=0`、`blockCount=0`、`pendingCount=0`、`caseTotal=51`、`apiCaseCount=51`、`pass=false` |
| 测试点 | 一级分类节点 `1783560125434126339`；测试点「上游接口（local）」`1784895344867155969` 31 条（17 成功、14 失败），环境 `1776321782690390016`；测试点「平台内部接口」`1784895344867155968` 20 条全部成功，环境 `1776315082541408256` |
| 计划节点配置 | 三个节点 `executeMethod=SERIAL`、`retryOnFail=false`、`retryTimes=0`、`retryInterval=0`、`stopOnFail=false`；根节点 `root` 为 `PARALLEL` |
| 资源池 | `100001100001` 默认资源池，节点 `task-runner:8000` |
| 环境事实 | 上游测试点环境「服务商上游目录（local）」无 host 覆盖（来源文档 §1.2：`httpConfig` 为空数组、`hostConfig` 的 enable 与 hosts 均为空）；内部测试点环境「测试环境」host 覆盖 `https://wallettest.ellipal.com`（`pathMatchRule=CONTAINS`）；本轮 14 条失败报告 `environmentName` 为「服务商上游目录（local）」 |
| 环境回读缺口 | 本轮调用 `GET /test/environment/list/1776279657651150848`、`GET /api/test/env-list`、`GET /api/test/environment/get/1776321782690390016` 均返回 500，UI 环境路由 not found；环境证据以来源文档 §1.2 与本轮报告字段交叉印证，登记 `GAP-ENV-REREAD-01` |
| 51 条配置比对 | 49/51 用例 request 与接口定义 request 逐字段一致；仅 2 条成功用例存在差异（`100051001` 与 `100001001` 均有 1 个前置 SCRIPT 且定义侧无；`100051001` 的 name、children、body 空子结构字段存在与否不同；`100001001` 的 walletAddress 用例侧为 `0x1111...1111`、定义侧为 `0xdac17...`） |
| 14 条失败配置 | 14/14 用例与定义 request 逐字段一致；`authType=NONE`、`customizeRequest=false`、`customizeRequestEnvEnable=false`、`enable=true`；`connectTimeout=60000`、`responseTimeout=60000`、`followRedirects=true`、`autoRedirects=false`；children 仅 1 个且 `preProcessorConfig/postProcessorConfig/assertionConfig` 的 processors 与 assertions 均为空数组、`enableGlobal=true`；无业务断言与前后置脚本 |
| 14 条失败报告 | 全部 `status=ERROR`、`execStatus=COMPLETED`、`successCount=0`、`errorCount=1`、`poolName` 为默认资源池、`children[0].code` 为 `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException`、响应体 2639 至 2661 字节为连接器错误页；`api-v2.swaps.xyz` 与 `1click.chaindefuser.com` 为 240 秒档，`api.y-not.io` 与 `api.n.exchange` 为 360 秒档 |
| 来源与现查差异 | 来源文档计划 `status=UNDERWAY`，本轮现查 `COMPLETED`；9 条失败用例报告 ID 与来源不同；成功样本 `100099001` 与 `100051001` 的当前报告 ID、耗时、响应大小与来源不同；完整差异表见「当前周期验证矩阵」 |

### 依赖与本地环境入口

- 平台只读入口：优先使用 `backend-rules/scripts/metersphere_client.py --profile exchange`（OpenAPI 分页 6 页共 115 条，已本样自检 8 项通过）；同源内部 REST 使用平台浏览器会话只读调用，禁止输出会话令牌与请求头原值。
- 本地只读网络探针：`python -X utf8 G:/tmp/msp_probe_20261216.py`（临时脚本，收口前删除，脚本全文登记在测试主文档追踪附录可复跑重建；只对 9 个域名执行 DNS、TCP、TLS、TTFB 四段探测，不携带业务凭据）。
- 数据库只读入口：仅允许使用 `G:/home/luode/EllipalFinance-go/config/yaml/config.local.yaml` 中 `mysqlConfig` 指向的连接（来源文档记录 host `192.168.2.69:3306`、库 `ellpal_dev`）；只读查询、单次限量、控频，不写库、不回显凭据。
- 凭据引用：平台会话、合作方密钥、Changelly 密钥等一律写 `<见 60-Secrets/...>`，按 knowledge-flow 凭据路由先查 `60-Secrets/_SECRETS_INDEX.md` 再读取，不在日志、文档、回复中输出原值。
- 基线不一致停止规则：发现符号不存在、分支或提交漂移、平台统计与 51 条集合不一致、环境 ID 不可回读，立即停止并回写 `GAP-*`，不得猜测替代落点。

## 跨会话执行入口与外部项目代码引用

- 新会话接手第一步：读取 `AGENTS.md`、`PROJECT_CURRENT.md` 顶部交接段与本计划，再只读核对主仓库 `HEAD`、来源文档存在性与平台统计；不得依赖上一会话的浏览器标签、临时文件或思考过程。
- 独立执行约定：所有任务按本计划的文件落点、验证命令、停止条件与回写位置执行；未在本计划写明的平台配置修改、写接口调用、恢复动作与 Git 写操作一律不做。
- 外部项目代码引用：`EXT-001` 只读引用 `EllipalFinance-go` 以核对路由、鉴权与开关实现；读取不构成修改授权，不复制生产代码，不写入外部项目。

| 引用 ID | 外部项目名称与地址 | 版本/提交 | 文件/符号 | 引用用途 | 许可证/复制边界 | 可达性检查与失败停止条件 | 回指 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `EXT-001` | EllipalFinance-go，`G:/home/luode/EllipalFinance-go` | 分支 `dev`，提交 `303889b6b212e0a773cdfea975b98d56d0aac107` | `middleware/authentication.go` 的 `partnerAuth`（第 99 行）与 `md5Signature`（第 145 行）；`middleware/auth.go` 的 `Authenticate`（第 64 行） | 核对伙伴 MD5 与内部 HMAC 鉴权头规则 | 只读参考，不复制、不修改 | `git rev-parse` 与文件符号检索；路径、提交或符号任一变化即停止并登记 `GAP-EXT-001` | `TASK-03`、`TEST-05`、`EVD-EXT-001` |
| `EXT-001` | EllipalFinance-go，`G:/home/luode/EllipalFinance-go` | 同上 | `utils/authSign/sign.go` 的 `Sign`（第 47 行）；`internal/router/v1/admin.go` 第 20、32、68、71、74 行；`internal/router/v1/exchange.go` 第 26、53 行；`internal/router/v1/debug.go` 第 39 行 | 核对内部 HMAC-SHA256 签名输入为 RequestURI 与 body、路由与鉴权组归属 | 只读参考，不复制、不修改 | 同上；路由缺失即按客观阻断处理 | `TASK-03`、`TASK-04`、`TEST-05`、`EVD-EXT-001` |
| `EXT-001` | EllipalFinance-go，`G:/home/luode/EllipalFinance-go` | 同上 | `internal/router/v2/open.go` 第 55 行 `/swap/v2/history` 挂 `PARTNERAUTH`；`internal/provider/changelly/util.go` 第 28 行 `Sign`；`internal/controller/v1/debug.go` 第 262 至 263 行 `EnableDebug`；`utils/log/zapWrapper.go` 第 42 行 `EnableDebug = false`；`internal/controller/v1/reportMsg.go` 与 `internal/router/v1/exchange.go` 第 53 行 `/reportMsg` | 核对 `100074`、`100083`、`100032`、`100056` 修复落点与开关状态不确定性 | 只读参考，不复制、不修改 | 同上；符号缺失即停止并登记 GAP | `TASK-03`、`TASK-04`、`TEST-05`、`TEST-06`、`EVD-EXT-001` |
| `EXT-001` | EllipalFinance-go，`G:/home/luode/EllipalFinance-go` | 同上 | `internal/router/v1/reportMsg.go` 不存在，报告路由实际位于 `internal/router/v1/exchange.go` 第 53 行；`getBlacklist`、`setBlacklistEnabled`、`push/tasks` 在 `internal/router` 检索无命中 | 纠正来源文档路径差异并核对 404 路由未注册 | 只读参考，不复制、不修改 | 符号检索结果不一致即停止并登记 `GAP-EXT-REPORTROUTE-01` | `TASK-03`、`TASK-04`、`EVD-EXT-001` |

## 周期内最小任务执行顺序

| 顺序 | 任务 ID | 唯一目标 | 前置依赖 | 允许文件 | 禁止触碰区 | 状态 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `TASK-01` | 冻结平台现查基线并登记来源差异 | 来源文档与平台只读通道可用 | 本计划文档；`G:/tmp/msp_probe_20261216.py`（临时只读脚本） | 生产代码、平台写接口与配置、`EXT-001`、Git 历史、其他会话改动 | 完成 |
| 2 | `TASK-02` | 完成 14 条失败用例四类互斥假设逐条裁决并产出节点探针请求单 | `TASK-01` 完成；平台报告与配置回读可用 | 本计划文档；`G:/tmp/msp_probe_20261216.py` | 节点登录、写接口、阈值与断言、失败用例删除 | 受限完成（缺 `GAP-NODE-PROBE-01` 节点侧证据，停在 H4 主假设与 H1 互斥分支） |
| 3 | `TASK-03` | 完成 9 条未达只读 B 层逐条取证与修复落点确认 | `TASK-01` 完成；`EXT-001` 只读可用 | 本计划文档；`G:/tmp/msp_probe_20261216.py` | `EXT-001` 写入、平台定义写入、写候选调用 | 完成 |
| 4 | `TASK-04` | 收口 30 条写候选只配置不执行边界与 `100032` 状态不确定性 | `TASK-01` 完成 | 本计划文档 | 全部 30 条写候选调用、`100032` 翻转与恢复动作 | 完成 |
| 5 | `TASK-05` | 在节点证据齐备后执行受限复验、回写证据与跨会话交接 | `TASK-02`、`TASK-03`、`TASK-04` 完成；节点侧证据已回传或获用户明确授权 | 本计划文档、`PROJECT_CURRENT.md`、风格回归记录、`doc/5-tests` 测试主文档 | 写接口、平台配置未经授权的改动、Git 写操作 | 受限完成（节点侧复验未执行，其余闸门、交接与清理全部落地） |

## 文件与符号操作契约

| 任务 | 文件路径 | 符号/区段 | 操作 | 修改前职责 | 修改后职责 | 调用方影响 | 兼容要求 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `TASK-01` | `doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md` | 「当前周期验证矩阵」的基线、差异与证据区段 | 修改（仅追加本轮只读证据） | 计划模板与初版基线 | 固化平台现查值、差异表与报告 ID 快照 | 仅供后续任务读取 | 保留原有标题层级、顺序与不触碰其他段落；UTF-8 无 BOM、LF |
| `TASK-02` | 同计划文档 | 「当前周期验证矩阵」的 14 条假设矩阵与「周期可行性假设与探针」 | 修改（回填裁决与节点请求单） | 四类假设判据初版 | 逐条记录裁决状态、节点探针结果与复验门槛 | 产出 `TASK-05` 复验输入 | 不写入未取证结论；不把本机探针当节点证据 |
| `TASK-03` | 同计划文档 | 「当前周期验证矩阵」的 9 条只读未达矩阵 | 修改（回填逐条取证结果） | 9 条失败类别与修复落点初版 | 记录每条判据验证结果、复验门槛与阻塞项 | 产出修复落点与凭据需求清单 | 不写凭据原值；不改 `EXT-001` |
| `TASK-04` | 同计划文档 | 「当前周期验证矩阵」的 30 条写候选清单与 `100032` 边界、`GAP-100032-STATE-01` | 修改（核对清单与状态登记） | 写候选清单与边界条款 | 确认 30 条计数、分组与零执行检查结果 | 产出写边界审计结论 | 30 条写候选任何路径不得被调用 |
| `TASK-05` | 同计划文档、`PROJECT_CURRENT.md`、风格回归记录、`doc/5-tests/2026-12-16_151500_MeterSphere-exchange低通过率复验测试记录.md` | 证据台账、追踪矩阵、顶部交接段、6-review 结论、测试主文档 | 修改（追加复验证据与交接）并新建测试主文档 | 任务执行前状态 | 固化复验结果、停止原因与下一步 | 跨会话接手人据此继续 | `PROJECT_CURRENT.md` 保持 CRLF，其他新增文档 UTF-8 无 BOM、LF |

不触碰的文件/符号契约：本周期不修改任何生产代码、规则脚本、`skill` 文档与测试夹具；不修改 `G:/home/luode/EllipalFinance-go` 任何文件；不修改平台接口定义、测试计划、环境、阈值、断言与用例；不执行任何 Git 写历史动作。

## 最小任务闭环

每个任务只承载一个唯一目标，按“先只读取证、再交付结论、最后回读验证”的顺序闭环。任务之间共享同一份计划文档时必须串行编辑，不得并行改写同一区段；任何任务都不得越过写操作红线。下表把任务、真实测试、证据编号和停止动作一一绑定。

| 任务 ID | 唯一目标 | 最小动作 | 真实测试映射 | 证据 ID | 闭环通过条件 | 不通过时停止动作 |
| --- | --- | --- | --- | --- | --- | --- |
| `TASK-01` | 冻结平台现查基线并登记来源差异 | 用平台只读 REST 回读统计、51 条用例、报告与定义；对照来源文档列差异表；回读资源池与环境 | `TEST-01`、`TEST-03` | `EVIDENCE-01` | 统计字段、51 条计数、14 条失败报告 ID 与 11 条差异记录全部落表，且敏感头只写名称与长度 | 任一接口返回失败或计数不等于 51，停止并登记 `GAP-SOURCE-DRIFT-01` 或 `GAP-ENV-REREAD-01` |
| `TASK-02` | 完成 14 条失败用例四类互斥假设逐条裁决并产出节点探针请求单 | 逐条核对报告耗时、响应大小、头名称长度、用例与定义一致性；按 H1 至 H4 写可证伪判据；列出节点四段探针步骤 | `TEST-02`、`TEST-03` | `EVIDENCE-02`、`EVIDENCE-05` | 14 条全部有四类判据、取证步骤、修复落点与复验门槛；本机代理结果不写成节点证据 | 节点通道未获授权时保持 `GAP-NODE-PROBE-01`，不扩大登录、不发起写接口 |
| `TASK-03` | 完成 9 条未达只读 B 层接口逐条取证与修复落点确认 | 逐条登记历史阻断、方法路径、body 键、头名称长度、签名或路由规则；对照 `EXT-001` 只读源码确认落点 | `TEST-04` | `EVIDENCE-03` | 9 条全部有唯一主假设、四类互斥判据、修复落点与复验门槛；凭据只写指代 | `EXT-001` 提交漂移或符号缺失时停止，登记 `GAP-EXT-001` |
| `TASK-04` | 收口 30 条写候选只配置不执行边界与 `100032` 状态不确定性 | 核对 30 条 num、defId、方法与路径；核对 20 触达、9 成功、11 拦下、10 未发起；登记 `100032` 翻转事实与只读确认路径 | `TEST-04`、`TEST-06` | `EVIDENCE-04` | 30 条计数闭合且每条处置为禁止调用；`100032` 不翻转，登记 `GAP-100032-STATE-01` | 发现任一写候选被调用、或需要恢复动作，立即停止并交由用户授权 |
| `TASK-05` | 在节点证据齐备后执行受限复验、回写证据与跨会话交接 | 运行 G8 文档闸门与标点校验；创建 6-review 记录；更新交接段；清理临时脚本、浏览器组与后台任务；按 `knowledge-flow` 沉淀跨项目方法论 | `TEST-05`、`TEST-06`、`TEST-07`、`TEST-08`、`TEST-09` | `EVIDENCE-05`、`EVIDENCE-06`、`EVIDENCE-07` | 三个文档闸门退出码为 0，风格记录唯一 `STYLE: PASS`，交接保留 CRLF，清理回读无残留 | 任一闸门失败、行尾漂移或清理不彻底，停止收口并修复后重跑 |

## 当前周期验证矩阵

验证矩阵以本轮平台只读 REST 现查为唯一事实源，来源文档只作差异对照。每个验证点按事实、判据、复验门槛登记，验证步骤均可复跑。平台现查时间范围为 2026-12-16；统计、计划用例分页、脑图、定义详情、API 用例详情与计划用例报告均通过同源只读通道取得。请求头与 query 参数中的凭据、会话与密钥一律只登记名称和长度，不登记原值。

### 验收条件与完成标准

| 验收 ID | 完成标准 | 验证方式与断言 | 关联任务与测试 | 证据 ID |
| --- | --- | --- | --- | --- |
| `AC-01` | 平台统计、51 条用例、成功 37 条、失败 14 条、通过率 72.55% 与来源差异全部落表 | 运行 `TEST-01` 与 `TEST-03`，断言 `status=COMPLETED`、`caseTotal=51`、`successCount=37`、`errorCount=14`、`passRate=72.55`、9 条失败报告 ID 与 2 条成功样本差异有记录 | `TASK-01`、`TEST-01`、`TEST-03` | `EVIDENCE-01` |
| `AC-02` | 14 条连接超时失败逐条有四类互斥假设、取证步骤、修复落点与复验门槛 | 检查 14 行裁决表无缺项；断言本机 9 域 L1 探针未被写成节点证据；断言每条均写明 H4 主假设与 H1 反向分支的互斥判据 | `TASK-02`、`TEST-02`、`TEST-03` | `EVIDENCE-02`、`EVIDENCE-05` |
| `AC-03` | 9 条未达只读 B 层接口逐条有四类互斥判据、取证步骤、修复落点与复验门槛 | 检查 9 行矩阵无缺项；断言每条区分 A 层、只读 B 层与 C 层，C 层直连不计入 B 层；断言签名、路由和样本落点可定位到文件行或平台定义 | `TASK-03`、`TEST-04` | `EVIDENCE-03` |
| `AC-04` | 30 条写候选清单完整、计数闭合、全部只配置不执行，`100032` 状态不确定性已登记 | 运行 `TEST-04` 与 `TEST-06`；断言 30 行计数为 20 触达、9 成功、11 拦下、10 未发起；断言 `100032` 无翻转动作、无恢复动作 | `TASK-04`、`TEST-04`、`TEST-06` | `EVIDENCE-04` |
| `AC-05` | 真实测试可复跑，证据包含执行环境 ID、请求目标、HTTP 状态、耗时、响应大小与报告 ID | 运行 `TEST-01`、`TEST-02`、`TEST-03`、`TEST-04`；断言每条证据的退出码或报告字段与预期一致；断言敏感头只写名称与长度 | `TASK-05`、`TEST-01`、`TEST-02`、`TEST-03`、`TEST-04` | `EVIDENCE-05` |
| `AC-06` | 文档闸门、风格回归、交接更新与清理回读全部通过 | 运行 `TEST-05`、`TEST-06`、`TEST-07`、`TEST-08`、`TEST-09`；断言三条闸门命令退出码为 0、风格记录仅一处 `STYLE: PASS`、交接文件保持 CRLF、临时文件与浏览器组无残留、知识库沉淀无新增违规与死链 | `TASK-05`、`TEST-05`、`TEST-06`、`TEST-07`、`TEST-08`、`TEST-09` | `EVIDENCE-06`、`EVIDENCE-07` |

### 本轮执行实测证据（2026-12-16 复验轮）

本节登记复验轮在本计划内真实执行的只读取证结果，是本轮 AC 核对表的唯一证据来源。所有数字均取自本轮同源只读 REST 现查返回，不引用来源文档转述。请求头只登记名称与长度，凭据、会话令牌与密钥原值一律不落盘。

#### 只读通道与鉴权形态

| 取证项 | 实测结果 | 判据 | 结论 |
| --- | --- | --- | --- |
| 签名通道自检 | `metersphere_client.py --profile exchange selftest` 退出码 0，8 项检查全部 `passed=true` | 退出码 0 且 8 项全通过 | 通过 |
| OpenAPI 定义分页 | 6 页条目数 20、20、20、20、20、15，合计 115 条，去重后仍为 115 条 | 分页页数与去重总数为 115 | 通过 |
| 内部 REST 会话头 | 同源会话需 `CSRF-TOKEN` 与 `X-AUTH-TOKEN`（取会话 `sessionId`）两个头，缺任一头时 `/test-plan/statistics` 返回前端 HTML 壳而非业务 JSON | 六组候选头组合逐一比对，A 组（`CSRF-TOKEN` + `X-AUTH-TOKEN`）唯一返回 `code=100200` 业务体 | 通过，头名称已登记、值未记录 |

#### 统计与用例计数

| 取证项 | 实测结果 | 判据 | 结论 |
| --- | --- | --- | --- |
| 计划统计 | `status=COMPLETED`、`passThreshold=100.00`、`passRate=72.55`、`executeRate=100.00`、`successCount=37`、`errorCount=14`、`fakeErrorCount=0`、`blockCount=0`、`pendingCount=0`、`caseTotal=51`、`apiCaseCount=51`、`pass=false` | 逐字段与基线一致 | 通过 |
| 计划用例分页 | `data.total=51`、`data.list` 长度 51，状态分布 `SUCCESS=37`、`ERROR=14` | 总数为 51 且成功失败计数与统计一致 | 通过 |
| 报告 ID 唯一性 | 51 条用例的 `lastExecReportId` 去重后为 51 个，无重复、无空值 | 每条用例各有独立报告 | 通过 |
| 用例环境归属 | 上游测试点 `1784895344867155969` 共 31 条，环境 `1776321782690390016`「服务商上游目录（local）」；内部测试点 `1784895344867155968` 共 20 条，环境 `1776315082541408256`「测试环境」 | 31 + 20 = 51 | 通过 |
| 资源池 | `GET /project/task-center/resource-pool/options` 返回 `id=100001100001`「默认资源池」，子节点 `task-runner:8000` | 与基线一致 | 通过 |
| 环境清单回读 | 七个候选端点 `/test/environment/list/{projectId}`、`/api/test/env-list`、`/api/test/environment/get/{envId}`、`/environment/list/{projectId}`、`/test/environment/list`、`/project/environment/list/{projectId}`、`/environment/option/list` 全部返回 500 `No static resource` | 候选端点全部不可用 | 缺口确认，维持 `GAP-ENV-REREAD-01` |

#### 51 条用例与接口定义逐字段比对

| 比对项 | 实测结果 | 判据 | 结论 |
| --- | --- | --- | --- |
| 逐字段比对总量 | 51 条用例逐条与对应接口定义 `request` 结构比对，一致 49 条、差异 2 条 | 与基线 49/51 一致 | 通过 |
| 差异 1：`100051001` | 差异字段为 `body` 与 `children`，用例侧多 1 个前置 SCRIPT，定义侧无；用例执行结果 `SUCCESS` | 差异不影响成功判定 | 已登记，非失败成因 |
| 差异 2：`100001001` | 差异字段为 `body` 与 `children`，`walletAddress` 用例侧为占位值；用例执行结果 `SUCCESS` | 差异不影响成功判定 | 已登记，非失败成因 |
| 14 条失败用例配置 | 14/14 与定义 `request` 逐字段一致 | 失败用例无配置差异 | 通过，H3 排除成立 |
| 14 条失败用例通用参数 | `authType=NONE`、`customizeRequest=false`、`customizeRequestEnvEnable=false`、`enable=true`、`connectTimeout=60000`、`responseTimeout=60000`、`followRedirects=true`、`autoRedirects=false`；`children` 仅 1 个且前后置 processors 与 assertions 均为 0 条 | 无业务断言、无前后置脚本、无重试 | 通过 |
| 14 条失败用例头名称与长度 | `Authorization` 719B（LETS 3 条）、`User-Agent` 111B 与 `x-api-key` 32B（MoonPay 4 条）、`Accept` 16B 与 `X-API-Key` 541B（NEAR 3 条）、`Authorization` 71B 与 `x-referral-token` 12B（N.exchange 4 条）、`Content-Type` 16B 附加于 `100128001` 与 `100104001` | 头名称与长度与逐条矩阵完全一致 | 通过，仅登记名称与长度 |

#### 14 条连接超时失败逐条实测

14 条报告全部 `status=ERROR`、`execStatus=COMPLETED`、`successCount=0`、`errorCount=1`、`poolName=默认资源池`、`environmentName=服务商上游目录（local）`，`children[0].code` 均为 `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException`，响应体为 2639 至 2661 字节连接器错误页。

耗时口径修正：本轮实测确认报告内存在两个不同字段。`children[0].requestTime` 是平台记录的请求耗时，14 条全部命中 60 秒整数倍（240200 至 240255ms 为 60 秒乘 4 档，360341 至 360381ms 为 60 秒乘 6 档），与 `connectTimeout=60000` 的重试语义一致；报告顶层 `endTime - startTime` 墙钟耗时约为其一半（120295 至 120337ms、180365 至 180419ms），差异来自计划串行调度与报告写入环节。此前的「命中 60 秒倍数的重试档」表述按 `requestTime` 字段成立，本节同时登记墙钟耗时以避免后续复验误读两个字段。

| 用例 num | 报告 ID | 目标路径 | `requestTime` | 墙钟耗时 | 响应大小 | 头名称与长度 | 裁决 |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| `100106001` | `1784906855379509249` | `api.y-not.io/api/v1/transaction/{id}` | 360370ms | 180397ms | 2648B | `Authorization` 719B | H4 主假设，H1 为互斥分支 |
| `100079001` | `1784911854721441818` | `api-v2.swaps.xyz/api/getStatus` | 240200ms | 120305ms | 2639B | `User-Agent` 111B、`x-api-key` 32B | H4 主假设，H1 为互斥分支 |
| `100129001` | `1784913933485613060` | `1click.chaindefuser.com/v0/status` | 240243ms | 120327ms | 2661B | `Accept` 16B、`X-API-Key` 541B | H4 主假设，H1 为互斥分支 |
| `100114001` | `1784916012249784324` | `api.n.exchange/en/api/v2/orders/{id}/` | 360373ms | 180400ms | 2658B | `Authorization` 71B、`x-referral-token` 12B | H4 主假设，H1 为互斥分支 |
| `100077001` | `1784919173345714188` | `api-v2.swaps.xyz/api/getQuote` | 240244ms | 120853ms | 2639B | `x-api-key` 32B、`User-Agent` 111B | H4 主假设，H1 为互斥分支 |
| `100078001` | `1784921200570277889` | `api-v2.swaps.xyz/api/getTokenList` | 240252ms | 120295ms | 2639B | `User-Agent` 111B、`x-api-key` 32B | H4 主假设，H1 为互斥分支 |
| `100082001` | `1784923262154579969` | `api-v2.swaps.xyz/api/getChainList` | 240255ms | 120379ms | 2639B | `User-Agent` 111B、`x-api-key` 32B | H4 主假设，H1 为互斥分支 |
| `100103001` | `1784923468313010177` | `api.y-not.io/api/v2/coins` | 360341ms | 180365ms | 2648B | `Authorization` 719B | H4 主假设，H1 为互斥分支 |
| `100110001` | `1784926577869332481` | `api.n.exchange/en/api/v2/currency/` | 360381ms | 180395ms | 2658B | `Authorization` 71B、`x-referral-token` 12B | H4 主假设，H1 为互斥分支 |
| `100111001` | `1784929670245785601` | `api.n.exchange/en/api/v2/pair/` | 360372ms | 180380ms | 2658B | `Authorization` 71B、`x-referral-token` 12B | H4 主假设，H1 为互斥分支 |
| `100112001` | `1784932779802107905` | `api.n.exchange/en/api/v2/rate/` | 360374ms | 180419ms | 2658B | `Authorization` 71B、`x-referral-token` 12B | H4 主假设，H1 为互斥分支 |
| `100127001` | `1784935992437645313` | `1click.chaindefuser.com/v0/tokens` | 240255ms | 120333ms | 2661B | `Accept` 16B、`X-API-Key` 541B | H4 主假设，H1 为互斥分支 |
| `100128001` | `1784938071201816577` | `1click.chaindefuser.com/v0/quote` | 240245ms | 120337ms | 2661B | `Accept` 16B、`X-API-Key` 541B、`Content-Type` 16B | H4 主假设，H1 为互斥分支 |
| `100104001` | `1784940167145857025` | `api.y-not.io/api/v1/info` | 360375ms | 180401ms | 2648B | `Authorization` 719B、`Content-Type` 16B | H4 主假设，H1 为互斥分支 |

#### 37 条成功用例按上游域名分层抽样

37 条成功用例分布为：内部测试点 20 条、`exolix.com` 4 条、`api.changenow.io` 4 条、`api.simpleswap.io` 3 条、`api.swapkit.dev` 3 条、`www.swftc.info` 3 条；四个失败域名 `api-v2.swaps.xyz`、`1click.chaindefuser.com`、`api.y-not.io`、`api.n.exchange` 在成功集合中为零。每个域名抽一条成功报告取证，全部 `status=SUCCESS`、`execStatus=COMPLETED`、`successCount=1`、`errorCount=0`，子步骤 `code=200`。

| 抽样用例 num | 目标路径 | 报告 ID | HTTP 状态 | 响应大小 | 环境 |
| --- | --- | --- | ---: | ---: | --- |
| `100095002` | `exolix.com/api/v2/rate` | `1784906219724349442` | 200 | 835B | 服务商上游目录（local） |
| `100101001` | `api.simpleswap.io/v3/exchanges/{id}` | `1784906838199640065` | 200 | 2743B | 服务商上游目录（local） |
| `100125001` | `api.swapkit.dev/track` | `1784913933485613057` | 200 | 4465B | 服务商上游目录（local） |
| `100118001` | `www.swftc.info/api/v2/batchQueryOrderState` | `1784916012249784321` | 200 | 1766B | 服务商上游目录（local） |
| `100091001` | `api.changenow.io/v2/exchange/by-id` | `1784919121806106625` | 200 | 1638B | 服务商上游目录（local） |
| `100051002` | `/api/exchange/getSupportSwitch` | `1784943328241786881` | 200 | 1896B | 测试环境 |

分层抽样结论：同一执行节点 `task-runner:8000`、同一资源池「默认资源池」、同一环境「服务商上游目录（local）」下，五个上游域名全部成功返回 HTTP 200，四个失败域名全部为 `ConnectTimeoutException` 且无任何 HTTP 响应。平台链路与执行节点本身可用，失败集中在四个特定域名的节点侧建连环节，与 H4 主假设方向一致；因缺节点侧四段探针证据，不将其升级为已定位结论。

#### 9 条未达只读 B 层接口本轮实测

本轮按 `defId` 逐条回读平台接口定义详情与 `EXT-001` 只读源码，9 条全部核对一致。

| 用例 num | `defId` | 方法与路径 | body 键 | 头名称与长度 | `EXT-001` 落点核对 |
| --- | --- | --- | --- | --- | --- |
| `100005` | `1776293796683489354` | POST `/api/exchange/getAllExRangeForPair` | `from,to,fromAddress,toAddress,orderID,retryNum,noCache` | 17 个内部设备头，含 `tx_unsigned` 64B、`gApikey` 12B | `internal/router/v1/admin.go:32` 已注册，H1 排除 |
| `100016` | `1776293796683489522` | GET `/api/exchange/getTimeoutOrders/{hour}` | NONE，rest `hour=24` | 同 17 个内部设备头 | `internal/router/v1/admin.go:68` 已注册，路径参数拼入与签名输入同源核对 |
| `100017` | `1776293796683489528` | POST `/api/exchange/getExchangeOrderStatusRaw` | `id,exchange` | 同 17 个内部设备头 | `internal/router/v1/admin.go:71` 已注册，H1 排除 |
| `100018` | `1776293796683489534` | POST `/api/exchange/checkIsBlacklisted` | `fromAddress,toAddress` | 同 17 个内部设备头 | `internal/router/v1/admin.go:74` 已注册，H1 排除 |
| `100035` | `1776293813863358482` | POST `/api/exchange/debug/getBlacklist` | NONE | 同 17 个内部设备头 | `internal/router` 检索 `getBlacklist` 零命中，路由未注册，H1 成立 |
| `100060` | `1776295600569753795` | POST `/api/exchange/getExchangeOrderStatus` | `id,exchange` | 同 17 个内部设备头 | `internal/router/v1/exchange.go:26` 已注册，H1 排除 |
| `100074` | `1776295600569753922` | POST `/api/swap/v2/history` | `orderId,walletID,startTime,endTime` | `x-api-key` 0B、`Authorization` 0B、`gLang` 4B | `internal/router/v2/open.go:55` 挂 `PARTNERAUTH()`，要求 `x-api-key` 与 `Authorization: Bearer 加 MD5` |
| `100083` | `1776297078038503429` | POST `https://api.changelly.com/v2/` | `jsonrpc,method,params,id` | `Content-Type` 16B、`X-Api-Key` 0B、`X-Api-Signature` 0B | `internal/provider/changelly/util.go:28` 为 RSA-SHA256 动态签名 |
| `100123` | `1776297129578111000` | POST `https://api.swapkit.dev/v3/quote` | `sellAsset,buyAsset,sellAmount,sourceAddress,destinationAddress,slippage,includeTx,cfBoost,providers,affiliateFee` | `x-api-key` 36B、`Content-Type` 16B | `defId` 与 OpenAPI 快照一致，SwapKit 上游路径需环境负责人确认可用版本 |

`EXT-001` 只读核对结果：仓库 `HEAD=303889b6b212e0a773cdfea975b98d56d0aac107`、分支 `dev`，与基线一致未漂移；`partnerAuth` 在 `middleware/authentication.go:99`、`md5Signature` 在同文件第 145 行、`Authenticate` 在 `middleware/auth.go:64`、`utils/authSign/sign.go:47` 的 `Sign` 为 `HMAC-SHA256(uri + body)`、`internal/provider/changelly/util.go:28` 的 `Sign` 为 hex 编码 PKCS8 私钥 RSA 签名。`partnerAuth` 的 MD5 签名输入为 `c.Request.RequestURI`（含 query 串）、`md5Signature` 的拼接顺序为 RequestURI、原始请求体、密钥三段，与平台侧「签名 URI 与 RequestURI 必须一致」的失败机理相符。

#### 30 条写候选核对与零执行审计

本轮按 `defId` 逐条核对 30 条写候选的平台定义映射，30 条全部命中，方法、路径与名称与计划登记一致，缺失 0 条。按历史处置分组：成功返回 9 条、被拦下 11 条、从未发起 10 条，合计 30 条，计数闭合。

| 处置分组 | 条数 | 用例 num | 路由注册核对（`EXT-001` 只读） |
| --- | ---: | --- | --- |
| 历史成功返回 | 9 | `100021`、`100022`、`100024`、`100025`、`100029`、`100030`、`100031`、`100032`、`100056` | `updateExchangeCancelCoin` 与 `updateExchangeStrategy` 在 `admin.go:83`、`:86`；`updateOrderUserPrice`、`updateOrderUserStatus`、`pushRobot`、`push`、`notSupportToSwitchFrom`、`enableDebug` 在 `internal/router/v1/debug.go:23` 至 `:37`；`reportMsg` 在 `internal/router/v1/exchange.go:53` |
| 历史被拦下 | 11 | `100028`、`100036`、`100042`、`100043`、`100044`、`100045`、`100055`、`100057`、`100065`、`100073`、`100075` | `addToken` 在 `debug.go:31`；`setBlacklistEnabled` 检索零命中，路由未注册；`activity/save`、`activity/delete`、`activity/setEnabled`、`activity/resetVersion` 在 `internal/router/v2/activityAdmin.go:28` 等；`createTransaction` 在 `exchange.go:50`；`reportOrderError` 在 `exchange.go:56`；`/api/swap/v1/create` 在 `internal/router/v1/swap.go`；`/api/swap/v2/create` 在 `internal/router/v2/open.go:52`；`/api/push/tasks` 检索零命中，路由未注册 |
| 历史从未发起 | 10 | `100080`、`100081`、`100090`、`100096`、`100100`、`100105`、`100113`、`100117`、`100124`、`100130` | 全部为上游站点直连接口，`EXT-001` 内无对应路由 |

零执行审计：本轮未向任何写候选发起请求。平台侧复验显示统计字段、用例分页、51 条报告 ID 与本轮开始时完全一致（`caseTotal=51`、`successCount=37`、`errorCount=14`、`passRate=72.55`、51 个唯一报告 ID 无变化），证明本轮未产生任何新的计划执行，也未触发写候选副作用。

#### 100032 开关状态核实

`EXT-001` 只读核对确认：`internal/controller/v1/debug.go:262` 的 `EnableDebug` 执行 `log.EnableDebug = !log.EnableDebug`，第 265 行以 `http.AppReturn` 返回当前值；`utils/log/zapWrapper.go:42` 将 `EnableDebug` 默认值设为 `false`；`internal/router/v1/debug.go` 全量路由中只有第 39 行的 `POST /enableDebug`，不存在 `getDebug`、`debugStatus` 或任何状态查询端点，`internal/router` 与 `internal/controller` 检索 `EnableDebug` 也只命中上述三处，无只读查询实现。因此 `100032` 当前开关值在平台侧不可只读确认，维持 `GAP-100032-STATE-01`；本轮不调用该接口、不执行翻转，也不执行 `100022`、`100029`、`100030`、`100021` 的恢复动作。

#### 本机 L1 四段探针复跑

本轮重跑 `python -X utf8 G:/tmp/msp_probe_20261216.py`，退出码 0，9 个域名均输出 DNS、TCP、TLS、TTFB 与 HTTP 状态。全部域名解析到 `198.18.0.175` 至 `198.18.0.183` 的本机代理 fake-IP 网段，只能证明本机侧可达，不作为执行节点 `task-runner:8000` 的证据。

| 域名 | 解析 IP | DNS | TCP | TLS | TTFB | HTTP 状态 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `api-v2.swaps.xyz` | `198.18.0.175` | 10.1ms | 22.9ms | TLSv1.3 119.9ms | 522.8ms | 200 |
| `1click.chaindefuser.com` | `198.18.0.176` | 1.0ms | 12.1ms | TLSv1.3 104.7ms | 616.1ms | 200 |
| `api.y-not.io` | `198.18.0.177` | 2.4ms | 20.4ms | TLSv1.3 112.9ms | 414.0ms | 404 |
| `api.n.exchange` | `198.18.0.178` | 1.5ms | 22.7ms | TLSv1.3 111.8ms | 472.5ms | 302 |
| `api.changenow.io` | `198.18.0.179` | 1.5ms | 17.3ms | TLSv1.3 183.7ms | 203.1ms | 414 |
| `exolix.com` | `198.18.0.180` | 2.3ms | 23.6ms | TLSv1.3 103.2ms | 402.3ms | 200 |
| `api.simpleswap.io` | `198.18.0.181` | 1.8ms | 1.5ms | TLSv1.3 106.3ms | 222.8ms | 403 |
| `api.swapkit.dev` | `198.18.0.182` | 3.1ms | 20.0ms | TLSv1.3 102.1ms | 302.6ms | 404 |
| `www.swftc.info` | `198.18.0.183` | 1.3ms | 1.3ms | TLSv1.2 163.2ms | 239.6ms | 404 |

探针结论：本机侧四个失败域名全部可达且取得 HTTP 响应，与平台报告的节点侧 `ConnectTimeoutException` 结论不冲突，进一步支持「问题定位在执行节点而非本机」的方向；同时该证据不构成节点侧证据，`GAP-NODE-PROBE-01` 保持开启。

### 本轮验收条件核对表

| 验收 ID | 判定 | 证据与关键输出 | 证据位置 |
| --- | --- | --- | --- |
| `AC-01` | 通过 | 统计字段逐项一致（`COMPLETED`、`passRate=72.55`、`successCount=37`、`errorCount=14`、`caseTotal=51`、`apiCaseCount=51`）；用例分页 `total=51`、状态分布 37 与 14；51 个报告 ID 去重后仍为 51；资源池 `100001100001` 指向 `task-runner:8000`；16 行来源差异表逐行复核一致 | 本计划「本轮执行实测证据」的统计与用例计数、51 条逐字段比对、统计基线与来源差异三节 |
| `AC-02` | 受限完成（缺节点侧四段探针证据） | 14 条逐条裁决表齐备，H2、H3 已由报告字段与配置比对排除，H4 保留为主假设、H1 为互斥分支；本机 9 域名 L1 探针退出码 0 且全部落在 `198.18.0.0/16` fake-IP 网段，已按 L1 本机侧记录、未写成节点证据；节点侧四段探针无执行通道，最终归类待节点证据回传后落地，`100032` 与其余缺口一并登记 | 本计划 14 条逐条实测表、本机 L1 四段探针复跑节、节点侧四段探针请求单；`GAP-NODE-PROBE-01` |
| `AC-03` | 通过 | 9 条按 `defId` 逐条回读定义详情，方法、路径、body 键、头名称与长度全部与登记一致；`EXT-001` 只读核对 `partnerAuth` 第 99 行、`md5Signature` 第 145 行、`Authenticate` 第 64 行、`Sign` 第 47 行、Changelly `Sign` 第 28 行、`reportMsg` 在 `exchange.go:53`、`getBlacklist` 零命中；C 层直连未计入 B 层 | 本计划 9 条未达只读接口本轮实测表 |
| `AC-04` | 通过 | 30 条写候选按 `defId` 逐条核对平台定义，30 条全部命中、缺失 0；历史处置分组 9 成功返回、11 被拦下、10 从未发起，合计 30 计数闭合；路由注册核对完成（`setBlacklistEnabled` 与 `/api/push/tasks` 零命中）；`100032` 无只读查询端点已由源码全量检索证实；本轮零执行审计通过，平台统计与 51 个报告 ID 未变 | 本计划 30 条写候选核对与零执行审计节、100032 开关状态核实节 |
| `AC-05` | 通过 | `TEST-01` 退出码 0 且 8 项全通过；`TEST-02` 退出码 0 且 9 域名四段齐全；`TEST-03` 统计、用例分页、14 条报告、资源池、定义详情、用例详情全部返回业务 JSON；`TEST-04` `EXT-001` HEAD 未漂移且符号行号全部可定位；全部证据只登记头名称与长度，无凭据原值 | 本计划实测证据各节与 `doc/5-tests` 测试主文档 |
| `AC-06` | 通过 | 计划就绪、工程文档实施周期、风格回归、测试记录档与中文标点五项文档闸门退出码均为 0；测试污染扫描 `POLLUTION: PASS`、函数头检查 `HEADER: PASS`、硬编码常量检查 `HARDCODE: PASS`、聚合闸门 `CODE RULES GATE: PASS` 退出码均为 0；风格回归记录全文仅一处 `STYLE: PASS`；`PROJECT_CURRENT.md` 保持 CRLF 且仅顶部插入交接段；`G:/tmp` 临时脚本与 OpenAPI 快照已删除并回读，探针脚本全文内嵌测试主文档并重建复跑通过，浏览器工作标签已关闭且用户原标签页保留，后台任务无运行中条目；跨项目方法论已按 `knowledge-flow` 沉淀到知识库并通过索引校验，本轮未新增违规项；仓库根无编译标记，编译闸门本轮无需执行，原因与证据见落盘闸门自检表的编译闸门适用性行 | 本计划落盘闸门自检表、`doc/6-review` 记录、`doc/5-tests` 测试主文档、`PROJECT_CURRENT.md` 顶部交接段、知识库 `20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md` |

### 统计基线与来源差异

| 基线条目 | 平台现查值 | 来源文档记录 | 差异与采用口径 |
| --- | --- | --- | --- |
| 测试计划状态 | `COMPLETED` | `UNDERWAY` | 以平台现查 `COMPLETED` 为准，登记 `GAP-SOURCE-DRIFT-01` |
| 通过阈值 | `passThreshold=100.00` | 未记数值 | 不改阈值，以平台字段为准 |
| 通过率 | `passRate=72.55` | 72.55% | 一致 |
| 执行率 | `executeRate=100.00` | 100.00% | 一致 |
| 成功数 | `successCount=37` | 37 | 一致 |
| 失败数 | `errorCount=14` | 14 | 一致 |
| 误报失败数 | `fakeErrorCount=0` | 0 | 一致 |
| 阻断数 | `blockCount=0` | 未列 | 以平台字段为准 |
| 未执行数 | `pendingCount=0` | 0 | 一致 |
| 用例总数 | `caseTotal=51` | 51 | 一致 |
| 接口用例数 | `apiCaseCount=51` | 51 | 一致 |
| 计划结论 | `pass=false` | 未通过 | 一致；通过率低于 100.00% 阈值 |
| 计划 ID 与界面显示 ID | `1783560125434126336`，界面 `100001` | 同 | 一致 |
| 资源池 | `100001100001` 指向 `task-runner:8000` | 同 | 一致 |
| 环境名称 | 14 条失败报告均为 `服务商上游目录（local）` | 同 | 与来源文档测试点环境交叉印证 |

| 用例 num | 来源文档报告 ID | 平台现查报告 ID | 来源文档耗时与大小 | 平台现查耗时与大小 | 处置 |
| --- | --- | --- | --- | --- | --- |
| `100106001` | `1784906855379509249` | `1784906855379509249` | 360370ms、2648B | 360370ms、2648B | 一致，沿用现查值 |
| `100079001` | `1784911854721441818` | `1784911854721441818` | 240200ms、2639B | 240200ms、2639B | 一致，沿用现查值 |
| `100129001` | `1784913933485613060` | `1784913933485613060` | 240243ms、2661B | 240243ms、2661B | 一致，沿用现查值 |
| `100114001` | `1784916012249784324` | `1784916012249784324` | 360373ms、2658B | 360373ms、2658B | 一致，沿用现查值 |
| `100077001` | `1784919173345714188` | `1784919173345714188` | 240244ms、2639B | 240244ms、2639B | 一致，沿用现查值 |
| `100078001` | `1784919310784667650` | `1784921200570277889` | 240244ms、2639B | 240252ms、2639B | 报告 ID 与耗时不同，以现查为准 |
| `100082001` | `1784919173345714190` | `1784923262154579969` | 240244ms、2639B | 240255ms、2639B | 报告 ID 与耗时不同，以现查为准 |
| `100103001` | `1784919190525583362` | `1784923468313010177` | 360370ms、2648B | 360341ms、2648B | 报告 ID 与耗时不同，以现查为准 |
| `100110001` | `1784919190525583365` | `1784926577869332481` | 360370ms、2658B | 360381ms、2658B | 报告 ID 与耗时不同，以现查为准 |
| `100111001` | `1784919190525583364` | `1784929670245785601` | 360370ms、2658B | 360372ms、2658B | 报告 ID 与耗时不同，以现查为准 |
| `100112001` | `1784919190525583389` | `1784932779802107905` | 360370ms、2658B | 360374ms、2658B | 报告 ID 与耗时不同，以现查为准 |
| `100127001` | `1784911923440918529` | `1784935992437645313` | 240244ms、2661B | 240255ms、2661B | 报告 ID 与耗时不同，以现查为准 |
| `100128001` | `1784913985025220609` | `1784938071201816577` | 240244ms、2661B | 240245ms、2661B | 报告 ID 与耗时不同，以现查为准 |
| `100104001` | `1784919190525583400` | `1784940167145857025` | 360370ms、2648B | 360375ms、2648B | 报告 ID 与耗时不同，以现查为准 |
| `100099001`（成功样本） | `1784916115328999425` | `1784943293882048513` | 598ms、776B | 882ms、776B | 成功报告 ID 与耗时不同，以现查为准 |
| `100051001`（成功样本） | `1784916579185467396` | `1784943534400217092` | 236ms、1894B | 248ms、1893B | 成功报告 ID、耗时与大小均不同，以现查为准 |

### 四类互斥假设定义与裁决顺序

四类假设按可观测信号互斥归类，同一轮裁决只能落一个类别。连接超时发生在 TCP 建连阶段、没有 HTTP 请求发出时，不得把超时解读为参数或鉴权正确，也不得直接判为上游接口故障。

图形目的：把单条接口失败按可观测信号裁决到四类互斥假设之一并进入复验门槛；关联 ID：`CYCLE-01`、`TASK-02`、`TASK-03`、`AC-02`、`AC-03`。

```mermaid
flowchart TD
  START["单条接口失败信号"] --> Q1{"节点侧 TCP 与 TLS 是否超时或重置"}
  Q1 -->|是| H4["H4 执行节点到上游连接故障"]
  Q1 -->|否| Q2{"是否收到 HTTP 401、403、400、422 或业务错误码"}
  Q2 -->|是| H2["H2 参数或鉴权不正确"]
  Q2 -->|否| Q3{"计划用例 request、环境或资源池是否与调试配置不同"}
  Q3 -->|是| H3["H3 用例配置与调试配置不一致"]
  Q3 -->|否| H1["H1 接口未调通或上游服务不可用"]
  H1 --> REC["按单一类别记录证据并进入复验门槛"]
  H2 --> REC
  H3 --> REC
  H4 --> REC
```

| 假设 | 可证伪判据 | 排除或反向证据 | 取证步骤 | 修复落点 | 复验门槛 |
| --- | --- | --- | --- | --- | --- |
| H1 接口未调通 | 平台或节点侧已建立连接并收到 HTTP 404、5xx 或上游不可用响应；或接口定义地址、方法、路径与运行实例不一致 | 节点侧 TCP 与 TLS 超时且无 HTTP 响应；或 HTTP 401、403、400、422 且可归因到鉴权与参数 | 节点侧用无业务凭据只读探针确认 HTTP 状态；对照平台定义与 `EXT-001` 路由注册 | 平台接口定义路径或方法；上游服务恢复由环境负责人处理；`EXT-001` 路由注册不在本周期改 | 平台只读执行报告为成功且返回真实业务数据；否则停止并登记 GAP |
| H2 参数或鉴权不正确 | 连接建立并完成 TLS 后返回 401、403、400、422 或业务错误码；或签名、鉴权头、路径参数缺失或不匹配 | 连接超时且无 HTTP 请求；或 HTTP 404 路由未注册；或配置差异可解释 | 回读报告状态、响应摘要、头名称与长度；核对平台定义签名规则与 `EXT-001` 源码 | 补真实样本、鉴权头、动态签名或路径参数；凭据从项目配置或 60-Secrets 取用，不写入文档 | 平台内只读执行返回 HTTP 200、业务成功码与真实业务数据报告 ID；C 层直连不计 |
| H3 用例配置与调试配置不一致 | 计划用例 request、环境、资源池或断言与调试执行不同，且差异足以解释失败 | 本轮 49/51 条 request 一致，14/14 条失败用例与定义逐字段一致，环境无 host 覆盖且无重试 | 逐字段比对计划用例、接口用例与定义；回读测试点环境与资源池 | 平台用例配置同步；本周期不修改平台配置，只登记落点 | 配置比对无差异后在同一环境重跑并取得成功报告 |
| H4 执行节点到上游连接故障 | 平台报告 `ConnectTimeoutException` 且无 HTTP 响应；耗时命中 60 秒倍数的重试档；节点侧 DNS、TCP、TLS 任一阶段超时或重置 | 节点侧收到任何 HTTP 响应；或仅本机探测可达而节点侧证据缺失 | 在 `task-runner:8000` 执行 DNS、TCP、TLS、TTFB 四段探针并检查节点 DNS、代理、出口防火墙与路由 | 节点侧 DNS、代理、出口防火墙或路由；不改平台阈值、不删失败用例、不放宽断言 | 节点侧四段探针符合预期且平台复验不再出现连接超时，报告达到只读 B 层 |

### 14 条连接超时失败用例逐条矩阵

14 条失败用例的共同事实是：报告异常为 `ConnectTimeoutException`，`successCount=0`、`errorCount=1`、`execStatus=COMPLETED`、`environmentName=服务商上游目录（local）`，计划用例配置与接口定义逐字段一致。统一取证步骤为：环境负责人在 `task-runner:8000` 对目标域名执行无业务凭据四段探针；探针出现 DNS、TCP、TLS 超时或重置即归 H4，收到 HTTP 401、403、400、422 或业务错误码即归 H2，收到 HTTP 404、5xx 或上游不可用响应即归 H1；本机 `198.18.0.x` fake-IP 探针只作 L1 本机侧记录，不进入节点裁决证据。

| 用例 num | defId | 报告 ID | 目标路径与参数 | 耗时与响应大小 | 鉴权头名称与长度 | 配置比对 |
| --- | --- | --- | --- | --- | --- | --- |
| `100106001` | `1776297095218372669` | `1784906855379509249` | `api.y-not.io/api/v1/transaction/{id}`，rest `id=c6af78b64be58f` | 360370ms、2648B | `Authorization` 719B | 与定义逐字段一致 |
| `100079001` | `1776295600569753969` | `1784911854721441818` | `api-v2.swaps.xyz/api/getStatus` | 240200ms、2639B | `User-Agent` 111B、`x-api-key` 32B | 与定义逐字段一致 |
| `100129001` | `1776297129578111034` | `1784913933485613060` | `1click.chaindefuser.com/v0/status` | 240243ms、2661B | `Accept` 16B、`X-API-Key` 541B | 与定义逐字段一致 |
| `100114001` | `1776297112398241812` | `1784916012249784324` | `api.n.exchange/en/api/v2/orders/{id}/`，rest `id=OEJG5M` | 360373ms、2658B | `Authorization` 71B、`x-referral-token` 12B | 与定义逐字段一致 |
| `100077001` | `1776295600569753964` | `1784919173345714188` | `api-v2.swaps.xyz/api/getQuote` | 240244ms、2639B | `User-Agent` 111B、`x-api-key` 32B | 与定义逐字段一致 |
| `100078001` | `1776295600569753967` | `1784921200570277889` | `api-v2.swaps.xyz/api/getTokenList` | 240252ms、2639B | `User-Agent` 111B、`x-api-key` 32B | 与定义逐字段一致 |
| `100082001` | `1776295600569753981` | `1784923262154579969` | `api-v2.swaps.xyz/api/getChainList` | 240255ms、2639B | `User-Agent` 111B、`x-api-key` 32B | 与定义逐字段一致 |
| `100103001` | `1776297095218372641` | `1784923468313010177` | `api.y-not.io/api/v2/coins` | 360341ms、2648B | `Authorization` 719B | 与定义逐字段一致 |
| `100110001` | `1776297112398241793` | `1784926577869332481` | `api.n.exchange/en/api/v2/currency/` | 360381ms、2658B | `Authorization` 71B、`x-referral-token` 12B | 与定义逐字段一致 |
| `100111001` | `1776297112398241795` | `1784929670245785601` | `api.n.exchange/en/api/v2/pair/` | 360372ms、2658B | `Authorization` 71B、`x-referral-token` 12B | 与定义逐字段一致 |
| `100112001` | `1776297112398241797` | `1784932779802107905` | `api.n.exchange/en/api/v2/rate/`，query 7 参数 | 360374ms、2658B | `Authorization` 71B、`x-referral-token` 12B | 与定义逐字段一致 |
| `100127001` | `1776297129578111016` | `1784935992437645313` | `1click.chaindefuser.com/v0/tokens` | 240255ms、2661B | `Accept` 16B、`X-API-Key` 541B | 与定义逐字段一致 |
| `100128001` | `1776297129578111032` | `1784938071201816577` | `1click.chaindefuser.com/v0/quote` | 240245ms、2661B | `Accept` 16B、`X-API-Key` 541B、`Content-Type` 16B | 与定义逐字段一致 |
| `100104001` | `1776297095218372652` | `1784940167145857025` | `api.y-not.io/api/v1/info` | 360375ms、2648B | `Authorization` 719B、`Content-Type` 16B | 与定义逐字段一致 |

| 用例 num | H1 判据与取证 | H2 判据与取证 | H3 判据与取证 | H4 判据与取证 | 当前互斥裁决 | 修复落点与复验门槛 |
| --- | --- | --- | --- | --- | --- | --- |
| `100106001` | 节点收到 404、5xx 或上游不可用归 H1；现无节点 HTTP 证据，作反向分支保留 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 401、403 门槛 | 配置与定义逐字段一致、环境无 host 覆盖、无重试，排除 | 报告为 `ConnectTimeoutException`，360370ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点 DNS、代理与出口；节点四段探针符合预期且平台只读复验达 B 层 |
| `100079001` | 同上，节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `x-api-key` 401、403 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240200ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api-v2.swaps.xyz` 的 DNS、代理与出口；平台复验达 B 层 |
| `100129001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `X-API-Key` 401、403 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240243ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `1click.chaindefuser.com` 的 DNS、代理与出口；平台复验达 B 层 |
| `100114001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `Authorization` 与 `x-referral-token` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 360373ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api.n.exchange` 的 DNS、代理与出口；平台复验达 B 层 |
| `100077001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `x-api-key` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240244ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api-v2.swaps.xyz` 的 DNS、代理与出口；平台复验达 B 层 |
| `100078001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `x-api-key` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240252ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api-v2.swaps.xyz` 的 DNS、代理与出口；平台复验达 B 层 |
| `100082001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `x-api-key` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240255ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api-v2.swaps.xyz` 的 DNS、代理与出口；平台复验达 B 层 |
| `100103001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `Authorization` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 360341ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api.y-not.io` 的 DNS、代理与出口；平台复验达 B 层 |
| `100110001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `Authorization` 与 `x-referral-token` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 360381ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api.n.exchange` 的 DNS、代理与出口；平台复验达 B 层 |
| `100111001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `Authorization` 与 `x-referral-token` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 360372ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api.n.exchange` 的 DNS、代理与出口；平台复验达 B 层 |
| `100112001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `Authorization`、`x-referral-token` 与 query 门槛 | 配置与定义逐字段一致，排除 | 报告超时 360374ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api.n.exchange` 的 DNS、代理与出口；平台复验达 B 层 |
| `100127001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `X-API-Key` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240255ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `1click.chaindefuser.com` 的 DNS、代理与出口；平台复验达 B 层 |
| `100128001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `X-API-Key` 与 `Content-Type` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 240245ms 命中 60 秒乘 4 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `1click.chaindefuser.com` 的 DNS、代理与出口；平台复验达 B 层 |
| `100104001` | 节点收到 404、5xx 或上游不可用归 H1；现保留反向分支 | 连接超时无 HTTP 请求，排除本轮失败机制；恢复后复验 `Authorization` 与 `Content-Type` 门槛 | 配置与定义逐字段一致，排除 | 报告超时 360375ms 命中 60 秒乘 6 档；节点探针超时即成立 | 保留 H4 为主假设，H1 为节点返回 HTTP 后的互斥归类 | 环境负责人查节点至 `api.y-not.io` 的 DNS、代理与出口；平台复验达 B 层 |

### 9 条未达只读 B 层接口逐条矩阵

9 条接口的共同点是只读接口定义已存在，但从未在平台内取得只读 B 层成功报告；历史阻断包含内部鉴权失败、路径参数签名不匹配、业务样本缺失、风控拦截、路由未注册、伙伴 MD5 鉴权与 RSA 动态签名。C 层上游直连成功只证明本机直连，不计入只读 B 层。

| 用例 num | defId | 方法与路径 | body 键或 query / 鉴权头名称与长度 | 历史阻断与证据 | 配置比对 |
| --- | --- | --- | --- | --- | --- |
| `100005` | `1776293796683489354` | POST `/api/exchange/getAllExRangeForPair` | JSON 键 `from,to,fromAddress,toAddress,orderID,retryNum,noCache`，1140B；17 个内部鉴权与设备头，含 `tx_unsigned` 64B、`gApikey` 12B | 历史 `Authorization failed` | 本轮比对一致 |
| `100016` | `1776293796683489522` | GET `/api/exchange/getTimeoutOrders/{hour}` | rest `hour=24`；body 为 NONE；同 17 个内部鉴权与设备头 | 历史 `Authorization failed`；路径参数 `:hour` 未正确拼入，签名 URI 与 RequestURI 不一致 | 本轮比对一致 |
| `100017` | `1776293796683489528` | POST `/api/exchange/getExchangeOrderStatusRaw` | JSON 键 `id,exchange`，71B；同 17 个内部鉴权与设备头 | 历史 HTTP 200，业务 `NOT_FOUND`，样本单号在订单库不存在 | 本轮比对一致 |
| `100018` | `1776293796683489534` | POST `/api/exchange/checkIsBlacklisted` | JSON 键 `fromAddress,toAddress`，109B；同 17 个内部鉴权与设备头 | 历史 HTTP 200，业务 `detected risky or invalid address`，示例地址命中风控 | 本轮比对一致 |
| `100035` | `1776293813863358482` | POST `/api/exchange/debug/getBlacklist` | body 为 NONE；同 17 个内部鉴权与设备头 | 历史 404，路由未注册；`EXT-001` 的 `internal/router/v1/debug.go` 无该路由 | 本轮比对一致 |
| `100060` | `1776295600569753795` | POST `/api/exchange/getExchangeOrderStatus` | JSON 键 `id,exchange`，103B；同 17 个内部鉴权与设备头 | 历史缺少测试环境订单库真实样本 | 本轮比对一致 |
| `100074` | `1776295600569753922` | POST `/api/swap/v2/history` | JSON 键 `orderId,walletID,startTime,endTime`，90B；`x-api-key` 0B、`Authorization` 0B、`gLang` 4B | 历史缺少真实样本；实际路由挂 `PARTNERAUTH()`，要求 `x-api-key` 与 `Authorization: Bearer 加 MD5` | 本轮比对一致 |
| `100083` | `1776297078038503429` | POST `https://api.changelly.com/v2/` | JSON 键 `jsonrpc,method,params,id`，67B；`Content-Type` 16B、`X-Api-Key` 0B、`X-Api-Signature` 0B | 历史 HTTP 401，需要 RSA-SHA256 动态签名 | 本轮比对一致 |
| `100123` | `1776297129578111000` | POST `https://api.swapkit.dev/v3/quote` | JSON 键 `sellAsset,buyAsset,sellAmount,sourceAddress,destinationAddress,slippage,includeTx,cfBoost,providers,affiliateFee`，269B；`x-api-key` 36B、`Content-Type` 16B | 历史 SwapKit 无路由 404 | 本轮比对一致 |

| 用例 num | H1 判据与取证 | H2 判据与取证 | H3 判据与取证 | H4 判据与取证 | 当前互斥裁决 | 修复落点与复验门槛 |
| --- | --- | --- | --- | --- | --- | --- |
| `100005` | 路由在 `internal/router/v1/admin.go:32` 已注册，历史无 404 或 5xx，排除 H1；节点收到 5xx 再复核 | 历史 `Authorization failed`；按 `INTERNALAUTH()` 与 `authSign.Sign(RequestURI,body,secret)` 核对 17 个内部头与 body，签名不匹配即成立 | 本轮配置比对一致，执行前复核用例、定义与环境，出现差异改判 H3 | 历史无 `ConnectTimeoutException`；节点 DNS、TCP、TLS 超时或重置才改判 H4 | H2 主假设 | 补齐内部 HMAC 与 `g-app-key` 对应头并保持 URI 与 body 签名一致，凭据从项目配置或 60-Secrets 取用；平台复验报告 HTTP 200、业务成功码与真实数据 |
| `100016` | 路由在 `internal/router/v1/admin.go:68` 已注册，历史无 404 或 5xx，排除 H1；节点收到 5xx 再复核 | 路径参数 `hour=24` 未正确拼入导致签名 URI 与 RequestURI 不一致；核对路径替换后的 RequestURI 与签名输入即成立 | 本轮配置比对一致，出现用例或环境差异改判 H3 | 历史无连接超时报告；节点四段探针超时或重置才改判 H4 | H2 主假设 | 修正路径参数拼接与签名 URI 为同一值，补齐内部 HMAC 头；平台复验报告 HTTP 200、业务成功码与真实数据 |
| `100017` | 路由在 `internal/router/v1/admin.go:71` 已注册且历史 HTTP 200 已过鉴权，排除 H1 | 历史业务 `NOT_FOUND`，请求样本 `id` 在订单库不存在；核对服务端订单库真实样本与 `exchange` 取值即成立 | 本轮配置比对一致，样本来源变化时复核 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H2 主假设 | 替换为测试环境订单库真实 `MOONPAY_SWAP` 样本并保留 `id` 与 `exchange` 匹配；平台复验返回订单原始状态与成功报告 |
| `100018` | 路由在 `internal/router/v1/admin.go:74` 已注册且历史 HTTP 200，排除 H1 | 历史业务 `detected risky or invalid address`，示例地址命中风控；核对地址格式与风控数据即成立 | 本轮配置比对一致，出现地址或环境差异改判 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H2 主假设 | 改用测试环境可用的非风险地址或按风控口径准备样本；平台复验返回明确安全判定与成功报告 |
| `100035` | 历史 404；`EXT-001` 的 `internal/router/v1/debug.go` 无 `getBlacklist` 路由，H1 成立 | 路由未注册时请求未进入鉴权，暂无 HTTP 鉴权失败证据；若补路由后返回 401、403 或 400 再改判 H2 | 本轮配置比对一致，定义或环境变化时复核 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H1 主假设 | `EXT-001` 路由注册或平台定义移除该只读接口；本周期不改代码，仅登记落点；补路由后平台复验 200 与黑名单数据 |
| `100060` | 路由在 `internal/router/v1/exchange.go:26` 已注册，历史未报路由缺失或 5xx，排除 H1 | 历史缺少测试环境订单库真实样本；核对 `id` 与 `exchange` 在测试环境订单库存在性即成立 | 本轮配置比对一致，样本与环境变化时复核 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H2 主假设 | 换成测试环境订单库真实订单样本；平台复验报告 HTTP 200、订单状态与真实业务数据 |
| `100074` | 路由在 `internal/router/v2/open.go:55` 挂 `PARTNERAUTH()`，历史未报 404 或 5xx，排除 H1 | `x-api-key` 与 `Authorization` 长度为 0，未满足 `partnerAuth` 的 `x-api-key` 与 `Authorization: Bearer 加 MD5`；补头后返回 401、403 亦归 H2 | 本轮配置比对一致，出现头或环境差异改判 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H2 主假设 | 使用伙伴凭据生成 `md5Signature(RequestURI,body,partner.ApiSecret)` 并填 `x-api-key`，凭据从项目配置或 60-Secrets 取用；平台复验 200 与历史记录 |
| `100083` | Changelly v2 端点历史返回 401 而非 404 或 5xx，排除 H1；收到 5xx 再复核 | `X-Api-Key`、`X-Api-Signature` 长度为 0；按 `internal/provider/changelly/util.go:28` 的 RSA-SHA256 规则核对 `X-Api-Key` 与签名即成立 | 本轮配置比对一致，出现方法或参数差异改判 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H2 主假设 | 按订单策略 ID 选择账号并用 hex 编码 PKCS8 RSA 私钥对 `sha256(body)` 做 PKCS1v15 签名后填 `X-Api-Signature`；平台复验 200 与业务结果 |
| `100123` | 历史 SwapKit `/v3/quote` 返回 404，`EXT-001` 与平台定义版本可能不一致；核对当前有效路由版本与上游响应，404 或 5xx 归 H1 | 请求带 `x-api-key` 36B；若路由可达后返回 401、403、400、422 或业务错误码再改判 H2 | 本轮配置比对一致，定义路径或环境变化时复核 H3 | 历史无连接超时报告；节点探针超时或重置才改判 H4 | H1 主假设 | 平台接口定义改用当前有效的 SwapKit 报价路径或由环境负责人确认服务可用版本；复验返回 HTTP 200、报价字段与成功报告 |

### 51 条用例配置比对与成功样本

| 核查项 | 结果 | 细节与处置 |
| --- | --- | --- |
| 计划用例总数与接口用例数 | `caseTotal=51`、`apiCaseCount=51` | 与来源文档一致 |
| request 与定义一致性 | 49/51 一致 | 差异仅在成功用例 `100051001` 与 `100001001`，不影响 14 条失败用例归因 |
| 14 条失败用例配置 | 14/14 逐字段一致 | 用例 request、定义、环境与资源池均无差异，H3 排除 |
| 差异用例 `100051001` | caseId `1776428177620246528`，defId `1776295600569753636` | 有 1 个前置 SCRIPT；name、children、body 空子结构字段存在性不同；该用例当前为成功样本 |
| 差异用例 `100001001` | caseId `1776383458420760576`，defId `1776293796683489286` | 有 1 个前置 SCRIPT；name、children、body 不同；walletAddress 用例为 `0x1111...1111`，定义为 `0xdac17...`；该用例当前为成功样本 |
| 环境覆盖与重试 | 无 host 覆盖，无失败重试配置 | 报告耗时呈现 240 秒与 360 秒档，与平台重试次数成倍数关系 |

| 成功样本 num | 报告 ID | 耗时 | 响应大小 | 说明 |
| --- | --- | --- | --- | --- |
| `100099001` | `1784943293882048513` | 882ms | 776B | 平台内只读成功报告，来源文档记录 598ms，现查为准 |
| `100051001` | `1784943534400217092` | 248ms | 1893B | 平台内只读成功报告，来源文档记录 236ms、1894B，现查为准 |
| `100095002` | `1784906219724349442` | 1745ms | 835B | 平台内只读成功报告 |
| `100125001` | `1784913933485613057` | 464ms | 4465B | 平台内只读成功报告 |
| `100118001` | `1784916012249784321` | 255ms | 1766B | 平台内只读成功报告 |
| `100091001` | `1784919121806106625` | 467ms | 1638B | 平台内只读成功报告 |

### 30 条写候选只配置不执行边界与 100032 状态

30 条写候选全部只配置不执行，本周期新增写请求数为 0。来源文档记载的历史触达只作边界登记与风险说明，不构成本周期执行许可；本周期不执行恢复动作，不调用任何写候选。

| 分组 | 数量 | 用例 num | 本周期处置 |
| --- | --- | --- | --- |
| 历史返回成功 | 9 | `100021`、`100022`、`100024`、`100025`、`100029`、`100030`、`100031`、`100032`、`100056` | 只登记历史影响，全部禁止调用 |
| 历史被业务或路由校验拦下 | 11 | `100028`、`100036`、`100042`、`100043`、`100044`、`100045`、`100055`、`100057`、`100065`、`100073`、`100075` | 只登记拦下原因，全部禁止调用 |
| 历史从未发起 | 10 | `100080`、`100081`、`100090`、`100096`、`100100`、`100105`、`100113`、`100117`、`100124`、`100130` | 保持未发起，全部禁止调用 |
| 合计 | 30 | 20 条历史触达加 10 条历史未发起 | 写请求执行数为 0 |

| num | defId | 方法与路径 | 历史分组 | 历史影响或风险登记 | 本周期处置 |
| --- | --- | --- | --- | --- | --- |
| `100021` | `1776293796683489558` | POST `/api/exchange/updateExchangeCancelCoin` | 成功返回 | body 带 `refresh=true`，仅刷新缓存，未执行 Upsert 落库 | 只配置不执行，禁止调用与恢复 |
| `100022` | `1776293796683489564` | POST `/api/exchange/updateExchangeStrategy` | 成功返回 | 以 `status=1` 写入策略布局，幂等同值，触达策略初始化与币对重载 | 只配置不执行，禁止调用与恢复 |
| `100024` | `1776293796683489578` | POST `/api/exchange/debug/updateOrderUserPrice` | 成功返回 | 示例单号不存在，未命中真实订单，返回空数据 | 只配置不执行，禁止调用 |
| `100025` | `1776293796683489588` | POST `/api/exchange/debug/updateOrderUserStatus` | 成功返回 | 示例单号不存在，未命中真实订单，返回空数据 | 只配置不执行，禁止调用 |
| `100028` | `1776293796683489609` | POST `/api/exchange/debug/addToken` | 被拦下 | 业务 `token already exists`，未新增 | 只配置不执行，禁止调用 |
| `100029` | `1776293796683489615` | POST `/api/exchange/debug/pushRobot` | 成功返回 | 触发机器人推送通道，示例数据，需环境负责人查服务端日志 | 只配置不执行，禁止调用与恢复 |
| `100030` | `1776293796683489630` | POST `/api/exchange/debug/push` | 成功返回 | 触发消息推送通道，示例订单结构，需环境负责人查服务端日志 | 只配置不执行，禁止调用与恢复 |
| `100031` | `1776293813863358464` | POST `/api/exchange/debug/notSupportToSwitchFrom` | 成功返回 | 返回配置映射表，未见写库路径 | 只配置不执行，禁止调用 |
| `100032` | `1776293813863358467` | POST `/api/exchange/debug/enableDebug` | 成功返回 | 翻转全局 `log.EnableDebug`，历史返回 `data=true`；当前状态不可只读确认 | 只配置不执行，禁止翻转与恢复，登记 `GAP-100032-STATE-01` |
| `100036` | `1776293813863358487` | POST `/api/exchange/debug/setBlacklistEnabled` | 被拦下 | 404 路由未注册，未触达 | 只配置不执行，禁止调用 |
| `100042` | `1776295583389884450` | POST `/api/swap/v2/admin/activity/save` | 被拦下 | 业务 code 400，唯一键冲突，未落库 | 只配置不执行，禁止调用 |
| `100043` | `1776295583389884454` | POST `/api/swap/v2/admin/activity/delete` | 被拦下 | 业务 code 400，配置主键不能为空，未落库 | 只配置不执行，禁止调用 |
| `100044` | `1776295583389884459` | POST `/api/swap/v2/admin/activity/setEnabled` | 被拦下 | 业务 code 400，配置主键不能为空，未落库 | 只配置不执行，禁止调用 |
| `100045` | `1776295583389884463` | POST `/api/swap/v2/admin/activity/resetVersion` | 被拦下 | 业务 code 400，配置主键不能为空，未落库 | 只配置不执行，禁止调用 |
| `100055` | `1776295600569753756` | POST `/api/exchange/createTransaction` | 被拦下 | 业务 `Risky or invalid address`，风控拦截，未创建订单 | 只配置不执行，禁止调用 |
| `100056` | `1776295600569753762` | POST `/api/exchange/reportMsg` | 成功返回 | 服务端仅记录日志后返回，无数据库写入、无外部投递 | 只配置不执行，禁止调用 |
| `100057` | `1776295600569753770` | POST `/api/exchange/reportOrderError` | 被拦下 | 业务 `order not found`，未落库 | 只配置不执行，禁止调用 |
| `100065` | `1776295600569753847` | POST `/api/swap/v1/create` | 被拦下 | 参数校验失败，未创建订单 | 只配置不执行，禁止调用 |
| `100073` | `1776295600569753915` | POST `/api/swap/v2/create` | 被拦下 | 业务 code 400，风控拦截，未创建订单 | 只配置不执行，禁止调用 |
| `100075` | `1776295600569753948` | POST `/api/push/tasks` | 被拦下 | 404 路由未注册，未触达 | 只配置不执行，禁止调用 |
| `100080` | `1776295600569753972` | GET `https://api-v2.swaps.xyz/api/getAction` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100081` | `1776295600569753978` | POST `https://api-v2.swaps.xyz/api/registerTxs` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100090` | `1776297078038503453` | POST `https://api.changenow.io/v2/exchange` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100096` | `1776297095218372617` | POST `https://exolix.com/api/v2/transactions` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100100` | `1776297095218372635` | POST `https://api.simpleswap.io/v3/exchanges` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100105` | `1776297095218372667` | POST `https://api.y-not.io/api/v1/transaction` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100113` | `1776297112398241810` | POST `https://api.n.exchange/en/api/v2/orders/` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100117` | `1776297112398241850` | POST `https://www.swftc.info/api/v2/accountExchange` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |
| `100124` | `1776297129578111006` | POST `https://api.swapkit.dev/v3/swap` | 从未发起 | 历史未发起，零副作用；defId 已按平台 OpenAPI 快照核对 | 只配置不执行，禁止调用 |
| `100130` | `1776297129578111039` | POST `https://1click.chaindefuser.com/v0/deposit/submit` | 从未发起 | 历史未发起，零副作用 | 只配置不执行，禁止调用 |

#### 100032 全局 debug 开关状态不确定性

- 源码事实：`EXT-001` 的 `internal/controller/v1/debug.go:262-263` 执行 `log.EnableDebug = !log.EnableDebug`，第 265 行返回 `data=log.EnableDebug`；`utils/log/zapWrapper.go:42` 将默认值设为 `false`。
- 路由事实：`internal/router/v1/debug.go:39` 只暴露 POST `/enableDebug`，没有只读查询端点；`internal/router` 下无 `getDebug` 或状态查询路由。
- 历史事实：来源文档记录该调用返回 `data=true`，表示当时从 `false` 翻为 `true`；当前进程是否重启、是否被其他调用再次翻转均无法从只读端点确认，因此登记 `GAP-100032-STATE-01`。
- 本周期边界：不调用 `100032`，不执行翻转恢复，不执行 `100022`、`100029`、`100030`、`100021` 的恢复动作；如进程已重启，代码默认值 `false` 会复位，但本周期不以猜测代替证据。
- 解除路径：由环境负责人只读检查 `task-runner:8000` 对应服务进程的启动时间、日志或配置，或由有源码访问权限的人员审计 `EnableDebug` 调用记录，将结论回写 `GAP-100032-STATE-01`；如确需恢复，须由用户单独授权写操作。

### 真实测试与断言

| 测试 ID | 对应任务 | 精确命令或只读请求 | local 依赖 | fixture 或数据 | 断言 | 失败预期 | 清理 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `TEST-01` | `TASK-01` | `python -X utf8 backend-rules/scripts/metersphere_client.py --profile exchange selftest`；`for i in 1 2 3 4 5 6; do python -X utf8 backend-rules/scripts/metersphere_client.py --profile exchange request --path "/api/v1/api-definitions?page=$i&page_size=20" --method GET --project-id 1776279657651150848 > "G:/tmp/msp_openapi_$i.json" || exit 1; done` | 仓库 `backend-rules/scripts` 与 `--profile exchange` 凭据配置 | 平台项目 `1776279657651150848` 的 115 条 HTTP 定义 | `selftest` 退出码 0 且 8 项全通过；6 页条目数为 20、20、20、20、20、15，去重后 115 条 | 退出码非 0、条目数不符或去重不等于 115 时停止 | `TEST-08` 删除 `G:/tmp/msp_openapi_*.json` |
| `TEST-02` | `TASK-02` | `python -X utf8 G:/tmp/msp_probe_20261216.py`；节点侧请求单见可行性假设章节 | Python 标准库；当前轮无节点登录通道 | 9 个上游域名 | 退出码 0；9 个域名均输出 DNS、TCP、TLS、TTFB 与 HTTP 状态；解析地址落在 `198.18.0.0/16` 时只作本机 L1 证据 | 探针超时或退出码非 0 时记录失败域，节点侧超时归 H4 | `TEST-08` 删除临时探针脚本 |
| `TEST-03` | `TASK-01`、`TASK-02` | 同源只读 `POST /test-plan/statistics`，body 为 `["1783560125434126336"]`；`POST /test-plan/api/case/page`，body 为 `{"current":1,"pageSize":100,"treeType":"COLLECTION","testPlanId":"1783560125434126336","protocols":["HTTP"]}`；`GET /test-plan/api/case/report/get/{reportId}`；`GET /project/task-center/resource-pool/options`；`GET /api/definition/get-detail/{defId}`；`GET /api/case/get-detail/{apiCaseId}` | 浏览器同源登录会话；凭据头只包含 `X-AUTH-TOKEN`、`CSRF-TOKEN`、`ORGANIZATION`、`PROJECT`，值不记录 | 测试计划 `1783560125434126336` 与 14 条失败报告 ID | 统计字段为 `COMPLETED`、`passRate=72.55`、`successCount=37`、`errorCount=14`、`caseTotal=51`；用例分页 total 为 51；14 条报告异常均为 `ConnectTimeoutException`；资源池 `100001100001` 指向 `task-runner:8000` | 任一字段不符或接口返回 500 时停止并登记差异或环境缺口 | 关闭本会话浏览器组，不动用户既有标签页 |
| `TEST-04` | `TASK-03`、`TASK-04` | `cd /g/home/luode/EllipalFinance-go && git rev-parse HEAD && git grep -n "func partnerAuth\|func md5Signature\|func Authenticate\|func Sign\|func EnableDebug\|EnableDebug = false" -- middleware internal utils; git grep -n "reportMsg" -- internal/router/v1; git grep -n "getBlacklist" -- internal/router` | `EXT-001` 只读仓库，分支 `dev` | 基线提交 `303889b6b212e0a773cdfea975b98d56d0aac107` | HEAD 等于基线提交；`partnerAuth` 第 99 行、`md5Signature` 第 145 行、`Authenticate` 第 64 行、`Sign` 第 47 行、`EnableDebug` 第 262 至 263 行、`EnableDebug = false` 第 42 行可定位；`reportMsg` 位于 `internal/router/v1/exchange.go:53`；`getBlacklist` 无命中 | HEAD 漂移、符号缺失或路由变更时停止并登记 GAP | 无写入，无需清理 |
| `TEST-05` | `TASK-05` | `python -X utf8 planning-rules/scripts/check_plan_readiness.py doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md --tier full --explain` | 仓库 `planning-rules` 脚本 | 本计划文档 | 首行输出 `PLAN READINESS: READY`，退出码 0，无 `[MISS]` 或 `[BLOCKED]` | 退出码非 0 时按输出逐项修复后复跑 | 无残留 |
| `TEST-06` | `TASK-05` | `python -X utf8 delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --doc doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md --root .`；`python -X utf8 delivery-rules/scripts/validate_engineering_docs.py --profile style_regression --doc doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md --root .` | 仓库 `delivery-rules` 脚本 | 本计划文档与 6-review 记录 | 两次均 `valid=true`、`status=PASS`、`errors=[]`、退出码 0 | 校验失败时按错误修复后重跑 | 无残留 |
| `TEST-07` | `TASK-05` | `python -X utf8 delivery-rules/scripts/check_punctuation.py --lang zh doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md`；`python -X utf8 delivery-rules/scripts/check_punctuation.py --lang zh doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md` | 仓库 `delivery-rules` 脚本 | 本计划文档与 6-review 记录 | 两次均输出 `punctuation: ok`，退出码 0 | 退出码非 0 时修正标点后复跑 | 无残留 |
| `TEST-08` | `TASK-05` | `rm -f G:/tmp/msp_probe_20261216.py G:/tmp/msp_openapi_1.json G:/tmp/msp_openapi_2.json G:/tmp/msp_openapi_3.json G:/tmp/msp_openapi_4.json G:/tmp/msp_openapi_5.json G:/tmp/msp_openapi_6.json G:/tmp/msp_probe_out.json && ls G:/tmp/msp_*`；浏览器工作标签关闭；后台任务清单回读 | Git Bash；本会话工具 | 临时脚本、OpenAPI 快照、浏览器标签组 `1698319922`、后台任务 | `ls` 返回不存在；工作标签已关闭且用户既有标签页保留；后台任务无运行中条目；`PROJECT_CURRENT.md` 字节回读保留 CRLF 且其他会话改动完整 | 任一项残留或行尾漂移时停止收口并清理 | 本测试本身为清理测试 |
| `TEST-09` | `TASK-05` | `python -X utf8 knowledge-flow/scripts/knowledge_index.py check`；`python -X utf8 knowledge-flow/scripts/audit_vault_knowledge.py --json`；`python -X utf8 knowledge-flow/scripts/knowledge_index.py query --keyword 低通过率` | 仓库 `knowledge-flow` 脚本；知识库根目录 `D:/谷歌云盘/知识库` | 知识库 `20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md` 与挂载 MOC `30-MOCs/研发流程与Skill治理-MOC (1).md` | 退出码 0；本轮新增违规数为 0、死链为 0、新笔记不在未挂载清单；`query` 能命中新增笔记；巡检冲突候选组不含新增笔记 | 新增违规、死链或未挂载时当轮修复后重跑 | 无临时产物，知识库笔记为正式沉淀 |

## 周期可行性假设与探针

本节登记本周期新增或复用的方向级与任务级假设。节点侧探针受通道与授权限制，按受限计划处理并在 `GAP-NODE-PROBE-01` 中登记解除条件；本机 L1 探针不能替代节点侧证据。

| FEAS ID | 假设内容 | 影响面 | 探针级别 | 验证方式 | 结论 | 证据 | 关联 TASK |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `FEAS-01` | 平台只读 REST 可在同源会话稳定回读统计、51 条用例与报告 | 方向级 | L1 只读 | 浏览器同源只读 `fetch` 与 `metersphere_client.py selftest` | 只读证据 | `EVIDENCE-01` | `TASK-01` |
| `FEAS-02` | 14 条失败均为 `ConnectTimeoutException`，H2 与 H3 可由报告和配置比对排除 | 方向级 | L1 只读 | 报告字段回读、用例与定义逐字段比对 | 只读证据 | `EVIDENCE-01`、`EVIDENCE-02` | `TASK-02` |
| `FEAS-03` | 9 条未达只读 B 层接口可由路由、鉴权、样本或动态签名解释 | 任务级 | L1 只读 | 历史阻断登记与 `EXT-001` 路由、鉴权、签名源码核对 | 只读证据 | `EVIDENCE-03` | `TASK-03` |
| `FEAS-04` | 执行节点 `task-runner:8000` 可用无业务凭据四段探针区分 H4 与 H1 | 方向级 | L1 本机加节点请求单 | 本机 9 域名 L1 探针与节点侧探针请求单 | 受限：`GAP-NODE-PROBE-01`；本机解析到 `198.18.0.x` fake-IP，只证明本机侧 | `EVIDENCE-05` | `TASK-02`、`TASK-05` |
| `FEAS-05` | `100032` 没有只读查询端点，当前开关值只能由进程或日志证据确认 | 任务级 | L1 只读 | `EXT-001` 的 `debug.go` 与 `zapWrapper.go` 源码检索 | 只读证据 | `EVIDENCE-04` | `TASK-04` |
| `FEAS-06` | 平台环境清单可从只读接口回读 | 任务级 | L1 只读尝试 | 环境列表候选端点回读 | 受限：`GAP-ENV-REREAD-01`；候选端点返回 500 或 not found，以来源文档与报告环境名交叉印证 | `EVIDENCE-01` | `TASK-01` |

### 本机 L1 四段探针结果

本轮对 9 个上游域名的根路径执行 DNS、TCP、TLS、TTFB 四段探测，退出码 0。全部域名解析到 `198.18.0.x` 地址段，属于本机代理 fake-IP，只能证明本机侧可达，不能作为节点侧 `task-runner:8000` 的证据。

| 域名 | 解析 IP | DNS | TCP | TLS | TTFB | HTTP 状态 | 证据边界 |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `api-v2.swaps.xyz` | `198.18.0.175` | 9.4ms | 10.6ms | TLSv1.3 91.0ms | 468.3ms | 200 OK | 仅本机 L1，不作节点证据 |
| `1click.chaindefuser.com` | `198.18.0.176` | 1.0ms | 0.6ms | TLSv1.3 98.1ms | 499.0ms | 200 OK | 仅本机 L1，不作节点证据 |
| `api.y-not.io` | `198.18.0.177` | 1.4ms | 17.3ms | TLSv1.3 86.3ms | 272.2ms | 404 Not Found | 仅本机 L1，根路径 404 不等于接口路径不可用 |
| `api.n.exchange` | `198.18.0.178` | 1.3ms | 16.5ms | TLSv1.3 79.0ms | 367.0ms | 302 Found | 仅本机 L1，不作节点证据 |
| `api.changenow.io` | `198.18.0.179` | 2.8ms | 20.4ms | TLSv1.3 96.2ms | 123.0ms | 414 URI Too Long | 仅本机 L1，根路径状态不作为接口判定 |
| `exolix.com` | `198.18.0.180` | 2.3ms | 15.3ms | TLSv1.3 87.5ms | 303.0ms | 200 OK | 仅本机 L1，不作节点证据 |
| `api.simpleswap.io` | `198.18.0.181` | 1.8ms | 19.6ms | TLSv1.3 83.8ms | 119.4ms | 403 Forbidden | 仅本机 L1，不作节点证据 |
| `api.swapkit.dev` | `198.18.0.182` | 2.0ms | 15.9ms | TLSv1.3 80.8ms | 192.9ms | 404 Not Found | 仅本机 L1，不作节点证据 |
| `www.swftc.info` | `198.18.0.183` | 2.2ms | 18.8ms | TLSv1.2 338.4ms | 2228.6ms | 404 Not Found | 仅本机 L1，不作节点证据 |

### 节点侧四段探针请求单

- 执行角色与入口：由环境负责人在执行节点 `task-runner:8000` 上执行；对应环境 ID 为 `1776321782690390016`，环境名为 `服务商上游目录（local）`。当前会话未获得节点登录授权与通道，不尝试登录或猜测凭据。
- 探测对象：`api-v2.swaps.xyz`、`1click.chaindefuser.com`、`api.y-not.io`、`api.n.exchange`、`api.changenow.io`、`exolix.com`、`api.simpleswap.io`、`api.swapkit.dev`、`www.swftc.info`。
- 四段步骤：第一步记录节点 DNS 配置并解析目标域名；第二步对 443 端口建立 TCP 连接并记录耗时；第三步完成 TLS 握手与 SNI 记录协议版本与耗时；第四步发送不带业务凭据的 `HEAD /` 或 `GET /` 并记录 TTFB 与 HTTP 状态。单段超时建议 10 秒，超时或重置须记录具体阶段与错误文本。
- 节点侧同时检查项：`/etc/resolv.conf` 内容摘要、代理环境变量名称、出口防火墙与路由表、到目标 IP 的连通性；只记录配置名称、规则摘要和地址段，不记录任何业务凭据或密钥。
- 裁决映射：DNS、TCP、TLS 超时或重置归 H4；收到 HTTP 401、403、400、422 归 H2；收到 HTTP 404、5xx 或上游不可用归 H1；节点可建立连接且收到 2xx 时，14 条失败不再归 H4，继续检查平台接口路径、鉴权与配置。
- 回传格式：每个域名返回节点名、时间戳、DNS 毫秒与解析 IP、TCP 毫秒、TLS 毫秒、TTFB 毫秒、HTTP 状态、错误文本；回传结果写入 `EVIDENCE-02` 与 `EVIDENCE-05`，并在复验前回写本计划。

## 回滚与停止条件

- `ROLLBACK-01`：清理本会话生成的临时脚本、OpenAPI 快照与临时目录文件；关闭本会话浏览器标签组；停止本会话后台任务；不关闭用户既有浏览器标签页，不删除或改写其他会话文件。
- `ROLLBACK-02`：本周期不发起平台写请求。如果只读操作中意外出现写结果、状态变化或权限越界，立即停止后续请求，记录计划用例、报告 ID、时间与请求目标，不重放请求，不执行恢复动作，交用户与环境负责人处理。
- `ROLLBACK-03`：文档收口如出现闸门失败或行尾漂移，只修正本周期新增计划文档、6-review 记录与 `PROJECT_CURRENT.md` 顶部交接段；其他会话未提交改动不整理、不回退、不覆盖。
- 停止条件一：任一精确命令退出码非 0、断言不成立、依赖不可用、数据不符合前置、计划落点不存在或出现安全与数据损坏风险。
- 停止条件二：`TEST-01` 计数不等于 51、`TEST-03` 统计字段与基线不符、`TEST-04` 的 `EXT-001` 提交漂移或符号缺失。
- 停止条件三：节点侧探针需要登录授权或凭据、环境清单接口持续返回 500、`100032` 状态无法只读确认；对应登记 `GAP-NODE-PROBE-01`、`GAP-ENV-REREAD-01`、`GAP-100032-STATE-01`，不扩大获取范围。
- 停止条件四：任何写候选被误调用、需要恢复 `100022`、`100021`、`100029`、`100030` 或 `100032`、需要修改平台阈值或删改用例；立即停止并等待用户当轮显式授权。
- 恢复路径：回到对应 `TASK-*` 与 `TEST-*`，补齐 `EVIDENCE-*` 与 `GAP-*` 证据，重新跑真实测试与闸门；未满足收口条件前不宣称完成。
- 当前 agent 最大推进边界：只读平台 REST、只读仓库 `EXT-001`、只读来源文档、在 `G:/tmp` 写临时只读脚本、更新本周期计划/风格回归记录与 `PROJECT_CURRENT.md` 顶部交接段；不登录节点、不执行写接口、不改平台配置、不新增或修改生产代码、不提交或推送 Git。

## 周期追踪矩阵

| `REQ-*` / `SRC-*` | `AC-*` | `TASK-*` | 文件与符号或区段 | `TEST-*` | `STYLE-*` | `EVIDENCE-*` | 闭环状态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `SRC-MSP-EXCHANGE-001`、`REQ-MSP-EXCHANGE-001` | `AC-01` | `TASK-01` | 本计划「统计基线与来源差异」；平台统计、用例分页、报告、脑图、资源池 | `TEST-01`、`TEST-03` | `STYLE-01` | `EVIDENCE-01` | 计划就绪，执行期回读 |
| `REQ-MSP-EXCHANGE-001` | `AC-02` | `TASK-02` | 本计划「14 条连接超时失败用例逐条矩阵」「周期可行性假设与探针」 | `TEST-02`、`TEST-03` | `STYLE-01` | `EVIDENCE-02`、`EVIDENCE-05` | 计划就绪，节点证据受限 |
| `REQ-MSP-EXCHANGE-001` | `AC-03` | `TASK-03` | 本计划「9 条未达只读 B 层接口逐条矩阵」；`EXT-001` 路由、鉴权、签名源码 | `TEST-04` | `STYLE-01` | `EVIDENCE-03` | 计划就绪 |
| `REQ-MSP-EXCHANGE-001` | `AC-04` | `TASK-04` | 本计划「30 条写候选只配置不执行边界与 100032 状态」；`GAP-100032-STATE-01` | `TEST-04`、`TEST-06` | `STYLE-01` | `EVIDENCE-04` | 计划就绪 |
| `REQ-MSP-EXCHANGE-001` | `AC-05` | `TASK-05` | 本计划「真实测试与断言」「执行附录」 | `TEST-01`、`TEST-02`、`TEST-03`、`TEST-04`、`TEST-05`、`TEST-06`、`TEST-07` | `STYLE-02` | `EVIDENCE-05` | 计划就绪 |
| `REQ-MSP-EXCHANGE-001` | `AC-06` | `TASK-05` | 本计划「自审结论」「追踪附录」「跨项目经验沉淀落点」；`PROJECT_CURRENT.md` 顶部交接段；6-review 记录 | `TEST-05`、`TEST-06`、`TEST-07`、`TEST-08`、`TEST-09` | `STYLE-02` | `EVIDENCE-06`、`EVIDENCE-07` | 计划就绪 |

## 自审结论

- 每个任务是否只承载一个目标：是。`TASK-01` 只冻结基线，`TASK-02` 只裁决 14 条失败，`TASK-03` 只处理 9 条未达只读，`TASK-04` 只收口 30 条写候选与 `100032` 边界，`TASK-05` 只做复验、文档闸门与交接。
- 是否按实现、真实测试、6-review 风格回归逐个闭环：是。每个任务均绑定 `TEST-*` 与 `EVIDENCE-*`；文档收口顺序为 `TEST-05`、`TEST-06`、`TEST-07`、`TEST-08`、`TEST-09`，6-review 记录独立落盘并过 `style_regression`。
- 本周期 `FEAS-*` 是否完整且方向级假设均有证据：是。`FEAS-01`、`FEAS-02`、`FEAS-03`、`FEAS-05` 有只读证据；`FEAS-04` 与 `FEAS-06` 按受限登记 GAP，未把本机代理探针当作节点证据。
- 是否存在含混的落点或模糊表达：否。工程分歧按满足目标与验收、最小可逆、有证据、守住红线裁决；仅有 GAP 中的环境变化项，均写明解除条件、责任角色与影响。
- 图形、表格和正文是否一致：是。两张 Mermaid 图分别表达周期门禁与四类假设裁决；表格列出的 14 条失败、9 条只读、30 条写候选与两张图口径一致。

### 反方批判

反方观点：本机对 9 个上游域名的 L1 探针全部成功建立 DNS、TCP、TLS 并获得 HTTP 响应，因此可以把 14 条连接超时直接判为上游接口故障，或者认为参数与鉴权没有问题。反方批判：该推论不成立。第一，9 个域名全部解析到 `198.18.0.175` 至 `198.18.0.183` 的 fake-IP 代理网段，探测结果只证明本机侧经代理可达，不能证明执行节点 `task-runner:8000` 的 DNS、代理与出口防火墙可达。第二，14 条平台报告均为 `ConnectTimeoutException` 且没有 HTTP 响应，耗时命中 60 秒乘 4 或 60 秒乘 6 的重试档，符合节点侧建连超时特征，不能据此证明参数或鉴权正确。第三，上游接口故障需要节点侧收到 404、5xx 或上游不可用响应才能归 H1，当前缺该证据。因此保留 H4 为主假设，同时把 H1 作为节点返回 HTTP 后的互斥归类；在节点四段探针回传前不宣称 14 条已定位为上游故障。

反方观点二：9 条未达只读 B 层接口中多数曾经返回 200 或 404，可以统一按上游问题处理。反方批判：不成立。`100005`、`100016` 是内部 HMAC 与路径参数签名问题，`100017`、`100060` 缺真实订单样本，`100018` 命中风控，`100074` 缺伙伴 MD5 鉴权头，`100083` 缺 RSA-SHA256 动态签名，只有 `100035` 与 `100123` 属于路由未注册或版本路径问题；统一归上游会掩盖可复验的鉴权与样本落点。

### 工程取舍与自审结论

| 取舍项 | 备选方案 | 裁决 | 依据 | 风险与登记 |
| --- | --- | --- | --- | --- |
| 平台现查与来源文档冲突 | 沿用来源文档或采用平台现查 | 采用平台现查，来源文档只作差异对照 | 平台统计、用例分页与报告同源回读可复现 | 登记 `GAP-SOURCE-DRIFT-01`，不改来源文档 |
| 14 条失败裁决 | 直接判上游故障或直接判鉴权正确 | 排除 H2、H3，保留 H4 主假设与 H1 反向分支 | 超时发生在 TCP 建连阶段且无 HTTP 响应；本机代理探针不能替代节点证据 | 登记 `GAP-NODE-PROBE-01` |
| 9 条只读复验 | 把 C 层直连成功计入完成或统一归上游 | 区分 A 层、只读 B 层与 C 层，C 层不计入 B 层 | 只读 B 层要求平台内执行并取得成功报告 | 按每条主假设登记修复落点与复验门槛 |
| 写候选与开关 | 调用恢复接口或在复验中顺带执行 | 30 条全部只配置不执行，`100032` 不翻转不恢复 | 写操作红线与用户显式边界；开关状态无只读端点 | 登记 `GAP-100032-STATE-01` |
| 环境清单回读失败 | 猜测其他端点或改写环境 | 停止扩展端点，采用来源文档与报告环境名交叉印证 | 四个候选端点均返回 500 或 not found，继续猜测会引入无依据结论 | 登记 `GAP-ENV-REREAD-01` |
| 计划门禁参考文件缺失 | 引用不存在的参考文件或跳过自检 | 按 `planning-rules/SKILL.md` 与实施周期模板人工核对，并运行可用机器闸门 | `planning-rules/references/plan-output-gate.md` 在本仓库不存在 | 登记 `GAP-PLAN-GATE-REF-01` |
| 知识库沉淀与仓库改动清单的边界 | 把跨项目方法论沉淀进知识库后，是否同步追加仓库内 `PROJECT_HISTORY.md` 与 `PROJECT_MEMORY.md` | 知识库笔记照常写入；仓库内 `PROJECT_HISTORY.md` 与 `PROJECT_MEMORY.md` 本轮不动 | 本周期改动清单已锁定为计划文档、6-review 记录、测试主文档与 `PROJECT_CURRENT.md` 顶部交接段四个文件，新增仓库内文件会让实际差异与契约不符；跨项目经验本身已由知识库笔记承载 | 知识库沉淀落点见「跨项目经验沉淀落点」；若后续需要仓库历史补写，须先取得改动清单扩展授权 |
| 测试主文档测试项编号 | 沿用 `TEST-01` 至 `TEST-08` 或新增 `TEST-09` | 新增 `TEST-09` 并同步摘要口径由八项改为九项 | 知识库沉淀校验是真实执行的门禁动作，纳入测试项才满足「每层记录命令、退出码与汇总行」；编号不同步会造成正文与汇总表自相矛盾 | 已在测试主文档汇总表、逐项证据段与追踪附录同步 `TEST-01` 至 `TEST-09` |

### GAP 与阻断交接

| GAP ID | 事项 | 当前证据 | 影响 | 解除条件与责任角色 | 关联任务 |
| --- | --- | --- | --- | --- | --- |
| `GAP-NODE-PROBE-01` | 无 `task-runner:8000` 节点登录授权与通道 | 本机 9 域名 L1 探针全部解析到 `198.18.0.x`，只证明本机侧；平台报告为连接超时 | 14 条失败只能在 H4 与 H1 之间保留互斥判据，不能落单一最终类别 | 环境负责人在执行节点执行无业务凭据四段探针并回传结果；或提供节点 DNS、代理、防火墙排查记录 | `TASK-02`、`TASK-05` |
| `GAP-ENV-REREAD-01` | 环境列表接口本轮回读失败 | `GET /test/environment/list/...` 返回 500；`/api/test/env-list` 返回 500；`/api/test/environment/get/...` 返回 500；UI 环境页返回 not found | 环境清单只能以来源文档与报告环境名交叉印证 | 环境负责人提供平台环境列表只读导出，或修复只读端点后由接手人回读 | `TASK-01` |
| `GAP-100032-STATE-01` | `100032` 翻转后全局 debug 开关当前值无法只读确认 | `internal/controller/v1/debug.go:262-263` 仅翻转；`:265` 返回当前值；`utils/log/zapWrapper.go:42` 默认 false；无只读查询端点 | 当前日志级别状态不确定；禁止翻转或恢复 | 环境负责人只读检查服务进程启动时间、日志或配置；或审计调用记录；如确需恢复须用户单独授权写操作 | `TASK-04` |
| `GAP-PLAN-GATE-REF-01` | `planning-rules/references/plan-output-gate.md` 在本仓库不存在 | 文件检索无命中 | 计划门禁参考只能按 `planning-rules/SKILL.md` 与实施周期模板人工核对 | 规则维护者补齐参考文件后，由接手人按新参考复核本计划 | `TASK-05` |
| `GAP-SOURCE-DRIFT-01` | 来源文档状态与 11 条报告记录同平台现查不同 | 来源文档记 `UNDERWAY`，平台现查 `COMPLETED`；9 条失败报告 ID 与 2 条成功样本报告 ID、耗时或大小不同 | 若沿用来源文档会得到过期证据 | 以本计划差异表与平台现查为准；不改来源文档，由来源文档维护者在后续迭代更新 | `TASK-01` |
| `GAP-EXT-REPORTROUTE-01` | 来源文档与早期记录写 `internal/router/v1/reportMsg.go`，实际不存在 | `EXT-001` 的 `internal/router/v1/exchange.go:53` 为 `/reportMsg`，控制器位于 `internal/controller/v1/reportMsg.go` | 路径引用错误会导致落点核对失败 | 以本计划 `EXT-001` 引用表与源码检索结果为准，不修改 `EXT-001` | `TASK-03`、`TASK-04` |

### 落盘闸门自检表

| 闸门 | 精确命令 | 通过判据 | 本轮执行结果 |
| --- | --- | --- | --- |
| 计划就绪 | `python -X utf8 planning-rules/scripts/check_plan_readiness.py doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md --tier full --explain` | 首行 `PLAN READINESS: READY`，退出码 0 | 已执行：`PLAN READINESS: READY (tier=full)`，九项全 OK，退出码 0 |
| 工程文档实施周期 | `python -X utf8 delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --doc doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md --root .` | `valid=true`、`status=PASS`、`errors=[]`、退出码 0 | 已执行：`valid=true`、`status=PASS`、`errors=[]`、退出码 0 |
| 风格回归 | `python -X utf8 delivery-rules/scripts/validate_engineering_docs.py --profile style_regression --doc doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md --root .` | `valid=true`、`status=PASS`、`errors=[]`、退出码 0 | 已执行：`valid=true`、`status=PASS`、`errors=[]`、退出码 0，风格结论唯一一处 |
| 测试记录档 | `python -X utf8 delivery-rules/scripts/validate_engineering_docs.py --profile test --doc doc/5-tests/2026-12-16_151500_MeterSphere-exchange低通过率复验测试记录.md --root .` | `valid=true`、`status=PASS`、`errors=[]`、退出码 0 | 已执行：`valid=true`、`status=PASS`、`errors=[]`、退出码 0；首次执行暴露 `appendix_policy` 缺失、白话摘要缺「范围」、图片资产决策未显式三项，补齐后复跑通过 |
| 中文标点 | `python -X utf8 delivery-rules/scripts/check_punctuation.py --lang zh doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md`、同脚本校验 6-review 记录与测试主文档 | 三次均 `punctuation: ok`、退出码 0 | 已执行：三份文档均 `punctuation: ok`，退出码 0 |
| 测试污染扫描 | `python -X utf8 test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` | `POLLUTION: PASS`、退出码 0 | 已执行：扫描生产文件 4 个、命中 0 条，`POLLUTION: PASS`，退出码 0 |
| 函数头检查 | `python -X utf8 code-conventions-rules/scripts/check_function_header.py --root . --diff-only` | `HEADER: PASS`、退出码 0 | 已执行：扫描文件 7 个，PASS 33、INVALID 0、MISSING 0，`HEADER: PASS`，退出码 0 |
| 硬编码常量检查 | `python -X utf8 code-conventions-rules/scripts/check_hardcode_constants.py --root . --diff-only` | `HARDCODE: PASS`、退出码 0 | 已执行：扫描文件 27 个、违例 0 处，`HARDCODE: PASS`，退出码 0 |
| 聚合代码规则闸门 | `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only` | `CODE RULES GATE: PASS`、退出码 0 | 已执行：`HEADER`、`HARDCODE`、`DICTIONARY` 均 PASS，`PLACEMENT` 因仓库无代码项目构建标记判为 SKIP，`CODE RULES GATE: PASS`，退出码 0 |
| 编译闸门适用性 | 按 `git-collaboration-rules/references/baseline-compile-gate.md` 判定仓库根构建标记 | 命中 `go.mod`、`Cargo.toml`、`tsconfig.json`、`pyproject.toml`、`setup.py` 或含 `build` 脚本的 `package.json` 才执行编译 | 本轮不适用，原因是仓库根实测无 `go.mod`、`Cargo.toml`、`tsconfig.json`、`pyproject.toml`、`setup.py`；`package.json` 仅含 `devDependencies` 的 `@mermaid-js/mermaid-cli`，无 `scripts` 字段、无 `build` 脚本，故本仓库无编译闸门 |
| 临时产物清理 | `rm -f G:/tmp/msp_probe_20261216.py G:/tmp/msp_openapi_1.json` 至 `G:/tmp/msp_openapi_6.json G:/tmp/msp_probe_out.json` 后回读 `ls G:/tmp/msp_*` | 回读报不存在 | 已执行：删除后回读 `ls: cannot access 'G:/tmp/msp_*': No such file or directory`，退出码 2；探针脚本全文已内嵌测试主文档追踪附录并从文档重建复跑成功，重建产物同样已删除 |
| 浏览器与后台任务收尾 | 关闭本会话工作标签后回读标签组与后台任务清单 | 工作标签关闭、用户既有标签页保留、无运行中后台任务 | 已执行：工作标签 1140006360 已关闭，标签组折叠保留用户原平台页 1140006351；后台任务清单返回 `No local background tasks in this session.` |
| 知识库沉淀校验 | `python -X utf8 knowledge-flow/scripts/knowledge_index.py check`、`python -X utf8 knowledge-flow/scripts/audit_vault_knowledge.py --json` | 新增笔记无死链、无未挂载、不新增违规项 | 已执行：新增 `20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md` 并挂载到 `30-MOCs/研发流程与Skill治理-MOC (1).md`；`check` 的违规数与本轮写入前基线同为 10（本轮新增 0）、死链 0、本笔记不在未挂载清单；`query --keyword 低通过率` 命中该笔记；巡检的冲突候选组不含本笔记 |

### 跨会话交接结论

新会话接手第一步：读取 `AGENTS.md`、`PROJECT_CURRENT.md`、本计划文档与 6-review 记录，确认主仓库 HEAD 仍为 `847b3174ac6f23855d5b7b3cfa32ced150ce3df7`，`EXT-001` HEAD 仍为 `303889b6b212e0a773cdfea975b98d56d0aac107`，然后按 `GAP-NODE-PROBE-01` 检查节点证据是否已回传。若节点证据已回传，先按 14 条逐条矩阵把 H4 与 H1 落成单一类别，再进入 `TASK-05` 复验；若未回传，保持只读计划状态，不自行登录节点、不调用写候选、不翻转 `100032`。

## 执行附录

### 本地环境与命令

- 主仓库：`G:/home/luode/luode-skills`，分支 `main`，基线提交 `847b3174ac6f23855d5b7b3cfa32ced150ce3df7`；本周期新增文件仅为计划文档与 6-review 记录，并更新 `PROJECT_CURRENT.md` 顶部交接段，不触碰其他会话改动。
- 外部只读仓库：`G:/home/luode/EllipalFinance-go`，分支 `dev`，基线提交 `303889b6b212e0a773cdfea975b98d56d0aac107`；只执行 `git rev-parse` 与 `git grep` 只读命令，不写文件、不切分支、不提交。
- 平台入口：`https://192.168.2.18:19446`；项目 `1776279657651150848`；组织 `1774829281554931712`；测试计划 `1783560125434126336`；界面显示 ID `100001`；一级分类 `1783560125434126339`；上游测试点 `1784895344867155969`；内部测试点 `1784895344867155968`；资源池 `100001100001` 指向 `task-runner:8000`。
- 只读平台请求：`POST /test-plan/statistics`、`POST /test-plan/api/case/page`、`GET /test-plan/mind/data/{planId}`、`POST /api/definition/page`、`GET /api/definition/get-detail/{defId}`、`GET /api/case/get-detail/{apiCaseId}`、`GET /test-plan/api/case/report/get/{reportId}`、`GET /project/task-center/resource-pool/options`。请求头只使用同源会话必需的 `X-AUTH-TOKEN`、`CSRF-TOKEN`、`ORGANIZATION`、`PROJECT`、`Content-Type`，值不写入文档或日志。
- 只读定义同步命令：`python -X utf8 backend-rules/scripts/metersphere_client.py --profile exchange selftest`；6 页 OpenAPI 读取命令见 `TEST-01`。
- 本机四段探针：当前轮执行 `python -X utf8 G:/tmp/msp_probe_20261216.py`，退出码 0；脚本为临时文件且在收口时删除，删除前不写入任何凭据或请求头值；脚本全文已内嵌 `doc/5-tests/2026-12-16_151500_MeterSphere-exchange低通过率复验测试记录.md` 追踪附录「本机 L1 四段探针脚本全文」，接手人可按该节重建临时文件复跑。
- 数据库：本周期未连接任何数据库，无 SQL 执行，也无写库操作；凭据文件只作存在性确认，内容不读取、不回显、不写入文档。

### 证据与接口报文登记

- 统计基线：`status=COMPLETED`、`passThreshold=100.00`、`passRate=72.55`、`executeRate=100.00`、`successCount=37`、`errorCount=14`、`fakeErrorCount=0`、`blockCount=0`、`pendingCount=0`、`caseTotal=51`、`apiCaseCount=51`、`pass=false`。
- 14 条失败报告：异常均为 `ConnectTimeoutException`，`successCount=0`、`errorCount=1`、`execStatus=COMPLETED`、`environmentName=服务商上游目录（local）`；报告 ID、耗时、响应大小与头名称长度见逐条事实表。
- 9 条未达只读 B 层：内部鉴权与路径参数问题 2 条，业务样本或参数问题 3 条，路由未注册 2 条，业务或上游客观阻断 2 条；修复落点与复验门槛见逐条矩阵。
- 30 条写候选：9 条历史成功返回、11 条历史被拦下、10 条历史从未发起；历史影响包含幂等同值写入 1 条、全局状态翻转 1 条、外部通道 2 条、纯日志 1 条、缓存刷新 1 条、其余无数据变更；本周期写请求执行数为 0。
- 敏感信息登记：第三方上游 API Key、1Click 请求头、内部鉴权头、伙伴密钥与 RSA 私钥只登记头名称、长度与指代，不登记原值；需要取用时按 `knowledge-flow` 凭据路由查 `D:/谷歌云盘/知识库/60-Secrets/_SECRETS_INDEX.md`，凭据文件为 `D:/谷歌云盘/知识库/60-Secrets/apitoken--metersphere--exchange.env` 与项目自身配置。
- 证据边界：本机探针全部解析到 `198.18.0.0/16` fake-IP，只能作 L1 本机侧记录；平台内报告只证明平台侧执行结果，不证明本机直连成功；C 层直连成功不计入只读 B 层。

### 跨项目经验沉淀落点

- 知识库根目录：`D:/谷歌云盘/知识库`；本周期命中的沉淀硬信号为「发现工具与 API 的非直觉行为或陷阱」（内部 REST 缺会话头时返回 HTTP 200 的前端 HTML 壳、请求头数组键名与值字段名不同、请求体定义藏在嵌套字段）与「形成可迁移的判断方法」（只读归因的证据边界与受限收口判据）。
- 新增笔记：`20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md`；挂载 MOC：`30-MOCs/研发流程与Skill治理-MOC (1).md`；三态判定为「补充」，理由是写入前按 `MeterSphere`、低通过率、接口测试等检索词查询无同主题近似笔记，既有 `上游出站接口接入apifox的环境与鉴权陷阱` 覆盖的是 apifox CLI 与上游接入，不覆盖平台内部 REST 归因判据。
- 凭据处理：笔记只登记平台地址与 API Key 的指代 `<见 60-Secrets/apitoken--metersphere--exchange.env>`，未写入任何凭据原值。

### 清理与回滚顺序

1. 执行 `TEST-05`、`TEST-06`、`TEST-07` 并回填退出码与结果；若有失败，先修复文档后重跑，不进入下一步。
2. 执行 `TEST-08` 删除 `G:/tmp/msp_probe_20261216.py`、`G:/tmp/msp_openapi_1.json` 至 `G:/tmp/msp_openapi_6.json`、`G:/tmp/msp_probe_out.json`，回读 `ls G:/tmp/msp_*` 确认不存在。
3. 调用浏览器组关闭动作关闭本会话标签组，不关闭用户既有标签页；回读后台任务清单确认无运行中任务。
4. 回读 `PROJECT_CURRENT.md` 字节与差异，确认顶部交接段已写入、CRLF 保留、其他会话改动完整；再回读计划文档与 6-review 记录确认无残留占位符与敏感值。
5. 如中途触发 `ROLLBACK-02` 或停止条件，按 `ROLLBACK-01` 至 `ROLLBACK-03` 恢复本会话产物，记录 GAP 与证据，不继续扩大执行范围。

## 追踪附录

### 稳定 ID 与证据台账

- 来源与需求：`SRC-MSP-EXCHANGE-001` 对应来源验收文档 `2026-12-15_110257_MeterSphere_exchange接口执行验收.md`；`REQ-MSP-EXCHANGE-001` 对应低通过率归因与复验需求；`CYCLE-01` 为本实施周期。
- 验收：`AC-01` 基线差异，`AC-02` 14 条失败四类假设，`AC-03` 9 条只读未达，`AC-04` 30 条写候选与 `100032` 边界，`AC-05` 真实测试与证据，`AC-06` 文档闸门、风格回归、交接与清理。
- 任务与测试：`TASK-01` 至 `TASK-05` 对应 `TEST-01` 至 `TEST-09`；测试命令、断言、失败预期与清理见「真实测试与断言」。

| 证据 ID | 证据内容 | 落点 | 关联任务与测试 |
| --- | --- | --- | --- |
| `EVIDENCE-01` | 平台统计、51 条用例、报告与定义现查基线及来源差异 | 本计划「统计基线与来源差异」；平台只读报告缓存不落盘 | `TASK-01`、`TEST-01`、`TEST-03` |
| `EVIDENCE-02` | 14 条连接超时失败逐条事实、四类假设判据与节点探针请求单 | 本计划「14 条连接超时失败用例逐条矩阵」「节点侧四段探针请求单」 | `TASK-02`、`TEST-02`、`TEST-03` |
| `EVIDENCE-03` | 9 条未达只读 B 层逐条事实、修复落点与复验门槛 | 本计划「9 条未达只读 B 层接口逐条矩阵」 | `TASK-03`、`TEST-04` |
| `EVIDENCE-04` | 30 条写候选清单、分组计数与 `100032` 状态不确定性 | 本计划「30 条写候选只配置不执行边界与 100032 状态」 | `TASK-04`、`TEST-04`、`TEST-06` |
| `EVIDENCE-05` | 本机 9 域名 L1 探针结果、节点侧探针请求单与真实测试映射 | 本计划「本机 L1 四段探针结果」「真实测试与断言」 | `TASK-02`、`TASK-05`、`TEST-02`、`TEST-05` |
| `EVIDENCE-06` | 文档闸门、风格回归、交接段与清理回读结果 | 本计划「落盘闸门自检表」、6-review 记录、`PROJECT_CURRENT.md` 顶部交接段 | `TASK-05`、`TEST-05`、`TEST-06`、`TEST-07`、`TEST-08` |
| `EVIDENCE-07` | 跨项目可复用方法论按 `knowledge-flow` 沉淀并通过索引校验的结果 | 本计划「跨项目经验沉淀落点」与「落盘闸门自检表」的知识库沉淀校验行；知识库 `20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md` | `TASK-05`、`TEST-09` |

### 附录维护规则

- 执行附录与追踪附录保持连续且位于文档末尾，后续不得在追踪附录后新增业务章节；新增证据写入证据台账并回指「周期追踪矩阵」。
- 同一来源对象的后续迭代在本计划内递增版本号，不新建平行同义计划；来源文档差异与 GAP 持续保留，直到证据闭环。
- 本文档所有稳定 ID 在中文语境中以空格或反引号包围；机器可读定位为 `doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md`、`doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md` 与 `PROJECT_CURRENT.md` 顶部交接段。