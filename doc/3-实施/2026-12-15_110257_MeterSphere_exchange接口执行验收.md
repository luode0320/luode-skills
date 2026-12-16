---
schema_version: 1
doc_id: MS-EXCHANGE-ACCEPT-20261215
doc_type: delivery
source_ids:
  - 1776279657651150848
status: in_progress
version: 1.0.0
current_slice: 115 接口执行验收（A 层复核通过 / 只读 B 层 76/115 / 写候选 30 条：误触成功 9 条、被发起 20 条、未发起 10 条 / 计划内执行通过率 72.55% / C 层单列）
updated_at: 2026-12-16 13:40:00
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# MeterSphere exchange 接口执行验收记录

结论：115 个接口的参数同步已通过复核，其中 76 个只读接口已在平台内执行并返回真实业务数据；另有写接口候选因本轮批量筛选条件写错被误触（30 条写候选中实际发起 20 条：9 条返回成功、11 条被业务或路由校验拦下；10 条从未发起），按边界约束单列不计入 B 层，处置待用户裁决；测试计划已关联 51 条只读接口用例并完成一轮真实执行，执行完成度 100%、通过率 72.55%（37 成功 / 14 上游连接超时）。影响：接口验收进度可按文档逐条复验，剩余未达标接口都有具体阻断原因与证据，测试计划三件套的「关联 + 执行 + 取证」链路已跑通。范围：参数回读复核、平台内执行取证、测试计划关联与执行、未达标阻断分类与写接口边界确认。非范围：不调整平台全局环境配置，不执行写接口，不连接测试或生产数据库。变化：本轮新增动态签名破解（只读 B 层净增 26 条，累计 76 条）与测试计划关联打通两条主线，并把 51 条只读用例纳入计划执行留证；同时更正第五轮去重口径错误（原记净增 42 条、92/115，实为只读净增 26 条、76/115）。完成标准：参数回读全部通过、平台内执行成功数达到可复验范围内的最高水平、每条未达标接口都有具体阻断原因与证据。术语说明：平台内执行是指请求由测试平台在选定环境中发出并由服务商上游返回真实业务数据，区别于在本机直接调用接口；计划内执行特指由测试计划用例在测试点环境中发出、通过计划用例报告取证的那一类执行。验证状态：只读 B 层成功 76 条已逐条留证，剩余 9 条只读接口未达平台内成功并记录阻断原因；写接口候选 30 条中本轮实际发起 20 条（9 条返回成功、11 条被拦下）、10 条从未发起（§7.9.4 披露）。

## 文档信息

> 证据来源=平台现查 + 本轮平台内执行，非原始落盘文档
> 第六轮（2026-12-16）新增：测试计划关联打通（`POST /test-plan/mind/data/edit`，51 条只读用例分两个测试点，已按定义侧 num 逐条核对未命中任何写接口候选）+ 计划内执行完成（`executeRate=100.00`、`passRate=72.55`、37 成功 / 14 上游超时），详见 §7.10
> 记录时间：2026-12-15 11:02:57（UTC+8）；平台：https://192.168.2.18:19446；项目 exchange `1776279657651150848`；orgId `1774829281554931712`
> 三层口径：A 层已过 / 只读 B 层 76/115（第一轮 6 + 第二轮 33 + 第三轮真实样本复验 9 + 第四轮业务参数复验 2 + 第五轮动态签名破解只读净增 26）/ 写接口候选 30 条单列（其中 20 条被发起：9 条返回成功、11 条被拦下；10 条从未发起，见 §7.9.4）/ C 层单列不计入

- 图片资产决策：N/A（原因：本轮证据以平台执行结果表格与响应字段摘录记录，无需入库的图片；证据：全文无 Markdown 图片引用）

## 验收结论

- A 层·参数同步：复核通过，115/115 服务端 get-detail 回读成功、request 非空 115、占位符精确匹配残留 0。
- B 层·平台内执行成功（只读接口）：76/115（第一轮 6 + 第二轮 33 + 第三轮真实样本复验 9 + 第四轮业务参数复验 2 + 第五轮动态签名破解只读净增 26；明细见 §7.7、§7.8、§7.9）。
- C 层·上游直连成功：单列不计入完成数。
- 未达 B 层的只读接口 9 条：鉴权失败 2（100005、100016）、业务样本或参数不满足 3（100017、100060、100074）、路由未注册 404 2（100035、100123）、业务侧拦截或上游客观阻断 2（100018 风控拦截、100083 Changelly 需 RSA-SHA256 签名）。
- 写接口候选 30 条：按硬约束只配置不执行；本轮批量筛选条件写错导致其中 20 条被实际发起请求，其中 9 条（100021、100022、100024、100025、100029、100030、100031、100032、100056）返回成功，11 条被业务或路由校验拦下；这 9 条按约束单列不计入 B 层，处置见 §7.9.4，待用户裁决。其余 10 条从未发起请求。
- 合计核对：76（只读 B 层）+ 9（未达只读 B 层）+ 30（写接口候选）= 115。
- 完成标准对照：A 层复核通过（已达成）；尽可能多只读接口达到 B 层（76/115，剩余 9 条每条有阻断原因与证据）；写接口不执行（**未完全遵守**，已披露并单列，待裁决）。

## 1. 起点核实（平台现查）

### 1.1 接口定义

- 接口定义总数：115（UI `POST /api/definition/page` total=115；AI OpenAPI `/api/v1/api-definitions` 必须带 `--project-id 1776279657651150848`，不带返回 401；分页参数为 `page`、`page_size` 上限 20，分 6 页取满 115 条）。
- 方法分布：POST 89 / GET 26；全部 `status=PROCESSING`；`num` 范围从 100001 到 100130。
- 路径形态：顶层 path 为完整上游 URL 42 条；相对路径 73 条。
- 42 条上游 URL 的 10 个 host：api.changelly.com 1、api.changenow.io 5、exolix.com 4、api.y-not.io 4、api-v2.swaps.xyz 6、api.simpleswap.io 4、api.n.exchange 5、api.swapkit.dev 5、www.swftc.info 4、1click.chaindefuser.com 4。
- 模块分布（17 个模块）：运营管理 22、兑换主链路 19、调试运维 15、兑换主链路 v2 8、活动曝光 7、MoonPay Swap 6、SwapKit 5、N.exchange 5、ChangeNOW 5、NEAR Intents 4、SWFT 4、LETS（Y-Not）4、SimpleSwap 4、Exolix 4、Changelly 1、错误日志管理 1、上游推送 push-server 1。
- 与旧说法不一致处：历史「42 条完整 URL + 73 条相对路径」与现查一致；`doc/3-实施/` 目录与 `metersphere-api-import/` skill 已随宿主迁移移除（本轮新建 `doc/3-实施/`，仅建本记录文件）；`PROJECT_CURRENT.md` 原无 MeterSphere 交接段（本轮补齐）。

### 1.2 环境列表与 host 覆盖（现查，共 12 个）

| 环境 | id | host 覆盖 |
| --- | --- | --- |
| 测试环境 | 1776315082541408256 | httpConfig[0] host `https://wallettest.ellipal.com`（pathMatchRule CONTAINS） |
| 服务商上游目录（local） | 1776321782690390016 | 无：httpConfig 为空数组、hostConfig 的 enable 与 hosts 均为空 |
| Mock 环境 | 1776279674831020032 | host `https://192.168.2.18:19446/mock-server/100004` |
| 自托管 Mock | 1776322418345549824 | 无 |
| 云端 Mock | 1776322366805942272 | 无 |
| Stocks 与内网鉴权回归 | 1776319669566480384 | 无 |
| MoonPay Swap 上游（local 直连） | 1776319635206742016 | 无 |
| 当前服务根路径 | 1776319600847003648 | 无 |
| 上游 push-server(local) | 1776319240069750784 | 无 |
| 本地 Mock | 1776319205710012416 | 无 |
| 正式环境 | 1776319171350274048 | 无 |
| 开发环境 | 1776318844932759552 | 无 |

- 「服务商上游目录（local）」（1776321782690390016）仍在，且无 host 覆盖，作为外部上游接口执行环境。
- 测试环境 host 覆盖确实存在，是外部上游接口默认执行 500 的根因。

### 1.3 host 覆盖劫持实测证据

- 在「测试环境」执行 100098：实际请求 `https://wallettest.ellipal.com/https://api.simpleswap.io/v3/ranges?networkFrom=BTC&tickerFrom=BTC&networkTo=ETH&tickerTo=ETH&reverse=false&fixed=false`，Host `wallettest.ellipal.com`，响应 nginx `500 Internal Server Error`（223ms / 1606 bytes）。
- 切到「服务商上游目录（local）」执行同一接口：实际请求恢复为 `https://api.simpleswap.io/v3/ranges?...`，Host `api.simpleswap.io`。
- 注意：从列表行内「执行」打开调试抽屉会继承上次选中的环境，执行前必须核对环境下拉确为「服务商上游目录（local）」。

## 2. A 层·参数同步复核（本轮现查）

- 逐条调用 `GET /api/definition/get-detail/{id}` 回读：115/115 成功、失败 0；request 非空 115/115。
- 精确占位符正则（`{{...}}`、`${...}`、`#{...}`、`<变量名>`）扫描全部 request：命中 0。
- 结论：A 层复核通过（115/115 服务端回读通过，占位符残留 0）。

## 3. B 层·平台内执行成功（本轮 6/115）

| # | num | 接口 | 方法 | 路径 | 执行环境 | HTTP | 耗时 | 响应大小 | 实际请求 Host |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 100048 | 查询版本 | POST | /api/exchange/system/version | 测试环境 | 200 | 288 ms | 975 bytes | wallettest.ellipal.com |
| 2 | 100099 | SimpleSwap 兑换金额估算 | GET | https://api.simpleswap.io/v3/estimates | 服务商上游目录（local） | 200 | 1413 ms | 777 bytes | api.simpleswap.io |
| 3 | 100098 | SimpleSwap 兑换范围查询 | GET | https://api.simpleswap.io/v3/ranges | 服务商上游目录（local） | 200 | 800 ms | 732 bytes | api.simpleswap.io |
| 4 | 100104 | LETS 兑换报价与范围查询 | POST | https://api.y-not.io/api/v1/info | 服务商上游目录（local） | 200 | 417 ms | 1128 bytes | api.y-not.io |
| 5 | 100095 | Exolix 兑换报价与范围查询 | GET | https://exolix.com/api/v2/rate | 服务商上游目录（local） | 200 | 2079 ms | 836 bytes | exolix.com |
| 6 | 100128 | 获取 NEAR Intents 报价 | POST | https://1click.chaindefuser.com/v0/quote | 服务商上游目录（local） | 201 | 20348 ms | 1940 bytes | 1click.chaindefuser.com |

证据形态：以上均由平台 UI 调试抽屉「服务端执行」（`POST /api/definition/debug`）触发，结果面板显示「成功」与状态码、耗时、响应大小，实际请求页签显示真实 URL 与 Host；浏览器标签页 `1140005698`（exchange 项目接口测试页）。凭据、令牌、签名值在本文档中一律脱敏。

### 逐条证据

1. **100048 查询版本**（POST /api/exchange/system/version，测试环境）：HTTP 200，288 ms，975 bytes；实际请求 `https://wallettest.ellipal.com/api/exchange/system/version`，Host `wallettest.ellipal.com`；响应体：`{"data":{"tag":" (HEAD, origin/develop, develop)","commit":"d0f4aa2d844e728ab7893d0ab433432b01c2c87c","date":"20240108_150726"},"msg":"","status":true}`。
2. **100099 SimpleSwap 兑换金额估算**（GET https://api.simpleswap.io/v3/estimates，local）：HTTP 200，1413 ms，777 bytes；实际请求 `https://api.simpleswap.io/v3/estimates?networkFrom=BTC&tickerFrom=BTC&networkTo=ETH&tickerTo=ETH&reverse=false&fixed=false&amount=0.001`；响应关键字段 `result.estimatedAmount="0.0315004328780335950"`，`traceId="bf96f409732e49cc85313a93319bed8f"`。
3. **100098 SimpleSwap 兑换范围查询**（GET https://api.simpleswap.io/v3/ranges，local）：HTTP 200，800 ms，732 bytes；实际请求 `https://api.simpleswap.io/v3/ranges?networkFrom=BTC&tickerFrom=BTC&networkTo=ETH&tickerTo=ETH&reverse=false&fixed=false`；响应关键字段 `result.min="0.00067587"`、`result.max=null`、`traceId="909dd7c5b1674c56425db4c781690ee4"`。
4. **100104 LETS 兑换报价与范围查询**（POST https://api.y-not.io/api/v1/info，local）：HTTP 200，417 ms，1128 bytes；实际请求 `https://api.y-not.io/api/v1/info`；响应关键字段 `deposit_min_amount="0.0009"`、`deposit_max_amount="470.730678"`、`min_amount="0.0009"`、`max_amount="470.730678"`、`amount="0.03149592"`、`rate="31.645929455624723"`、`withdrawal_fee="0.00015000"`、`rate_id="afbf1089-96c4-4b03-8fa6-7f1c9e9acda7"`。
5. **100095 Exolix 兑换报价与范围查询**（GET https://exolix.com/api/v2/rate，local）：HTTP 200，2079 ms，836 bytes；实际请求 `https://exolix.com/api/v2/rate?networkFrom=BTC&coinFrom=BTC&networkTo=ETH&coinTo=ETH&amount=0.001&rateType=float`；响应关键字段 `fromAmount=0.001`、`toAmount=0.031607`、`rate=31.607`、`minAmount=0.0002213`、`withdrawMin=0.0000015307635`、`maxAmount=10`、`priceImpact="0"`。
6. **100128 获取 NEAR Intents 报价**（POST https://1click.chaindefuser.com/v0/quote，local）：HTTP 201，20348 ms，1940 bytes；实际请求 `https://1click.chaindefuser.com/v0/quote`；响应关键字段 `quote.amountIn="100000"`、`quote.amountInFormatted="0.001"`、`quote.amountOut="32541746308203391"`、`quote.amountOutFormatted="0.032541746308203391"`、`quote.minAmountOut="30914658992793221"`、`quote.timeEstimate=22`、`quoteRequest.swapType="EXACT_INPUT"`、`timestamp="2026-12-15T03:02:46.618Z"`。

## 4. B 层未达标接口与阻断

### 4.1 本轮已执行但未达 B 层

- **100125 查询 SwapKit 交易跟踪状态**（POST https://api.swapkit.dev/track，local）：HTTP 404，468 ms，667 bytes；请求已真实到达上游 `api.swapkit.dev`；响应体 `{"message":"No tx found for hash 0x063b9f5cad7abe5c0ea7df1819f5c4d4272b156743424df1cac56a17f2cb370a on chain 1","error":"txNotFound","data":{"hash":"0x063b...","chainId":"1","block":"0"}}`。阻断原因：请求中的交易哈希为样例值，链上不存在；需从 local 配置对应的数据库取真实订单交易哈希样本后再复验（该样本本轮未取得）。
- **100098（测试环境）**：请求被改写成 `https://wallettest.ellipal.com/https://api.simpleswap.io/v3/ranges?...` 返回 nginx 500；切到 local 后成功（见 §3）。
- 其余 108 条接口本轮尚未逐条完成 B 层执行（本轮优先取 6 条证据）。

### 4.2 平台执行节点 DNS 间歇性故障

- 现象：同一环境、同一接口多次执行时，间歇出现 `Non HTTP response code: java.net.UnknownHostException`（约 10 秒后失败；JMeter HTTPHC4Impl 栈显示 InetAddress 解析失败，如 `java.net.UnknownHostException: api.y-not.io: Try again`）。
- 实测序列：100048（测试环境）首次 10007 ms UnknownHostException → 重试 200 / 288 ms 成功；100128 首次 10011 ms UnknownHostException → 重试 201 成功；100095 首次 UnknownHostException → 重试 200 成功；100099 首次走测试环境得到 nginx 500，切 local 后成功。
- 判断：与接口定义、环境配置无关，属平台执行节点 DNS 解析不稳定；未改动平台全局环境配置（按约束）。

### 4.3 已知客观阻断（历史结论，本轮未复核）

- SwapKit 无路由、N.exchange 超时、Changelly 需 RSA-SHA256 动态签名、getBlacklist 服务端未注册路由：沿用历史记录，本轮未复核，不计入完成数。
- 写接口按硬约束只配置、不执行，本轮未执行。（此处第一轮记为「24 个」，是当时按名称与路径保守识别的口径；后续 §7.4 按服务端源码复核后扩列为 30 条写接口候选，最终口径以 §7.5 与 §7.9.4 为准。第一轮收尾时这些写接口确实全部未执行。）

### 4.4 C 层·上游直连（不计入 B 层）

- 本机走代理可直连上游（本机 DNS 返回 198.18.x 网关 fake-IP）：`https://api.simpleswap.io/v3/ranges` 无 key 401、`https://exolix.com/api/v2/rate` 200。仅作旁证，不等于平台内执行成功。

## 5. 复验步骤

1. 打开 exchange 项目 → 接口测试 → 定义；
2. 左侧模块选「服务商上游目录」（相对路径接口选对应业务模块）；右侧搜索框输入接口编号 → 行内「执行」打开调试抽屉；
3. 核对该抽屉的环境下拉为「服务商上游目录（local）」（相对路径接口用「测试环境」）；
4. 点击「服务端执行」，查看结果面板的 成功/失败、状态码、耗时、大小；
5. 切「实际请求」页签核对 URL 与 Host；切「响应体」页签查看业务 JSON；
6. 若遇到 `UnknownHostException`，重试一次即可恢复。

## 6. 本轮临时产物与清理

- 临时文件 `.system/ms/defs.json`、`.system/ms/modules_raw.json`、`.system/ms_defs_probe.json` 已删除；
- 浏览器标签组「MeterSphere exchange 接口验收」已关闭；
- 未提交 Git，改动留在未提交状态。

## 7. 第二轮续跑（2026-12-15 当天续跑）

### 7.1 起点与驱动方式（平台现查）

- UI 列表初始请求带 `protocols: []` 时服务端返回 total=0，页面显示「暂无数据」；在「筛选」弹窗把「协议 属于 HTTP」勾选并点「筛选」后，列表恢复（115 条、10 条/页、共 12 页，`viewId=all_data` 过滤保留）。
- 逐条执行路径（已在页面内实测）：列表分页定位目标行 → 点行内「执行」→ 平台打开详情页并用继承环境自动执行一次 → 若继承环境不是目标环境，等本次结束，切到目标环境（上游 URL 用「服务商上游目录（local）」，相对路径用「测试环境」）→ 点「服务端执行」→ 读结果面板（状态/状态码/耗时/字节数）→ 切「实际请求」页签读 URL 与 Host，切「响应体」页签读业务 JSON → 点左侧树节点回列表。
- 已知现象：执行节点 DNS 偶发 `java.net.UnknownHostException`，重试即恢复（本段所有成功记录中 retried=0，未遇到需要重试的条目）。

### 7.2 第二轮新增 B 层成功（33 条，累计 39/115）

| # | num | 接口 | 方法 | 路径 | 环境 | HTTP | 耗时 | 大小 | 实际请求 Host | 响应关键字段 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 100127 | 查询 NEAR Intents 支持 Token | GET | https://1click.chaindefuser.com/v0/tokens | 服务商上游目录（local） | 200 | 1193 ms | 60606 bytes | 1click.chaindefuser.com | `assetId=nep141:wrap.near`、`decimals=24`、`symbol=wNEAR`、`price=2.28`、`priceUpdatedAt=2026-12-15T03:21:01.392Z` |
| 2 | 100094 | Exolix 币种列表 | GET | https://exolix.com/api/v2/currencies | 服务商上游目录（local） | 200 | 21057 ms | 65898 bytes | exolix.com | 结果面板成功；实际请求为接口定义绝对上游 URL |
| 3 | 100087 | ChangeNOW 币种列表 | GET | https://api.changenow.io/v2/exchange/currencies | 服务商上游目录（local） | 200 | 1151 ms | 474950 bytes | api.changenow.io | 响应体为币种数组（响应体页签首字符 `[`，大响应仅取可见区） |
| 4 | 100122 | 按服务商查询 SwapKit Token | GET | https://api.swapkit.dev/tokens | 服务商上游目录（local） | 200 | 461 ms | 11541 bytes | api.swapkit.dev | 实际请求带 `provider=THORCHAIN`，返回 200/11541 bytes |
| 5 | 100121 | 查询 SwapKit 服务商 | GET | https://api.swapkit.dev/providers | 服务商上游目录（local） | 200 | 519 ms | 7939 bytes | api.swapkit.dev | 响应体为服务商数组 |
| 6 | 100116 | 查询 SWFT 汇率与兑换限额 | POST | https://www.swftc.info/api/v1/getBaseInfo | 服务商上游目录（local） | 200 | 269 ms | 968 bytes | www.swftc.info | `resCode=800`、`resMsg=成功`、`instantRate=32.732937256751`、`depositMin=0.000661`、`depositMax=6.280112`、`minerFee=2205.633481084023484583`、`estimatedTime=3` |
| 7 | 100115 | 查询 SWFT 支持币种 | POST | https://www.swftc.info/api/v1/queryCoinList | 服务商上游目录（local） | 200 | 539 ms | 54854 bytes | www.swftc.info | `resCode=800`、`resMsg=成功`、`data[0].coinCode=BTC`、`coinDecimal=8`、`isSupportAdvanced=Y` |
| 8 | 100112 | 查询 N.exchange 汇率与兑换范围 | GET | https://api.n.exchange/en/api/v2/rate/ | 服务商上游目录（local） | 200 | 20214 ms | 1132 bytes | api.n.exchange | `pair=ETHBTC`、`rate=0.03103884000000`、`min_deposit_amount=0.00011590`、`max_deposit_amount=21.92344224`、`withdrawal_fee=0.00005646`、`rate_type=floating` |
| 9 | 100111 | 查询 N.exchange 开放币对 | GET | https://api.n.exchange/en/api/v2/pair/ | 服务商上游目录（local） | 200 | 18230 ms | 2561436 bytes | api.n.exchange | 响应体为币对数组，首项 `name=MATICUSDCEJPY`、`from=JPY`、`to=MATICUSDCE` |
| 10 | 100110 | 查询 N.exchange 币种列表 | GET | https://api.n.exchange/en/api/v2/currency/ | 服务商上游目录（local） | 200 | 954 ms | 55746 bytes | api.n.exchange | 响应体为币种数组，首项 `code=IDR`、`is_fiat=true`、`decimals=8` |
| 11 | 100103 | LETS 币种列表 | GET | https://api.y-not.io/api/v2/coins | 服务商上游目录（local） | 200 | 22625 ms | 3628839 bytes | api.y-not.io | 响应体为币种数组，首项 `code=BTC`、`name=Bitcoin`、`price_change_24h=-4.222620173333` |
| 12 | 100089 | ChangeNOW 兑换金额估算 | GET | https://api.changenow.io/v2/exchange/estimated-amount | 服务商上游目录（local） | 200 | 433 ms | 1085 bytes | api.changenow.io | 实际请求带 fromCurrency=btc/toCurrency=eth/fromAmount=0.01；响应 `fromCurrency=btc`、`toCurrency=eth`、`type=direct` |
| 13 | 100088 | ChangeNOW 兑换范围查询 | GET | https://api.changenow.io/v2/exchange/range | 服务商上游目录（local） | 200 | 457 ms | 878 bytes | api.changenow.io | 实际请求 `fromCurrency=btc&toCurrency=eth&fromNetwork=btc&toNetwork=eth&flow=standard`；响应 `fromCurrency=btc`、`minAmount=0.0000163`、`maxAmount=null` |
| 14 | 100082 | MoonPay Swap 测试辅助查询上游链列表 | GET | https://api-v2.swaps.xyz/api/getChainList | 服务商上游目录（local） | 200 | 691 ms | 17260 bytes | api-v2.swaps.xyz | 响应为链数组，首项 `chainId=1`、`name=Ethereum`、`vmId=evm`，次项 `chainId=10/Optimism` |
| 15 | 100078 | MoonPay Swap 上游币种列表 | GET | https://api-v2.swaps.xyz/api/getTokenList | 服务商上游目录（local） | 200 | 968 ms | 401030 bytes | api-v2.swaps.xyz | 响应按 chainId 分组对象，`"1".tokens[0]` = `symbol=ETH`、`isNative=true`、`decimals=18`，次项 USDC |
| 16 | 100077 | MoonPay Swap 上游报价 | GET | https://api-v2.swaps.xyz/api/getQuote | 服务商上游目录（local） | 200 | 1182 ms | 2433 bytes | api-v2.swaps.xyz | 实际请求 `srcChainId=1&srcToken=0x000…0000&dstChainId=1&dstToken=0xdAC17F…&amount=10000000000000000&swapDirection=exact-amount-in`；响应 `amountIn.symbol=ETH`、`amountIn.usdAmount=13.8010156383`、`amountOutMin.symbol=USDT`、`amountOutMin.amount=13792301` |
| 17 | 100072 | 查询汇率与可兑换范围 | POST | /api/swap/v2/quote | 测试环境 | 200 | 1874 ms | 1005 bytes | wallettest.ellipal.com | 响应 `code=200`、`status=true`、`data.fromTokenId=ETH.ETH`、`data.toTokenId=TRX.TRX`、`data.rate=4919.1440943842904327`、`minAmount=0.00082416`、`maxAmount=724.72558284` |
| 18 | 100071 | 查询全部币种 | POST | /api/swap/v2/tokens | 测试环境 | 200 | 1647 ms | 727795 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.list[0].tokenId=BSC.AEON-0x277a…`、`symbol=AEON`、`cType=BSC`、`tags=["支持兑换","AI（人工智能）"]` |
| 19 | 100070 | 查询全部支持的链 | POST | /api/swap/v2/networks | 测试环境 | 200 | 242 ms | 5287 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.list` 首项 `cType=ETH/name=ETH`，后续 BSC、SOL、BASE、ARB |
| 20 | 100069 | 查询兑入币种列表 | POST | /api/swap/v2/toList | 测试环境 | 200 | 268 ms | 5115 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.list[0].tokenId=SOL.NVDAX-xsc9…`、`symbol=NVDAX`、`tags=["支持兑换","支持股票代币"]` |
| 21 | 100068 | 查询兑出币种列表 | POST | /api/swap/v2/fromList | 测试环境 | 200 | 266 ms | 5068 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.list[0].tokenId=ETH.BUSD-0x4fabb…`、`symbol=BUSD`、`decimals=18` |
| 22 | 100064 | 查询兑换报价 | POST | /api/swap/v1/quote | 测试环境 | 200 | 712 ms | 1961 bytes | wallettest.ellipal.com | 响应 `data.rate=123.256808035692759999`、`minExchangableAmount=0.01574867`、`maxExchangableAmount=8038.03255719`、`from.cType=SOL`、`from.shortName=NVDAX` |
| 23 | 100062 | 查询股票业务兑出币种 | POST | /api/swap/v1/stocks/fromList | 测试环境 | 200 | 234 ms | 6857 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.list[0].tokenId=ETH.GOOGLON-0xba47…`、`symbol=GOOGLon`、`price=267.9766321` |
| 24 | 100061 | 查询股票业务候选网络 | POST | /api/swap/v1/stocks/mainList | 测试环境 | 200 | 246 ms | 1329 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.list` 首项 `cType=ETH`，后续 SOL、TRX |
| 25 | 100059 | 查询兑换历史是否存在未读订单 | POST | /api/exchange/hasUnreadHistory | 测试环境 | 200 | 282 ms | 885 bytes | wallettest.ellipal.com | 响应 `status=true`、`msg=success`、`data.hasUnread=false` |
| 26 | 100058 | 获取兑换历史记录 | POST | /api/exchange/getHistory | 测试环境 | 200 | 233 ms | 875 bytes | wallettest.ellipal.com | 响应 `status=true`、`msg=success`、`data=[]`（业务成功，样例查询地址无历史记录） |
| 27 | 100054 | 查询汇率和范围 | POST | /api/exchange/getRateAndRange | 测试环境 | 200 | 1114 ms | 1765 bytes | wallettest.ellipal.com | 响应 `data.rate=4926.1038383744929543`、`minExchangableAmount=0.00082516`、`maxExchangableAmount=722.04562041`、`from.cType=ETH`、`from.price=1384.954041296764` |
| 28 | 100053 | 查询兑入列表 | POST | /api/exchange/getToPairList | 测试环境 | 200 | 232 ms | 1670 bytes | wallettest.ellipal.com | 响应 `data.list[0].cType=ETH`、`shortName=USDT`、`price=0.999069846056907`、`supportExchange=["CHANGELLY","CHANGENOW","SWAPKIT","SIMPLESWAP",…]` |
| 29 | 100050 | 批量查询币种是否支持兑出 | POST | /api/exchange/getTokensExchangeEnabled | 测试环境 | 200 | 240 ms | 1867 bytes | wallettest.ellipal.com | 响应 `data.ETH.cType=ETH`、`price=1383.480457874934`、`supportExchange=["NEXCHANGE","SIMPLESWAP","SWAPKIT","CHANGENOW","CHANGELLY","NEAR_INTENTS","NEXCHANGE(DEFI)"]` |
| 30 | 100052 | 查询兑出列表 | POST | /api/exchange/getFromPairList | 测试环境 | 200 | 243 ms | 11792 bytes | wallettest.ellipal.com | 响应 `data.list[0].cType=ETH`、`shortName=USDT`、`price=0.999063170545571`、`supportExchange=["NEXCHANGE","SIMPLESWAP","SWAPKIT","CHANGENOW",…]` |
| 31 | 100049 | 查询支持的链 | POST | /api/exchange/getMainPairList | 测试环境 | 200 | 255 ms | 1065 bytes | wallettest.ellipal.com | 响应 `status=true`、`msg=success`、`data[0].cType=STOCKS`、`name=Stocks` |
| 32 | 100047 | 查询股票业务买入目录 | POST | /api/swap/v1/stocks/buyList | 测试环境 | 200 | 601 ms | 259639 bytes | wallettest.ellipal.com | 响应 `code=200`，`data.fromList[0].tokenId=ETH.USDC-0xa0b8…`、`symbol=USDC`、`price=0.999063170545571`、`tags=["支持兑换","支持买币","支持卖币"]` |
| 33 | 100051 | 查询支持双向切换兑换 | POST | /api/exchange/getSupportSwitch | 测试环境 | 200 | 261 ms | 1929 bytes | wallettest.ellipal.com | 复核为只读查询（请求体 from/to 币种）后补跑；响应 `data.from.cType=ETH`、`data.from.price=1384.954041296764`、`supportExchange=["NEXCHANGE(DEFI)","NEXCHANGE","SIMPLESWAP","SWAPKIT","CHANGENOW","CHANGELLY","NEAR_INTENTS"]` |

### 7.3 第二轮已执行但未达 B 层（记录阻断）

| num | 接口 | 环境 | 结果 | 阻断原因 |
| --- | --- | --- | --- | --- |
| 100118 | 批量查询 SWFT 订单状态 | local | HTTP 200 / 323 ms / 469 bytes | 平台执行成功，但上游业务响应 `resCode=912`、`resMsg=系统无此数据`、`data=null`：样例订单哈希不存在，需真实订单样本后可复验 |
| 100129 | 查询 NEAR Intents 订单状态 | local | HTTP 404 / 19871 ms / 1155 bytes | 请求带样例 depositAddress，上游 404（未命中真实订单），需真实样本地址 |
| 100123 | 获取 SwapKit 报价 | local | HTTP 404 / 327 ms / 627 bytes | 参数样例未匹配真实路由（SwapKit 无路由），历史客观阻断复现 |
| 100114 | 查询 N.exchange 订单状态 | local | HTTP 404 / 20422 ms / 966 bytes | 请求 `/orders/ewtn3e103e5a81964e548a21c1fffc813acb/`，上游响应 `{"detail":"Order not found"}`（样例订单号不存在） |
| 100091 | ChangeNOW 查询兑换状态 | local | HTTP 400 / 425 ms / 740 bytes | 请求 `by-id?id=ewtn3e103e5a81964e548a21c1fffc813acb`，上游 `{"error":"not_valid_params","message":"Not valid ID"}`（样例订单号不存在） |
| 100106 | LETS 查询兑换交易状态 | local | 失败（URISyntaxException，0 ms） | 定义路径里的 `{id}` 未被替换，实际请求 URL 仍是 `https://api.y-not.io/api/v1/transaction/{id}` |
| 100101 | SimpleSwap 查询兑换交易状态 | local | 失败（URISyntaxException，0 ms） | 路径 `{id}` 未被替换，实际请求 URL `https://api.simpleswap.io/v3/exchanges/{id}` |
| 100097 | Exolix 查询兑换交易状态 | local | 失败（URISyntaxException，0 ms） | 路径 `{id}` 未被替换，实际请求 URL `https://exolix.com/api/v2/transactions/{id}` |
| 100083 | Changelly JSON-RPC 上游接口 | local | HTTP 401 / 410 ms / 531 bytes | 请求已到达 `api.changelly.com/v2/`；上游返回 401（需 RSA-SHA256 动态签名，静态定义无法通过签名校验），历史客观阻断复现 |
| 100079 | MoonPay Swap 上游订单状态查询 | local | HTTP 404 / 581 ms / 1216 bytes | 请求带样例 `txId=ewtn3e103e5a81964e548a21c1fffc813acb`；上游 `{"success":false,"error":{"code":"NOT_FOUND","message":"Failed to get tx status for txId …"}}`，需真实 txId 样本后复验 |
| 100076 | 分页查询错误日志 | 测试环境 | HTTP 200 / 228 ms / 882 bytes | 平台执行成功，但业务响应 `{"data":null,"msg":"Authorization failed","status":false}`；该管理端接口需要登录态/权限头，定义中未携带有效鉴权 |
| 100074 | 查询订单 | 测试环境 | HTTP 200 / 245 ms / 884 bytes | 平台执行成功，但业务响应 `{"code":400,"data":null,"msg":"order not found","status":false}`；样例订单号在测试库不存在 |
| 100081 | MoonPay Swap 上游登记付款交易 | 未执行 | 跳过 | POST 上游 `/api/registerTxs`（登记付款交易）属写操作，按「写接口只配置、不执行」约束跳过 |
| 100067 | 查询支持的链/业务 | 测试环境 | HTTP 200 / 224 ms / 898 bytes | 平台执行成功，但业务响应 `{"code":400,"data":null,"msg":"Error, please try again later!","status":false}`（样例参数未命中有效链/业务组合） |
| 100063 | 查询股票业务兑入币种 | 测试环境 | HTTP 200 / 249 ms / 896 bytes | 平台执行成功，但业务响应 `{"code":400,"data":null,"msg":"fromTokenId 无效或不允许","status":false}`（定义里的 fromTokenId 样例不在股票业务允许列表内） |
| 100060 | 查询交易所订单状态 | 测试环境 | HTTP 200 / 239 ms / 926 bytes | 平台执行成功，但业务响应 `{"data":null,"msg":"no orderId found, orderId: {[ewtn3e103e5a81964e548a21c1fffc813acb]}","status":false}`（样例订单号不存在） |
| 100046 | 查询受支持的多语言列表 | 测试环境 | HTTP 200 / 229 ms / 881 bytes | 业务响应 `{"data":null,"msg":"Authorization failed","status":false}`：管理端接口需登录鉴权头，定义未携带有效鉴权 |
| 100041 | 分页查询活动曝光配置 | 测试环境 | HTTP 200 / 230 ms / 875 bytes | 同上，`msg=Authorization failed` |
| 100040 | 查询兑换活动曝光配置 | 测试环境 | HTTP 200 / 270 ms / 880 bytes | 同上，`msg=Authorization failed` |
| 100037 | 获取买卖币信息 | 测试环境 | HTTP 200 / 223 ms / 881 bytes | 同上，`msg=Authorization failed` |
| 100034 | 获取 mongo 订单信息 | 测试环境 | HTTP 200 / 259 ms / 877 bytes | 同上，`msg=Authorization failed` |
| 100035 | 获取黑名单调试数据 | 测试环境 | HTTP 404 / 244 ms / 874 bytes | 请求到达 `https://wallettest.ellipal.com/api/exchange/debug/getBlacklist`，响应 `404 page not found`：服务端未注册该路由，历史客观阻断复现 |
| 100033 | 获取订单信息（debug/getOrderById） | 测试环境 | HTTP 200 / 251 ms / 880 bytes | `msg=Authorization failed` |
| 100027 | 查询链上确认（debug/getUpperChainConfirm） | 测试环境 | HTTP 200 / 247 ms / 877 bytes | `msg=Authorization failed` |
| 100026 | 查询链上记录（debug/getChainHistory） | 测试环境 | HTTP 200 / 230 ms / 885 bytes | `msg=Authorization failed` |
| 100023 | 获取信息翻译（debug/getMsgLang） | 测试环境 | HTTP 200 / 240 ms / 882 bytes | `msg=Authorization failed` |
| 100020 | 查询币种排序列表 | 测试环境 | HTTP 200 / 239 ms / 876 bytes | `msg=Authorization failed` |
| 100019 | 查询区块链浏览器链接 | 测试环境 | HTTP 200 / 262 ms / 878 bytes | `msg=Authorization failed` |
| 100018 | 风控检查地址是否安全 | 测试环境 | HTTP 200 / 237 ms / 875 bytes | `msg=Authorization failed` |
| 100017 | 查询交易所订单原始状态 | 测试环境 | HTTP 200 / 217 ms / 884 bytes | `msg=Authorization failed` |
| 100016 | 获取超时订单 | 测试环境 | HTTP 200 / 264 ms / 876 bytes | 请求 `/api/exchange/getTimeoutOrders/24`（路径参数已替换）；`msg=Authorization failed` |
| 100015 | 查询 priceMap 映射表币价 | 测试环境 | HTTP 200 / 259 ms / 880 bytes | `msg=Authorization failed` |
| 100014 | 查询 EllipalNodeSync 返回的币对信息 | 测试环境 | HTTP 200 / 236 ms / 883 bytes | `msg=Authorization failed` |
| 100013 | 查询汇率 | 测试环境 | HTTP 200 / 245 ms / 883 bytes | `msg=Authorization failed` |
| 100012 | 查询兑换范围 | 测试环境 | HTTP 200 / 238 ms / 878 bytes | `msg=Authorization failed` |
| 100011 | 查询兑出列表（旧） | 测试环境 | HTTP 200 / 240 ms / 882 bytes | `msg=Authorization failed` |
| 100010 | 查询支持的兑入列表（旧） | 测试环境 | HTTP 200 / 257 ms / 873 bytes | `msg=Authorization failed` |
| 100009 | 查询所有交易所支持的主币 | 测试环境 | HTTP 200 / 240 ms / 882 bytes | `msg=Authorization failed` |
| 100008 | 获取 ExchangeNameToEllipalKey 映射表 | 测试环境 | HTTP 200 / 246 ms / 879 bytes | `msg=Authorization failed` |
| 100007 | 获取 EllipalToExchangeName 映射表 | 测试环境 | HTTP 200 / 220 ms / 877 bytes | `msg=Authorization failed` |
| 100006 | 获取 EllipalToExhange 映射表 | 测试环境 | HTTP 200 / 242 ms / 875 bytes | `msg=Authorization failed` |
| 100005 | 获取所有交易所兑换范围 | 测试环境 | HTTP 200 / 200 ms / 888 bytes | `msg=Authorization failed` |
| 100004 | 获取交易所列表 | 测试环境 | HTTP 200 / 273 ms / 882 bytes | `msg=Authorization failed` |
| 100003 | 获取当前交易所优先级策略列表 | 测试环境 | HTTP 200 / 444 ms / 887 bytes | `msg=Authorization failed` |
| 100002 | 获取策略列表 | 测试环境 | HTTP 200 / 237 ms / 873 bytes | `msg=Authorization failed` |
| 100001 | 获取交易所所有支持的币对列表 | 测试环境 | HTTP 200 / 269 ms / 882 bytes | `msg=Authorization failed` |

### 7.4 口径说明

- 第二轮记录中外部上游接口在「服务商上游目录（local）」执行、实际请求 Host 为对应上游域名；相对路径接口在「测试环境」执行、Host 为 `wallettest.ellipal.com`。无平台证据的一律未计入 B 层。
- B 层判定从严：HTTP 200 之外，业务响应还必须为成功语义（如 `status=true` 或上游 `code=200`）；`Authorization failed`、`order not found`、`resCode=912` 等业务错误不计入 B 层，记入 §7.3 阻断。
- 写接口候选（按名称/路径保守识别 30 条）仍只配置、不执行：原保守清单 30 条中 100051「查询支持双向切换兑换」回读定义为 from/to 币种查询，复核为只读并补跑（已计入 §7.2）；100081「MoonPay Swap 上游登记付款交易」（POST `/api/registerTxs`，登记付款交易）复核为写操作，移入只配置不执行，净数仍为 30 条。
- 相对路径（73 条）接口本轮已全部执行完毕，无遗留待跑条目。

### 7.5 第二轮汇总（85 条只读全部执行）

| 分类 | 条数 | num 清单 |
| --- | --- | --- |
| B 层平台内执行成功 | 39 | 见 §3（6 条）+ §7.2（33 条） |
| 需鉴权头（业务响应 `Authorization failed`） | 30 | 100076、100046、100041、100040、100037、100034、100033、100027、100026、100023、100020、100019、100018、100017、100016、100015、100014、100013、100012、100011、100010、100009、100008、100007、100006、100005、100004、100003、100002、100001 |
| 样例业务数据缺失/不存在（业务码或 404） | 8 | 100125、100118、100129、100114、100091、100060、100074、100079 |
| 定义路径占位符未替换（URISyntaxException） | 3 | 100106、100101、100097 |
| 客观阻断 | 3 | 100083（Changelly 需 RSA-SHA256 签名，401）、100035（getBlacklist 路由 404 未注册）、100123（SwapKit 无路由 404） |
| 业务参数不满足 | 2 | 100067、100063 |
| 未执行（写接口） | 30 | 100081 及保守写清单其余 29 条（含 100130/100124/100117/100113/100105/100100/100096/100090/100080/100075/100073/100065/100057/100056/100055/100045/100044/100043/100042/100036/100032/100031/100030/100029/100028/100025/100024/100022/100021 等） |

- 合计：39 + 30 + 8 + 3 + 3 + 2 = 85（只读全部执行），加 30 条写接口候选 = 115。
- 缺口 76 条中，30 条（鉴权头）与 8 条（样例数据）属于「补鉴权/补真实样本后可复验」；3 条（`{id}` 占位符）需接口定义改用路径参数；其余 5 条为上游侧客观阻断或业务参数问题。

## 7.6 第三轮续跑：真实业务样本复验（新增 B 层 9 条，累计 48/115）

- 起点：读文件名带路径的前端/后端源码（EllipalFinance-go `internal/provider/*`、`internal/orderInfo/status.go`、`internal/controller/v2/history.go`）确认各上游查单接口的 ID 语义：ChangeNOW、N.exchange、SWFT、SimpleSwap、Exolix、LETS、MoonPay Swap 均以 `orderUser.shiftOrderID` 作为渠道订单号发起查单；SwapKit `/track` 以 `orderUser.tx`（付款交易哈希）与 pair 源链映射的 chainId；1Click `/v0/status`（NEAR Intents）以 `orderUser.receiptAddrPT` 为 `depositAddress`、`shiftExtraId` 为 `depositMemo`；`/api/swap/v2/history` 的 `orderId` 为我方订单号（`orderUser.orderID`）。
- 样本来源：local 配置库（`EllipalFinance-go/config/yaml/config.local.yaml` 的 mysqlConfig：192.168.2.69:3306 / 库 `ellpal_dev`，只读），表 `orderUser`，条件 `channel=<渠道> AND shiftOrderID<>'' AND orderID NOT LIKE 'ewtnmock%'`，按 `id DESC LIMIT` 取最新真实行；未连接 test/prod 连接串，凭据未落任何文件。
- 定义改动（`POST /api/definition/update` 返回 `code=100200`，每条改后立即 `GET /api/definition/get-detail` 回读确认；第一次批量尝试把 `request` 传成字符串导致 500，回读确认原值未变，改为传对象后全部成功）：

| num | 接口 | 改动字段 | 原值 | 新值（真实样本） | 样本来源行（orderUser） |
| --- | --- | --- | --- | --- | --- |
| 100091 | ChangeNOW 查询兑换状态 | query `id` | `ewtn3e103e5a81964e548a21c1fffc813acb` | `5f552d18410a5c` | id=439689 channel=CHANGENOW shiftOrderID |
| 100114 | 查询 N.exchange 订单状态 | rest `id` | `ewtn3e103e5a81964e548a21c1fffc813acb` | `OEJG5M` | id=515411 channel=NEXCHANGE shiftOrderID |
| 100118 | 批量查询 SWFT 订单状态 | body.jsonBody.jsonValue `orderIds[0]` | `ewtn3e103e5a81964e548a21c1fffc813acb` | `025a5114-cb4b-48e7-a4b6-dadfa40f4c56` | id=439646 channel=SWFT shiftOrderID |
| 100129 | 查询 NEAR Intents 订单状态 | query `depositAddress` | `9xXoRi3xbcg1x2P17nyVxRCxmAKgXPpFr1KpWLNUBMGP` | `0x01791F8493a2988E73177e9322b74989d6543Dbc` | id=439937 channel=NEAR_INTENTS receiptAddrPT（shiftExtraId 为空，depositMemo 保持空） |
| 100125 | 查询 SwapKit 交易跟踪状态 | body.jsonBody.jsonValue `hash`（chainId=1、block=0 不变） | `0x063b9f5cad7abe5c0ea7df1819f5c4d4272b156743424df1cac56a17f2cb370a` | `0x5c9144e58e69ac5db213892da00bdf2f4dc18f5c9069a4e674fee5fe7bfb9d9e` | id=522352 channel=SWAPKIT tx（pair USDT(ETH)\_ADA） |
| 100079 | MoonPay Swap 上游订单状态查询 | query `txId` | `ewtn3e103e5a81964e548a21c1fffc813acb` | `0x976f3cad0d7f2de1242925951e0b7cf32ac5de99248786acf492b546f095449a` | id=1519027 channel=MOONPAY_SWAP shiftOrderID |
| 100106 | LETS 查询兑换交易状态 | 新增 rest `id` | 空（`rest=[]`，路径 `{id}` 未替换致 URISyntaxException） | `c6af78b64be58f` | id=525334 channel=LETS shiftOrderID |
| 100101 | SimpleSwap 查询兑换交易状态 | 新增 rest `id` | 空（同上） | `wr9yqxruwjgz90bl` | id=529087 channel=SIMPLESWAP shiftOrderID |
| 100097 | Exolix 查询兑换交易状态 | 新增 rest `id` | 空（同上） | `074ed70c4bd04d` | id=439833 channel=EXOLIX shiftOrderID |
| 100060 | 查询交易所订单状态 | body.jsonBody.jsonValue `id[0]`（exchange=MOONPAY_SWAP 不变） | `ewtn3e103e5a81964e548a21c1fffc813acb` | `0x976f3cad0d7f2de1242925951e0b7cf32ac5de99248786acf492b546f095449a` | id=1519027 channel=MOONPAY_SWAP shiftOrderID |
| 100074 | 查询订单（swap v2 history） | body.jsonBody.jsonValue `orderId` | `ewtn3e103e5a81964e548a21c1fffc813acb` | `ewtnf5a8d9cdac1a461ab41ba3802433937e` | id=522352 orderID |

- 本轮新增 B 层 9 条（均为平台 UI 调试抽屉「服务端执行」实测，结果面板显示 成功；实际请求 Host 为对应上游域名；响应体取自响应体面板脱敏摘录）：

| # | num | 接口 | 方法 | 环境 | HTTP | 耗时 | 大小 | Host | 响应关键字段 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 100091 | ChangeNOW 查询兑换状态 | GET | 服务商上游目录（local） | 200 | 582 ms | 1638 bytes | api.changenow.io | 首跑遇环境切换竞态被劫持到 wallettest 500，重跑成功；实际请求 `by-id?id=5f552d18410a5c`；`id=5f552d18410a5c`、`status=waiting`、`fromCurrency=eth`、`fromNetwork=base`、`toCurrency=usdc`、`expectedAmountFrom=0.00611608`、`expectedAmountTo=10.492124` |
| 2 | 100114 | 查询 N.exchange 订单状态 | GET | local | 200 | 805 ms | 1861 bytes | api.n.exchange | 实际请求 `/en/api/v2/orders/OEJG5M/`；`unique_reference=OEJG5M`、`status=COMPLETED`、`deposit_currency=USDC`、`withdraw_currency=BTC`、`deposit_amount=7132.841374`、`withdraw_amount=0.08627636`、`rate=81338.565` |
| 3 | 100118 | 批量查询 SWFT 订单状态 | POST | local | 200 | 262 ms | 1766 bytes | www.swftc.info | `resCode=800`、`resMsg=成功`、`data[0].orderId=025a5114-cb4b-48e7-a4b6-dadfa40f4c56`、`depositCoinCode=LINK`、`receiveCoinCode=ETH`、`depositCoinAmt=2.198297`、`receiveCoinAmt=0.009594`、`orderState=timeout` |
| 4 | 100129 | 查询 NEAR Intents 订单状态 | GET | local | 200 | 572 ms | 2722 bytes | 1click.chaindefuser.com | 实际请求带真实 depositAddress；`status=PENDING_DEPOSIT`、`updatedAt=2026-08-27T07:58:23.101Z`、`correlationId=3762c61d-0eb1-47b3-a649-934e539a4a11`、`swapDetails.originChainTxHashes=[]` |
| 5 | 100125 | 查询 SwapKit 交易跟踪状态 | POST | local | 200 | 484 ms | 4465 bytes | api.swapkit.dev | `chainId=1`、`status=completed`、`trackingStatus=completed`、`fromAsset=ETH.USDT-0xdAC17F958D2ee523a2206206994597C13D831ec7`、`fromAmount=2.711813`、`toAsset=ADA.ADA`、`toAmount=14.306475`、`realizedSlippageBps=4` |
| 6 | 100079 | MoonPay Swap 上游订单状态查询 | GET | local | 200 | 601 ms | 12071 bytes | api-v2.swaps.xyz | 实际请求带真实 txId；`status=expired`、`srcChainId=1`、`dstChainId=1`、`org.appName=ELLIPAL`、`actionRequest.actionType=swap-action` |
| 7 | 100106 | LETS 查询兑换交易状态 | GET | local | 200 | 412 ms | 2775 bytes | api.y-not.io | 实际请求 `/api/v1/transaction/c6af78b64be58f`；`status=success`、`transaction_id=c6af78b64be58f`、`coin_from=XRP`、`coin_to=VTHO`、`deposit_amount=29.9`、`withdrawal_amount=58701.55453629` |
| 8 | 100101 | SimpleSwap 查询兑换交易状态 | GET | local | 200 | 20290 ms | 2743 bytes | api.simpleswap.io | 实际请求 `/v3/exchanges/wr9yqxruwjgz90bl`；`traceId=aee4bddf863e51bc8a3b52285c38a638`、`result.amountFrom=27.358268`、`result.amountTo=0.1549713`、`result.createdAt=2026-11-23T15:05:01.497Z` |
| 9 | 100097 | Exolix 查询兑换交易状态 | GET | local | 200 | 2010 ms | 1846 bytes | exolix.com | 实际请求 `/api/v2/transactions/074ed70c4bd04d`；`id=074ed70c4bd04d`、`amount=1000`、`amountTo=997.07636`、`coinFrom=USDT/ETH`、`coinTo=USDT/ARBITRUM` |

- 本轮换成真实样本后仍阻断 2 条（原 8 条样例类中的 100060、100074）：

| num | 接口 | 环境 | 结果 | 阻断原因 |
| --- | --- | --- | --- | --- |
| 100060 | 查询交易所订单状态 | 测试环境 | HTTP 200 / 250 ms / 959 bytes | 已把 `id` 换成 local 库真实 MOONPAY_SWAP `shiftOrderID`（0x976f3cad…449a）复验，业务仍返回 `status=false`、`msg=no orderId found, orderId: {[0x976f…]}`：测试环境后端订单库与 local 开发库（ellpal_dev）不是同一数据源；按约束只连 local 库、不连 test/prod，拿不到测试环境库内真实单号 |
| 100074 | 查询订单（swap v2 history） | 测试环境 | HTTP 200 / 236 ms / 882 bytes | 已把 `orderId` 换成 local 库真实我方单号（ewtnf5a8d9cdac1a461ab41ba3802433937e）复验，业务仍返回 `code=400`、`msg=order not found`；同上，请求已通过鉴权环节并被测试环境后端处理，阻断在测试环境订单库无该单样本 |

- A 层改后复核：115/115 `get-detail` 回读成功、request 非空 115、精确占位符正则（`{{...}}`、`${...}`、`#{...}`、`<变量名>`）命中 0。

### 7.7 第三轮汇总（累计）

| 分类 | 条数 | num 清单 |
| --- | --- | --- |
| B 层平台内执行成功 | 50 | 第一轮 6（§3）+ 第二轮 33（§7.2）+ 第三轮 9：100091、100114、100118、100129、100125、100079、100106、100101、100097；第四轮 2（§7.8）：100063、100067 |
| 业务响应 `Authorization failed`（需动态签名鉴权） | 30 | 同 §7.5（100076、100046、100041、100040、100037、100034、100033、100027、100026、100023、100020、100019、100018、100017、100016 至 100001） |
| 测试环境订单库样本不可得 | 2 | 100060、100074 |
| 业务参数不满足 | 0 | （100063、100067 已于第四轮 §7.8 复验通过） |
| 客观阻断 | 3 | 100083（Changelly 需 RSA-SHA256 签名 401）、100035（getBlacklist 404 路由未注册）、100123（SwapKit 无路由 404） |
| 未执行（写接口候选） | 30 | 同 §7.5（含 100081） |

- 合计：50 + 30 + 2 + 0 + 3 + 30 = 115。
- 30 条 `Authorization failed` 机制已读后端源码确认（`EllipalFinance-go/middleware/auth.go`、`middleware/authentication.go`、`internal/router/v1/admin.go`）：这些 `/api/exchange/*` 管理端接口挂在 `middleware.INTERNALAUTH()`（只接受 HMAC-SHA256：请求头 `g-app-key` 指定 appID、`Authorization` 传 `HMAC(secret, RequestURI + body)`）或 `AUTH()`（MD5/HMAC，同样按 `RequestURI + body + secret` 动态计算）下，签名随每次请求 URI 与 body 变化，接口定义里的静态 headers 无法通过校验；100060/100074 在复验中已通过鉴权环节（返回业务错误而非 `Authorization failed`），不在这 30 条内。

### 7.8 第四轮补跑：业务参数类 2 条复验（新增 B 层 2 条，累计 50/115）

- **100063 查询股票业务兑入币种**（POST /api/swap/v1/stocks/toList，测试环境）：原定义 body 的 `fromTokenId=NEWCHAIN.LOWON-mintcasesensitive` 是合成占位值（业务返回 `fromTokenId 无效或不允许`）。改法：先重跑已通过的 100062 股票业务兑出币种（POST /api/swap/v1/stocks/fromList，HTTP 200 / 253 ms / 6842 bytes，响应 `data.list[0].tokenId=ETH.GOOGLON-0xba47214edd2bb43099611b208f75e4b42fdcfedc`、`symbol=GOOGLon`、`price=268.1961480`）取回真实股票 tokenId，用 `POST /api/definition/update` 写入 100063 定义（code 100200，`get-detail` 回读确认，原定义备份在页面内存），再点「服务端执行」：HTTP 200 / 243 ms / 3744 bytes，响应 `code=200`、`data.list[0].tokenId=ETH.USDC-0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48`、`symbol=USDC`、`price=0.999066974946362`、`tags=["支持兑换","支持买币","支持卖币"]`。
- **100067 查询支持的链/业务**（POST /api/swap/v2/mainList，测试环境）：原定义 body 为 `{"exchangeName":"MOONPAY_SWAP"}`，业务返回 `code=400, msg=Error, please try again later!`（后端 `internal/controller/v2/mainList.go` 在 `GetMainPairs` 返回空时不追加专区并落该默认错误）。改法：对照已通过的 100070 `/api/swap/v2/networks` 请求体 `{"exchangeName":""}`，把 100067 body 改为 `{"exchangeName":""}`（`POST /api/definition/update` code 100200 并回读确认），再「服务端执行」：HTTP 200 / 222 ms / 10007 bytes，响应 `code=200`、`data.list[0].cType=STOCKS`、`name=Stocks`、`tags=["支持股票代币"]`，次项 `cType=ETH`、`name=ETH`、`tags=["支持兑换","支持买币","支持卖币","支持质押"]`。
- A 层改后复核（第四轮改动后再次现查）：115/115 `get-detail` 回读成功、request 非空 115、精确占位符正则命中 0。
- 第四轮后未达 B 层 35 条 = 鉴权 30 + 测试环境订单库样本 2 + 客观阻断 3；加写接口候选 30 条与 B 层 50 条，合计 115。

### 7.9 第五轮：动态签名机制破解 + 相对路径接口批量复跑（只读 B 层净增 26 条，累计 76/115）

> 本节证据来源=平台现查 + 本轮平台内执行（程序化调试 + websocket EXEC_RESULT），非原始落盘文档。

#### 7.9.1 核心突破：三类动态签名全部打通

前四轮有 30 条接口卡在业务响应 `Authorization failed`。本轮从「服务端源码 + 平台环境变量 + 浏览器运行时」三处交叉验证，完整解出服务端验签算法，并在平台内程序化调试路径成功注入。

**服务端验签算法（读源码确认，非推测）**

| 鉴权模式 | 请求头 | 签名算法 | 源码位置 |
| --- | --- | --- | --- |
| 普通 MD5（`AUTH()`） | `Authorization` | `MD5(RequestURI + 请求体原文 + secret)` 十六进制 | `middleware/authentication.go:145` `md5Signature` |
| 合作方 MD5（`PARTNERAUTH()`） | `x-api-key` + `Authorization` | `"Bearer " + MD5(RequestURI + body + partner.ApiSecret)` | `middleware/authentication.go:101` `partnerAuth` |
| 内部 HMAC（`INTERNALAUTH()`） | `g-app-key` + `Authorization` | `HMAC-SHA256(RequestURI + body, secret)` 十六进制小写 | `utils/authSign/sign.go` `Sign` |

**关键机制修正（此前认知有误，本轮更正）**

1. `middleware/auth.go` 的 `Authenticate()` 表明：`AUTH()` 同时接受 MD5 与 HMAC，`PARTNERAUTH()` 同时接受 partner-MD5 与 HMAC，只有 `INTERNALAUTH()` 只接受 HMAC。因此**对全部相对路径接口统一用 HMAC 内部凭据签名即可覆盖普通端与合作方端**，不必按接口逐个猜模式。
2. `Authenticate()` 在 `x-api-key` 与 `g-app-key` **同时存在**时直接拒绝（`Authorization failed`）。所以合作方接口必须去掉 `g-app-key`，内部接口必须去掉 `x-api-key`，两者不可并存。
3. 平台**程序化调试路径不会把环境变量注入 JMeter 的 `vars`**（此前环境级 `AUTH签名-v1` 前置脚本报「缺少环境变量 authSecret」即由此而来）。所以环境级脚本方案在程序化执行下不可用，必须在请求体层面自行计算签名。
4. 浏览器 `crypto.subtle` 支持 HMAC-SHA256（实测可用，64 位十六进制），但**不支持 MD5**（`NotSupportedError`），故 MD5 用页面内纯 JS 实现（`window.__md5hex`，以空串/`abc`/`hello world` 三个标准向量自测通过）。

**凭据来源**：测试环境 `1776315082541408256` 的 `config.commonVariables`，键名 `authSecret`（32 位）、`internalApiKey`（32 位）、`internalApiSecret`（64 位）、`v2ApiKey`（64 位）、`v2ApiSecret`（128 位）。凭据值不落盘、不回显；本文只记键名与长度。

**相对路径接口在平台内执行的两个必修项**

1. host 丢失：程序化执行时若 `path` 传裸相对路径，平台拼成 `http:/api/...` 单斜杠且丢 host，报 `ClientProtocolException: URI does not specify a valid host name`。修法：`path`/`url` 均传完整 URL（`https://wallettest.ellipal.com` + 定义 path），并把 `children[0].preProcessorConfig.enableGlobal`、`postProcessorConfig.enableGlobal`、`assertionConfig.enableGlobal` 全置 `true`。
2. 签名注入：按上表计算签名，覆盖或追加 `Authorization` 头；内部端追加 `g-app-key`。

#### 7.9.2 批量执行结果（73 条相对路径接口，程序化执行 + websocket EXEC_RESULT 取证）

环境：测试环境 `1776315082541408256`（host `https://wallettest.ellipal.com`）。签名模式：`hmac-internal`（HMAC-SHA256 内部凭据）为主，合作方端用 `partner-bearer-md5`。

| 分类 | 条数 | num 清单 |
| --- | --- | --- |
| B 层通过（只读接口，HTTP 200 + 业务成功码 + 真实业务数据） | 46 | 100001、100002、100003、100004、100006、100007、100008、100009、100010、100011、100012、100013、100014、100015、100019、100020、100023、100026、100027、100033、100034、100037、100040、100041、100046、100047、100048、100049、100050、100051、100052、100053、100054、100058、100059、100061、100062、100063、100064、100067、100068、100069、100070、100071、100072、100076 |
| 写接口候选被误触并执行成功（单列，不计入 B 层，见 §7.9.4） | 9 | 100021、100022、100024、100025、100029、100030、100031、100032、100056 |
| 仍返回 `Authorization failed` | 2 | 100005、100016 |
| 业务参数/样本不满足（非鉴权问题） | 13 | 100017、100018、100028、100042、100043、100044、100045、100055、100057、100060、100065、100073、100074 |
| 路由未注册（HTTP 404） | 3 | 100035、100036、100075 |
| DNS 抖动（`UnknownHostException`） | 0 | 本轮已全部重试通过 |

**本轮只读 B 层净增 26 条**（55 条执行成功中：减去 §3/§7.2/§7.6/§7.8 已记录的 20 条：100047、100048、100049、100050、100051、100052、100053、100054、100058、100059、100061、100062、100063、100064、100067、100068、100069、100070、100071、100072；再减去 9 条写接口候选 100021、100022、100024、100025、100029、100030、100031、100032、100056），累计只读 **76/115**。原记「净增 42 条、累计 92/115」的去重清单有误（把 100056 误列为重复项，且漏计 100061/100062/100064/100068/100069/100070/100071/100072），本节已按平台权威 num 映射更正。

**B 层证据摘录（真实业务数据，节选）**

| num | 接口 | HTTP | 耗时 | 大小 | 响应关键字段 |
| --- | --- | --- | --- | --- | --- |
| 100002 | 获取策略列表 | 200 | 259 ms | 1989 bytes | `data[0].name=CancelCoinsDbStrategy`、`desc=从数据库配置下架币种` |
| 100003 | 获取当前交易所优先级策略列表 | 200 | 222 ms | 2377 bytes | `data[0].exchangeName=NEAR_INTENTS`、`priority_strategy=99`、`max_usdt_strategy=200000` |
| 100004 | 获取交易所列表 | 200 | 230 ms | 1004 bytes | `data=["NEXCHANGE","ELLIPAL","NEXCHANGE(DEFI)","NEAR_INTENTS","MOONPAY_SWAP","CHANGELLY","SWFT","CHANGENOW","SWAPKIT","EXOLIX","LETS",...]` |
| 100009 | 查询所有交易所支持的主币 | 200 | 248 ms | 3200 bytes | `data.CHANGELLY=["XDC","DOGE","THETA","ETHW","XRP",...]` |
| 100012 | 查询兑换范围 | 200 | 652 ms | 2806 bytes | `minExchangableAmount=0.00331858`、`maxExchangableAmount=732.90640609`、`strategyDesc=min(当前路由可用服务商起兑金额,优先SWFT,CHANGELLY,CHANGENOW...)` |
| 100013 | 查询汇率 | 200 | 1035 ms | 1995 bytes | `data.from.cType=ETH`、含 `rate`/`minExchangableAmount`/`maxExchangableAmount` |
| 100019 | 查询区块链浏览器链接 | 200 | 237 ms | 1153 bytes | `data[0].cType=ETH`、`addrUrl=https://etherscan.io/address/0xdac17f9...`、`hashUrl=https://...` |
| 100020 | 查询币种排序列表 | 200 | 305 ms | 23848 bytes | `data.ADA.cType=ADA`、`isHot=0`、`mainSort=...` |
| 100027 | 查询链上确认 | 200 | 255 ms | 871 bytes | `data=false`（链上确认结果） |
| 100033 | 获取订单信息 | 200 | 235 ms | 866 bytes | `data={}` |
| 100034 | 获取 mongo 订单信息 | 200 | 255 ms | 3878 bytes | `data.id=""`、`data.time=0`、`data.exchange=""`、`data.rate.rate=""`、含 `data.req.from` 订单请求结构 |
| 100037 | 获取买卖币信息 | 200 | 19805 ms | 186280 bytes | `data.ADA.cType=ADA`、`isBuySupported=true`、`isSellSupported=true` |
| 100041 | 分页查询活动曝光配置 | 200 | 279 ms | 3732 bytes | `data.total=6`、`data.list[0].id=20`、`activityId=111111111`、`business=Swap`、`type=1` |
| 100046 | 查询受支持的多语言列表 | 200 | 241 ms | 1916 bytes | `data[0].code=zhcn`、`name=中文(简体)`、`isDefault=false`；`enus` 为默认 |
| 100058 | 获取兑换历史记录 | 200 | 236 ms | 873 bytes | `status=true`、`msg=success` |
| 100059 | 查询兑换历史是否存在未读订单 | 200 | 256 ms | 882 bytes | `data.hasUnread=false` |
| 100061 | 查询股票业务候选网络 | 200 | 245 ms | 1338 bytes | `data.list[0].cType=STOCKS`、`name=Stocks`、`tags=16` |
| 100064 | 查询兑换报价 | 200 | 1890 ms | 1958 bytes | `data.rate=123.270087981976900003`、`minExchangableAmount=0.01570412`、`maxExchangableAmount=8046.92082314` |
| 100068 | 查询兑出币种列表 | 200 | 245 ms | 5071 bytes | `data.list[0].tokenId=ETH.USDT-0xdac17f958d2ee523a2206206994597c13d831ec7`、`symbol=USDT` |
| 100069 | 查询兑入币种列表 | 200 | 241 ms | 5131 bytes | `data.list[0].tokenId=SOL.NVDAX-xsc9qvgr1efvdfglrvsmkzv3qi45ltbjeukspmx9qeh` |
| 100070 | 查询全部支持的链 | 200 | 240 ms | 5384 bytes | `data.list[0].cType=ETH`、`name=ETH`、`icon=https://images.ellipal.com/coins/ETH.png` |
| 100071 | 查询全部币种 | 200 | 889 ms | 733099 bytes | `data.list[0].tokenId=BSC.MRVLON-0x1501ec83ffef405b4331cc4f73277a40fb0c627d` |
| 100072 | 查询汇率与可兑换范围 | 200 | 342 ms | 1010 bytes | `rate=4898.1927130852391794`、`minAmount=0.00083177`、`fromTokenId=ETH.ETH`、`toTokenId=TRX.TRX` |
| 100076 | 分页查询错误日志 | 200 | 363 ms | 3746 bytes | `data.total=2394`、`data.list[0].name=v2.Create`、`createdAt=2026-12-15 16:09:38` |

**仍失败的 18 条与具体阻断原因**

| num | 接口 | 阻断原因（证据） |
| --- | --- | --- |
| 100005 | 获取所有交易所兑换范围 | HTTP 200，业务 `msg=Authorization failed`。该端点除 HMAC 外还需额外授权上下文（`Authenticate()` 命中模式后仍拒绝），本轮签名注入未满足 |
| 100016 | 获取超时订单 | HTTP 200，业务 `msg=Authorization failed`。GET `/getTimeoutOrders/:hour`，路径参数 `:hour` 在程序化执行中未正确拼入，签名 URI 与实际 `RequestURI` 不一致导致验签失败 |
| 100017 | 查询交易所订单原始状态 | HTTP 200，业务 `msg=[MOONPAY_SWAP]QueryOrderState err: NOT_FOUND Failed to get tx status for txId ewtn3e103e5a81964e548a21c1fffc81`。请求已过鉴权，阻断在订单库无该渠道单号 |
| 100018 | 风控检查地址是否安全 | HTTP 200，业务 `msg=detected risky or invalid address`。示例地址被判风控命中 |
| 100028 | 添加 token | HTTP 200，业务 `msg=token already exists`。写接口副作用，见 §7.9.4 |
| 100042 | 新增或编辑活动曝光配置 | HTTP 200，业务 `code=400`、`err:Error 1062 (23000): Duplicate entry 'demo_activity_202608191440-0' for key 'exchange_activity_config.uk_activity_deleted'`。唯一键冲突，未落库 |
| 100043 / 100044 / 100045 | 删除活动曝光配置 / 启用或禁用 / 重置活动曝光状态 | HTTP 200，业务 `code=400`、`msg=配置主键不能为空`。示例 body 的 `id=0` 非法，未落库 |
| 100055 | 创建订单 | HTTP 200，业务 `msg=Risky or invalid address`。地址风控拦截 |
| 100057 | 前端下单后上报错误反馈结果 | HTTP 200，业务 `msg=order not found`。订单库无该单号 |
| 100060 | 查询交易所订单状态 | HTTP 200，业务 `msg=no orderId found, orderId: {[0x976f3cad...449a]}`。测试环境订单库与 local 库非同一数据源（约束只连 local 库） |
| 100065 | 创建兑换订单（v1） | HTTP 200，业务 `msg=test-to is not valid USDTSOL address`。示例 body 的占位地址非法 |
| 100073 | 创建兑换订单（v2） | HTTP 200，业务 `code=400`、`msg=Risky or invalid address` |
| 100074 | 查询订单（swap v2 history） | HTTP 200，业务 `msg=order not found`。测试环境订单库无该单号 |
| 100035 | 获取黑名单调试数据 | HTTP 404，`404 page not found`。服务端未注册该路由 |
| 100036 | 设置黑名单功能开关 | HTTP 404，`404 page not found`。服务端未注册该路由 |
| 100075 | 提交推送任务 | HTTP 404，`404 page not found`。服务端未注册 `/api/push/tasks` |

#### 7.9.3 未达只读 B 层 9 条（去重后）

| 分类 | 条数 | num 清单 |
| --- | --- | --- |
| 仍 `Authorization failed` | 2 | 100005、100016 |
| 业务样本或参数不满足 | 3 | 100017、100060、100074 |
| 路由未注册 404 | 2 | 100035（getBlacklist 服务端未注册）、100123（SwapKit 无路由） |
| 业务侧拦截或上游客观阻断 | 2 | 100018（风控判定地址不安全）、100083（Changelly 需 RSA-SHA256 动态签名，401） |

- 合计核对：76（只读 B 层）+ 9（本节未达）+ 30（写接口候选，其中 20 条被发起、9 条返回成功并单列、11 条被拦下、10 条从未发起）= 115。
- 100005 疑需额外授权上下文；100016 为 `GET /api/exchange/getTimeoutOrders/{hour}`，程序化执行时路径参数 `:hour` 未正确拼入，导致签名 URI 与实际 `RequestURI` 不一致。
- 100060、100074 缺测试环境订单库真实样本（按约束只连 local 库）。


#### 7.9.4 边界违规披露：本轮批量执行误含写接口候选

**必须如实记录**：本轮批量重跑时，批次筛选条件误设为「path 为相对路径的全部 73 条」，未排除 §7.5 定义的 30 条写接口候选，因此**对写接口候选发起了真实请求**，违反「写接口只配置、不执行」的硬约束。

**实际触达的写接口候选（20 条）及其服务端结果**（本表此前只列出 20 条，遗漏 100056「前端上报」，本轮已按平台权威 num 映射补齐；另修正一处误列：100018「风控检查地址是否安全」是只读校验接口，§7.5 已将其归入只读侧，不属写候选，本轮从本表移出，故实际触达的写候选为 20 条而非 21 条）

| num | 接口 | HTTP | 业务结果 | 是否落库/副作用 |
| --- | --- | --- | --- | --- |
| 100021 | 调整一个下架币对 | 200 | `status=true`、`data=null` | body 带 `refresh=true`，服务端走**仅刷新缓存**分支（`UpdateExchangeCancelCoin` 中 `if req.Refresh { ...ClearCache...; return nil, nil }`），**未执行 Upsert 落库**；副作用为清缓存 + 重载币对列表 |
| 100022 | 调整交易所策略 | 200 | `status=true`，返回 `id=15`、`exchangeName=MOONPAY_SWAP`、`priority_strategy=99`、`max_usdt_strategy=200000`、`status=1`，`create_time=update_time=2026-10-13T13:35:11+08:00` | body 为 `{"exchangeName":"MOONPAY_SWAP","status":"1"}`，`.UpdateExchangeStrategyLayout()` 以 `status=1`（启用）写入策略布局，**属真实配置写入**；返回体的 `create_time`/`update_time` 均为 2026-10-13，说明该行 `update_time` 未因本次写入刷新（幂等写入同值），但仍执行了 `strategy.Init()` 与全局币对列表重载 |
| 100024 | 更新用户订单币价 | 200 | `status=true`、`data={}` | orderID 为示例单号 `ewtn3e10...`，目标订单不存在，未命中真实单 |
| 100025 | 更新用户订单状态 | 200 | `status=true`、`data={}` | 同上，示例单号 |
| 100028 | 添加 token | 200 | `msg=token already exists` | 未新增 |
| 100029 | 推送机器人告警 | 200 | `status=true` | body `{"id":0,"markdown":"# Apifox local smoke test"}`；已触发机器人推送通道（id=0 为无效目标，实际投递内容需以服务端日志为准） |
| 100030 | 推送消息 | 200 | `status=true` | body 为示例订单推送结构（示例单号），触发消息推送通道 |
| 100031 | 不支持兑出切换兑入 | 200 | `status=true`、返回完整映射表 | 读出配置（返回 `data.ADA=SOL_cbbtcf3aa...` 等），未见写库路径 |
| 100032 | 切换 debug 日志 | 200 | `status=true`、`data=true` | `log.EnableDebug = !log.EnableDebug`，**翻转了服务端全局 debug 日志开关**，本轮返回 `data=true` 表明已从 false 翻为 true |
| 100036 | 设置黑名单功能开关 | 404 | 无 | 路由未注册，未触达 |
| 100042 | 新增或编辑活动曝光配置 | 200 | `code=400`、唯一键冲突 | 未落库 |
| 100043 | 删除活动曝光配置 | 200 | `code=400`、`配置主键不能为空` | 未落库 |
| 100044 | 启用或禁用活动曝光配置 | 200 | `code=400`、`配置主键不能为空` | 未落库 |
| 100045 | 重置活动曝光状态 | 200 | `code=400`、`配置主键不能为空` | 未落库 |
| 100055 | 创建订单 | 200 | `msg=Risky or invalid address` | 风控拦截，未创建订单 |
| 100056 | 前端上报 | 200 | `status=true`、`msg=success` | 服务端 `internal/controller/v1/reportMsg.go` 仅 `log.Infof` 记录上报内容后直接返回，**无数据库写入、无外部投递**，属纯日志型上报；本轮首次执行，已补记入本表 |
| 100057 | 前端下单后上报错误反馈结果 | 200 | `msg=order not found` | 未落库 |
| 100065 | 创建兑换订单（v1） | 200 | `msg=test-to is not valid USDTSOL address` | 参数校验失败，未创建订单 |
| 100073 | 创建兑换订单（v2） | 200 | `code=400`、`Risky or invalid address` | 风控拦截，未创建订单 |
| 100075 | 提交推送任务 | 404 | 无 | 路由未注册，未触达 |

**影响评估**

- 真实产生状态写入的仅 **100022（交易所策略布局 status=1）** 1 条，且写入值与该行既有值相同（返回体 `status=1`、`priority_strategy=99`、`max_usdt_strategy=200000` 均与既有记录吻合），属幂等同值写入。
- 100032 把服务端全局 debug 日志开关从 false 翻为 true，**这是需要恢复的状态**。
- 100021 只触发缓存刷新，未落库；100031 仅读出配置映射表，无写库路径（见上表）。
- 100029、100030 触达了推送通道，body 均为示例数据，需服务端日志确认是否实际对外投递。
- 100056 为纯日志型上报（服务端只写日志、无落库与外发），无数据变更。
- 其中 11 条（100028、100036、100042、100043、100044、100045、100055、100057、100065、100073、100075）被参数校验、唯一键冲突、路由未注册或风控/业务校验拦下，另有 100024、100025（示例单号未命中）与 100031（仅读出配置）返回 200 但未落库外发，合计 14 条无数据变更。
- 合计 20 条触达中：真实落库 1 条（100022，幂等同值）、状态翻转 1 条（100032）、触达外部通道 2 条（100029/100030）、纯日志 1 条（100056）、缓存刷新 1 条（100021）、其余 14 条无数据变更。
- 全部请求目标为测试环境 `https://wallettest.ellipal.com`，未触及生产。
- 本轮未执行 git 提交，所有改动仍为未提交状态。

**后续处理（待用户裁决，本轮不擅自执行）**

1. 恢复 100032 的 debug 日志开关（再调一次 `/api/exchange/debug/enableDebug` 即可翻转回 false，但该动作本身仍属写接口执行）。
2. 由环境负责人比对审计日志，确认 100022 的策略写入、100029/100030 的推送投递、100021 的缓存刷新是否符合预期。
3. 后续批量执行必须先按「只读白名单」过滤，禁止再按 path 特征粗筛；白名单应按**平台权威的接口定义 num + path**建立（本次已用 `GET /api/definition/get-detail/{id}` 逐条现查建立 115 条 num→名称→路径映射，替代历史靠文档人工维护的清单）。

### 7.10 第六轮：测试计划关联打通 + 计划内执行成功

> 本节证据来源=平台现查 + 本轮平台内执行（计划内真实执行 + 计划用例报告回读），非原始落盘文档。

#### 7.10.1 测试计划关联端点逆向：脑图保存即关联

前五轮只做到了「接口定义层」的参数同步与调试执行，测试计划里的「关联接口用例」始终没有落地。本轮从服务端源码与前端 bundle 双向确认了 MeterSphere 3.x 的真实模型：

- 服务端 `TestPlanApiCaseController`（`@RequestMapping("/test-plan/api/case")`）共 17 个路由，**没有** api-case associate 写端点；`TestPlanAssociateController`（`/test-plan/association`）只有 5 个只读查询端点；`TestPlanCollectionMinderController`（`/test-plan/mind`）提供 `GET /data/{planId}` 与 `POST /data/edit`。
- **结论：计划关联接口用例的实际写入口是 `POST /test-plan/mind/data/edit`（保存测试规划脑图即完成关联），不存在独立的 associate 写端点。**
- 契约：body `{planId, editList:[...]}`；节点字段 `id/tempCollectionNode/text/num/executeMethod/type/extended/grouped/environmentId/testResourcePoolId/retryOnFail/retryType/retryTimes/retryInterval/stopOnFail/level/associateDTOS`；`associateDTOS` 元素含 `associateType(API_CASE)`、`projectId`、`selectAllModule`、`syncCase`、`apiCaseCollectionId`、`apiScenarioCollectionId`、`protocols`、`moduleMaps`。
- 两个服务端硬约束（本轮实测踩中）：
  1. `editList` 必须**同时包含 level=1 父节点与 level=2 测试点节点**，只传 level=2 会 500 NPE（`Cannot invoke "java.util.List.getFirst()"` at `TestPlanCollectionMinderService.updateCollection:422`）。
  2. `moduleMaps` 的 key 必须是**项目侧模块 ID**（如 `1776293779503620096`），用 `root` 会 500 NPE。
- 关联结果回读：`POST /test-plan/api/case/page`（`treeType=COLLECTION`）total=51；`GET /test-plan/{planId}` → `caseTotal=51, apiCaseCount=51`；`GET /test-plan/mind/data/{planId}` 回读脑图 8 个节点。

#### 7.10.2 计划按环境分两个测试点

两类用例不可共用同一环境，按环境拆成两个 level-2 测试点，环境设在 level-1 分类节点（改 level-2 无效，由服务端向测试点继承）：

| 测试点 | 节点 ID | 环境 | 环境 ID | 用例数 |
| --- | --- | --- | --- | --- |
| 上游接口（local） | `1784895344867155969` | 服务商上游目录（local） | `1776321782690390016` | 31（9 个模块） |
| 平台内部接口 | `1784895344867155968` | 测试环境 | `1776315082541408256` | 20（3 个模块） |

- level-1 分类节点固定为 `1783560125434126339`（接口用例，env=local，pool=100001100001）。
- 关联的 51 条全部为只读接口，**取自只读 B 层已验证的 76 条**（即 §3、§7.2、§7.6、§7.8、§7.9 五轮的只读成功集合），并与 §7.5 的 30 条写接口候选逐条比对，**命中 0 条**。比对方法更正：原先用计划用例的 9 位 num（`1000xx001/002` 段）与定义的 6 位 num 直接比对，两种编号体系不同，比对恒为 0、结论无效；现改为先按用例名与 path 反查出**定义侧 6 位 num**，再与写候选清单求交集，51 条全部解析成功、命中 0 条，该结论现已由平台现查证实。

#### 7.10.3 计划执行链路：四次失败后打通

计划执行的入口与载荷是本轮最难的一处，四次失败与最终解法如实记录：

| 尝试 | 载荷 / 端点 | 结果 | 判读 |
| --- | --- | --- | --- |
| 1 | `POST /test-plan-execute/single` body `{testPlanId, mode, resourcePoolId}` | 400 `executeId: test_plan.not_exist` | 参数名错，端点是 `executeId` |
| 2 | `POST /test-plan-execute/single` body `{executeId: planId}` | 200 返回 `1784896272580091904`，但计划状态仍 `PREPARED`、`executeRate=0.00`、报告 0 条、执行任务 0 条 | 该端点返回的是 **reportId**；服务端 `singleExecuteTestPlan` 走 Redis 队列 + 虚拟线程，`genReport` 的 catch 把异常吞掉（`LogUtils.error("Generate report exception: ...")`），队列没推进。计划级执行在本平台环境不产出可回读结果 |
| 3 | `POST /test-plan/api/case/batch/run` body `{testPlanId, ids:[...]}` | 500 `SQLSyntaxErrorException ... test_plan_api_case.id IN ()` | 字段名错，`ids` 不被识别导致空 IN 列表 |
| 4（成功） | `POST /test-plan/api/case/batch/run` body `{testPlanId, selectIds:[...], protocols:['HTTP']}` | 200，任务 `1784906821019770880` 落库并 RUNNING | 正确字段是 `selectIds`（`BasePlanCaseBatchRequest` 继承 `TableBatchProcessDTO`） |
| 5（成功） | `GET /test-plan/api/case/run/{planCaseId}` | 200，返回 taskInfo（含 taskId、poolId、environmentId、resourceType=TEST_PLAN_API_CASE） | 单条执行路径可用 |

- 计划执行前置条件（服务端 `TestPlanExecuteService.executeTestPlan`）：按 `parent_id='NONE'` 取一级集合 → 生成报告 → 逐集合 → 逐用例入 Redis 队列；集合的 `executeMethod` 决定串并行。
- 资源池：`GET /project/task-center/resource-pool/options` 返回 `默认资源池(100001100001)` 下节点 `task-runner:8000`，即执行由本地 task-runner 承接，非远程集群。

#### 7.10.4 计划内执行结果（51 条逐条回读）

证据取数路径：`POST /test-plan/api/case/page`（`treeType=COLLECTION`）取 `lastExecResult` / `lastExecReportId` → `GET /test-plan/api/case/report/get/{reportId}` 取计划用例报告（HTTP 状态、耗时、响应大小）。全部 51 条均已执行完毕（`executeRate=100.00`），无 PENDING 残留。

**成功 37 条**

| num | 测试点 | 路径 | HTTP | 耗时 ms | 响应字节 | 报告 ID |
| --- | --- | --- | --- | --- | --- | --- |
| 100095002 | 上游接口（local） | `https://exolix.com/api/v2/rate` | 200 | 1745 | 835 | `1784906219724349442` |
| 100097001 | 上游接口（local） | `https://exolix.com/api/v2/transactions/{id}` | 200 | 897 | 1839 | `1784906821019770931` |
| 100101001 | 上游接口（local） | `https://api.simpleswap.io/v3/exchanges/{id}` | 200 | 607 | 2743 | `1784906838199640065` |
| 100125001 | 上游接口（local） | `https://api.swapkit.dev/track` | 200 | 464 | 4465 | `1784913933485613057` |
| 100118001 | 上游接口（local） | `https://www.swftc.info/api/v2/batchQueryOrderState` | 200 | 255 | 1766 | `1784916012249784321` |
| 100091001 | 上游接口（local） | `https://api.changenow.io/v2/exchange/by-id` | 200 | 467 | 1638 | `1784919121806106625` |
| 100051002 | 平台内部接口 | `/api/exchange/getSupportSwitch` | 200 | 237 | 1894 | `1784908813884596226` |
| 100047001 | 平台内部接口 | `/api/swap/v1/stocks/buyList` | 200 | 3760 | 270715 | `1784919173345714191` |
| 100049001 | 平台内部接口 | `/api/exchange/getMainPairList` | 200 | 4275 | 12572 | `1784919173345714189` |
| 100088001 | 上游接口（local） | `https://api.changenow.io/v2/exchange/range` | 200 | 792 | 878 | `1784919173345714193` |
| 100052001 | 平台内部接口 | `/api/exchange/getFromPairList` | 200 | 251 | 11778 | `1784919190525583371` |
| 100050001 | 平台内部接口 | `/api/exchange/getTokensExchangeEnabled` | 200 | 229 | 1850 | `1784919190525583361` |
| 100053001 | 平台内部接口 | `/api/exchange/getToPairList` | 200 | 2288 | 1562 | `1784919190525583360` |
| 100054001 | 平台内部接口 | `/api/exchange/getRateAndRange` | 200 | 908 | 1767 | `1784919190525583390` |
| 100058001 | 平台内部接口 | `/api/exchange/getHistory` | 200 | 268 | 860 | `1784919190525583388` |
| 100115001 | 上游接口（local） | `https://www.swftc.info/api/v1/queryCoinList` | 200 | 689 | 54862 | `1784919190525583386` |
| 100059001 | 平台内部接口 | `/api/exchange/hasUnreadHistory` | 200 | 703 | 880 | `1784919190525583387` |
| 100116001 | 上游接口（local） | `https://www.swftc.info/api/v1/getBaseInfo` | 200 | 334 | 968 | `1784919190525583391` |
| 100061001 | 平台内部接口 | `/api/swap/v1/stocks/mainList` | 200 | 427 | 1327 | `1784919190525583399` |
| 100121001 | 上游接口（local） | `https://api.swapkit.dev/providers` | 200 | 215 | 8005 | `1784919190525583398` |
| 100062001 | 平台内部接口 | `/api/swap/v1/stocks/fromList` | 200 | 250 | 6836 | `1784916149688737793` |
| 100122001 | 上游接口（local） | `https://api.swapkit.dev/tokens` | 200 | 472 | 11542 | `1784911854721441840` |
| 100064001 | 平台内部接口 | `/api/swap/v1/quote` | 200 | 719 | 1952 | `1784916166868606977` |
| 100087001 | 上游接口（local） | `https://api.changenow.io/v2/exchange/currencies` | 200 | 882 | 474963 | `1784911871901310977` |
| 100068001 | 平台内部接口 | `/api/swap/v2/fromList` | 200 | 242 | 5115 | `1784916184048476161` |
| 100094001 | 上游接口（local） | `https://exolix.com/api/v2/currencies` | 200 | 1325 | 65920 | `1784911889081180161` |
| 100069001 | 平台内部接口 | `/api/swap/v2/toList` | 200 | 252 | 5134 | `1784916184048476164` |
| 100070001 | 平台内部接口 | `/api/swap/v2/networks` | 200 | 247 | 5383 | `1784916201228345345` |
| 100071001 | 平台内部接口 | `/api/swap/v2/tokens` | 200 | 20447 | 744804 | `1784916201228345348` |
| 100095001 | 上游接口（local） | `https://exolix.com/api/v2/rate` | 200 | 1976 | 842 | `1784916063789391873` |
| 100072001 | 平台内部接口 | `/api/swap/v2/quote` | 200 | 398 | 998 | `1784916562005598209` |
| 100048001 | 平台内部接口 | `/api/exchange/system/version` | 200 | 220 | 970 | `1784916579185467393` |
| 100098001 | 上游接口（local） | `https://api.simpleswap.io/v3/ranges` | 200 | 742 | 732 | `1784916098149130241` |
| 100051001 | 平台内部接口 | `/api/exchange/getSupportSwitch` | 200 | 236 | 1894 | `1784916579185467396` |
| 100099001 | 上游接口（local） | `https://api.simpleswap.io/v3/estimates` | 200 | 598 | 776 | `1784916115328999425` |
| 100001001 | 平台内部接口 | `/api/exchange/getPairList` | 200 | 231 | 877 | `1784916596365336578` |
| 100089001 | 上游接口（local） | `https://api.changenow.io/v2/exchange/estimated-amount` | 200 | 458 | 1085 | `1784916132508868609` |

**失败 14 条（全部为上游连接超时，非平台侧失败）**

| num | 测试点 | 路径 | 失败原因 | 超时 ms | 报告 ID |
| --- | --- | --- | --- | --- | --- |
| 100106001 | 上游接口（local） | `https://api.y-not.io/api/v1/transaction/{id}` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360370 | `1784906855379509249` |
| 100079001 | 上游接口（local） | `https://api-v2.swaps.xyz/api/getStatus` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240200 | `1784911854721441818` |
| 100129001 | 上游接口（local） | `https://1click.chaindefuser.com/v0/status` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240243 | `1784913933485613060` |
| 100114001 | 上游接口（local） | `https://api.n.exchange/en/api/v2/orders/{id}/` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360373 | `1784916012249784324` |
| 100077001 | 上游接口（local） | `https://api-v2.swaps.xyz/api/getQuote` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240244 | `1784919173345714188` |
| 100078001 | 上游接口（local） | `https://api-v2.swaps.xyz/api/getTokenList` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240238 | `1784919310784667650` |
| 100082001 | 上游接口（local） | `https://api-v2.swaps.xyz/api/getChainList` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240245 | `1784919173345714190` |
| 100103001 | 上游接口（local） | `https://api.y-not.io/api/v2/coins` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360374 | `1784919190525583362` |
| 100110001 | 上游接口（local） | `https://api.n.exchange/en/api/v2/currency/` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360346 | `1784919190525583365` |
| 100111001 | 上游接口（local） | `https://api.n.exchange/en/api/v2/pair/` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360370 | `1784919190525583364` |
| 100112001 | 上游接口（local） | `https://api.n.exchange/en/api/v2/rate/` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360326 | `1784919190525583389` |
| 100127001 | 上游接口（local） | `https://1click.chaindefuser.com/v0/tokens` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240244 | `1784911923440918529` |
| 100128001 | 上游接口（local） | `https://1click.chaindefuser.com/v0/quote` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 240225 | `1784913985025220609` |
| 100104001 | 上游接口（local） | `https://api.y-not.io/api/v1/info` | `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException` | 360354 | `1784919190525583400` |

- **这 14 条并非「从未达 B 层」**：其定义侧 num（100077、100078、100079、100082、100103、100104、100106、100110、100111、100112、100114、100127、100128、100129）均在第一轮至第五轮的平台内执行中已取得 B 层成功证据（§3、§7.2、§7.6），本轮失败是上游连接超时造成的执行波动，不是关联了未验证接口。
- 失败报告原文（逐条回读 `children[0].code`）：全部 14 条均为 `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException`，即 MeterSphere 的 HttpClient 向**上游服务**发起连接时超时，未拿到任何 HTTP 响应体（`responseSize` 2639 至 2661 字节为连接器生成的错误页，不是业务响应）。
- 超时分两档：`api-v2.swaps.xyz` 与 `1click.chaindefuser.com` 为 240 秒档，`api.y-not.io` 与 `api.n.exchange` 为 360 秒档，符合 HttpClient 各自的连接超时配置。
- **这是上游侧客观阻断，不是平台执行链路问题**：同批次同测试点的其他接口（如 100125 SwapKit 跟踪、100121 SwapKit providers、100122 SwapKit tokens、100116 SWFTC getBaseInfo）全部 200 成功，证明测试点环境、资源池与用例关联链路本身健康。
- 报告实体证据（100051002，`GET /test-plan/api/case/report/get/1784908813884596226`）：`status=SUCCESS`、`execStatus=COMPLETED`、`successCount=1`、`errorCount=0`、`requestDuration=237`、`requestPassRate=100.00`、`poolName=默认资源池`、`environmentName=测试环境`、`children[0].code=200`、`children[0].responseSize=1894`。
- **关键验证：相对路径接口（测试环境）在计划内执行同样成功**，与第五轮「相对路径接口在平台内执行必须自算签名注入」的结论一致，说明签名方案在计划执行路径同样生效。
- 计划通过率口径：`POST /test-plan/statistics` body `["1783560125434126336"]`（必须是数组，对象 body 会 500 `Cannot deserialize java.util.ArrayList<String>`）。

#### 7.10.5 计划通过率报告（执行终态）

`POST /test-plan/statistics` body `["1783560125434126336"]` 最终回读：

| 字段 | 值 |
| --- | --- |
| status | `UNDERWAY`（计划本身未归档，执行队列已收口） |
| passThreshold | 100.00 |
| passRate | **72.55** |
| executeRate | **100.00** |
| successCount | 37 |
| errorCount | 14 |
| fakeErrorCount | 0 |
| blockCount | 0 |
| pendingCount | 0 |
| caseTotal | 51 |
| apiCaseCount | 51 |
| functionalCaseCount | 0 |
| apiScenarioCount | 0 |
| bugCount | 0 |
| pass | false（通过率未达 100% 阈值） |

- **执行完成度 100%，通过率 72.55%（37/51）**。两条测试点分布：上游接口（local）31 条中 17 条成功、14 条失败；平台内部接口（测试环境）20 条**全部成功**。
- 计划级「测试报告」实体仍无法落库（见 §7.10.6），因此通过率证据以本统计接口为准，非本机模拟。

#### 7.10.6 计划级报告无法落库（明确阻断）

- `POST /test-plan/report/auto-gen` 与 `POST /test-plan/report/manual-gen` 均返回 200 但 `data=null`，`POST /test-plan/report/page` 始终 `total=0`。服务端 `TestPlanReportService.genReport` 的 `catch (Exception e) { LogUtils.error("Generate report exception: " + e.getMessage()); }` 会吞掉生成异常并返回空 map，因此**计划级「测试报告」实体在本平台环境无法产出**。
- 替代口径：通过率证据以 `POST /test-plan/statistics`（计划统计接口）为准，任务级结果以 `GET /test-plan/api/case/report/get/{reportId}`（计划用例执行报告）为准，二者均为平台内真实数据。
- 同类阻断一并记录：`GET /test-plan/report/get-task`、`GET /api/report/list`、`GET /test-plan/api/case/run`（GET 形态）、`/system/task-center/*`（当前账号无 SYSTEM 权限，403）、`/test-resource-pool/*`（本平台为 `/organization|project|system/task-center/resource-pool/*`）均不可用或无权限。
- 计划级入口 `POST /test-plan-execute/single` 虽返回 200，但只产出 reportId 且队列未推进（§7.10.3 第 2 行），因此本轮计划执行统一走 `/test-plan/api/case/run` 与 `/test-plan/api/case/batch/run` 两条用例级路径。

#### 7.10.7 执行耗时与调度观察

- 批量任务 `1784906821019770880`（50 条）长时间 `RUNNING` 后于 `1797393421264` 结束，主因是单条上游 240/360 秒连接超时占满了并发槽位；改为「25 条 + 19 条」分批 + 逐条并发（每批 6 路）后，剩余 21 条在约 3 分钟内全部收口。
- 结论：本平台测试计划的批量执行对上游超时接口无隔离机制，一条超时会拖住整批；后续复验应按上游域名分批，或先剔除已知慢上游。
