---
schema_version: 1
template_version: 1
doc_id: "TEST-MSP-EXCHANGE-20261216"
doc_type: "test_record"
source_ids: ["SRC-MSP-EXCHANGE-001", "REQ-MSP-EXCHANGE-001", "AC-01", "AC-02", "AC-03", "AC-04", "AC-05", "AC-06", "CYCLE-01"]
status: "accepted"
version: "v1.0"
current_slice: "CYCLE-01"
updated_at: "2026-12-16 15:15:00"
baseline_commit: "847b3174ac6f23855d5b7b3cfa32ced150ce3df7"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# MeterSphere exchange 低通过率归因与复验测试记录

结论：本轮真实执行的九项测试全部按计划层级执行并留下可复跑证据，用例总数 51、成功 37、失败 14、跳过 0，平台写接口执行数为 0；影响：14 条连接超时失败的归因收敛为「H4 执行节点到上游连接故障」主假设并保留 H1 互斥分支，9 条未达只读接口与 30 条写候选边界完成逐条登记；范围：测试计划 51 条用例的失败归因、9 条未达只读接口逐条取证、30 条写候选只配置不执行边界、100032 开关状态核实与九项真实测试证据登记；非范围：节点侧四段探针未执行、平台全局配置未改动、未做任何写接口调用、未提交 Git；变化：新增本测试主文档作为本轮唯一测试证据落点；完成标准：九项测试的退出码、汇总行与证据位置全部登记，未验证项明确标注原因与人工验证步骤；术语说明：本记录中的「写候选」指平台内 30 条会产生业务副作用的接口定义，只做配置登记不调用；验证状态：平台统计、用例、报告与定义已在本轮同源只读通道现查取证。

## 图片资产决策与边界

- 图片资产决策：N/A（原因：本记录为纯文本测试执行记录，逐条证据用表格与命令输出登记，不需要截图、界面原型或视觉对比图片；证据：本记录全文无 Markdown 图片引用）。
- 生成与引用：本轮不生成图片；如后续需平台截图佐证，按 delivery-rules 图片策略落到 `doc/data/images/` 并登记 `IMG-*`。

## 测试范围与环境

| 项目 | 内容 |
| --- | --- |
| 被测对象 | MeterSphere 测试计划 `1783560125434126336`（界面显示 ID `100001`） |
| 平台地址 | `https://192.168.2.18:19446`，组织 `1774829281554931712`，项目 `1776279657651150848` |
| 外部只读仓库 | `EXT-001` = `G:/home/luode/EllipalFinance-go`，分支 `dev`，提交 `303889b6b212e0a773cdfea975b98d56d0aac107`，只读不写入 |
| 主机仓库 | `G:/home/luode/luode-skills`，分支 `main`，基线提交 `847b3174ac6f23855d5b7b3cfa32ced150ce3df7` |
| 用例总数 | 51（成功 37、失败 14、跳过 0） |
| 写操作边界 | 本轮平台写接口调用数为 0；30 条写候选只配置不执行；`100032` 不翻转、不恢复 |
| 凭据处理 | 只登记请求头名称与长度，凭据、会话令牌与密钥原值不落盘、不回显 |

## 测试分层与执行汇总

| 测试 ID | 层级 | 对应任务 | 命令或只读请求 | 退出码 | 用例总数 | 通过 | 失败 | 跳过 | 关键输出摘要 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `TEST-01` | 只读取证层 | `TASK-01` | `python -X utf8 backend-rules/scripts/metersphere_client.py --profile exchange selftest`；6 页 OpenAPI 分页 | 0 | 115 | 115 | 0 | 0 | 自检 8 项全部 `passed=true`；分页 20、20、20、20、20、15，去重后 115 条 |
| `TEST-02` | 只读取证层 | `TASK-02` | `python -X utf8 G:/tmp/msp_probe_20261216.py` | 0 | 9 | 9 | 0 | 0 | 9 个域名均输出 DNS、TCP、TLS、TTFB 与 HTTP 状态；全部落在 `198.18.0.0/16` fake-IP 网段 |
| `TEST-03` | 真实请求层 | `TASK-01`、`TASK-02` | 同源只读 `POST /test-plan/statistics`、`POST /test-plan/api/case/page`、`GET /test-plan/api/case/report/get/{reportId}`、`GET /api/definition/get-detail/{defId}`、`GET /api/case/get-detail/{apiCaseId}`、`GET /project/task-center/resource-pool/options` | 200 | 51 | 37 | 14 | 0 | 统计 `passRate=72.55`、`caseTotal=51`、`successCount=37`、`errorCount=14`；分页 `total=51`；14 条报告均为 `ConnectTimeoutException` |
| `TEST-04` | 只读取证层 | `TASK-03`、`TASK-04` | `git rev-parse`、`git grep` 只读检索 `EXT-001` | 0 | 39 | 39 | 0 | 0 | HEAD 未漂移；9 条只读落点与 30 条写候选路由状态全部可定位；`getBlacklist` 与 `push/tasks` 零命中 |
| `TEST-05` | 复验层 | `TASK-05` | `python -X utf8 planning-rules/scripts/check_plan_readiness.py <计划文档> --tier full --explain` | 0 | 9 | 9 | 0 | 0 | 首行 `PLAN READINESS: READY (tier=full)`，九项检查全 OK |
| `TEST-06` | 文档门禁层 | `TASK-05` | `validate_engineering_docs.py --profile implementation_cycle` 与 `--profile style_regression` | 0 | 2 | 2 | 0 | 0 | 两次均 `valid=true`、`status=PASS`、`errors=[]` |
| `TEST-07` | 文档门禁层 | `TASK-05` | `python -X utf8 delivery-rules/scripts/check_punctuation.py --lang zh` 分别校验三份文档 | 0 | 3 | 3 | 0 | 0 | 三次均输出 `punctuation: ok` |
| `TEST-08` | 文档门禁层 | `TASK-05` | `rm -f G:/tmp/msp_*`、`ls G:/tmp/msp_*`、浏览器工作标签关闭、后台任务回读 | 0 | 1 | 1 | 0 | 0 | 临时文件已删除且回读 `No such file or directory`；工作标签已关闭、用户原标签页保留；后台任务无运行中条目 |
| `TEST-09` | 文档门禁层 | `TASK-05` | `python -X utf8 knowledge-flow/scripts/knowledge_index.py check`、`audit_vault_knowledge.py --json`、`knowledge_index.py query --keyword 低通过率` | 0 | 3 | 3 | 0 | 0 | 新增知识库笔记已挂载 MOC；违规数与写入前基线同为 10（本轮新增 0）、死链 0、本笔记不在未挂载清单、检索可命中 |

## 逐项测试证据

### TEST-01 平台只读通道自检与定义分页

- 命令：`python -X utf8 backend-rules/scripts/metersphere_client.py --profile exchange selftest`
- 退出码：0
- 汇总行：`"ok": true`，8 项检查全部 `passed=true`，分别为「九行原文顺序与空行占位」「方法统一大写」「无请求体序列化为空字节串」「请求体紧凑序列化且保留中文」「签名头含方案与 AppID」「带项目时输出 X-MS-Project-Id」「GET 不带 Content-Type」「三段式校验拒绝非法密钥」。
- 命令：6 次 `metersphere_client.py --profile exchange request --path "/api/v1/api-definitions?page=$i&page_size=20" --method GET --project-id 1776279657651150848`
- 退出码：0
- 汇总行：分页条目数 20、20、20、20、20、15，合计 115 条，去重后仍为 115 条。
- 证据位置：`G:/tmp/msp_openapi_1.json` 至 `G:/tmp/msp_openapi_6.json`，收口时由 `TEST-08` 删除并回读确认不存在。

### TEST-02 本机 L1 四段探针

- 命令：`python -X utf8 G:/tmp/msp_probe_20261216.py`
- 退出码：0
- 用例总数：9 个上游域名，通过 9、失败 0、跳过 0。
- 汇总行：9 个域名均输出 DNS、TCP、TLS、TTFB 与 HTTP 状态；全部域名解析到 `198.18.0.175` 至 `198.18.0.183`。
- 证据边界：全部落在本机代理 fake-IP 网段，只能证明本机侧可达，不作为执行节点 `task-runner:8000` 的证据，`GAP-NODE-PROBE-01` 保持开启。
- 可复跑性：探针脚本原文登记在本记录追踪附录「本机 L1 四段探针脚本全文」；收口时已从该附录重建临时文件复跑一次，退出码 0、9 个域名四段齐全、全部落在 `198.18.0.0/16`，重建产物同样已删除。

### TEST-03 平台同源只读取证

- 请求头：`CSRF-TOKEN`、`X-AUTH-TOKEN`、`ORGANIZATION`、`PROJECT`、`Content-Type`，值不落盘。
- 关键输出：统计 `status=COMPLETED`、`passThreshold=100.00`、`passRate=72.55`、`executeRate=100.00`、`successCount=37`、`errorCount=14`、`fakeErrorCount=0`、`blockCount=0`、`pendingCount=0`、`caseTotal=51`、`apiCaseCount=51`、`pass=false`。
- 关键输出：用例分页 `data.total=51`、`data.list` 长度 51，状态分布 `SUCCESS=37`、`ERROR=14`；51 个 `lastExecReportId` 去重后为 51 个。
- 关键输出：14 条失败报告 `status=ERROR`、`execStatus=COMPLETED`、`successCount=0`、`errorCount=1`、`poolName=默认资源池`、`environmentName=服务商上游目录（local）`、`children[0].code` 均为 `Non HTTP response code: org.apache.http.conn.ConnectTimeoutException`、响应体 2639 至 2661 字节。
- 关键输出：资源池 `id=100001100001`「默认资源池」子节点 `task-runner:8000`。
- 关键输出：51 条用例与接口定义逐字段比对，一致 49 条、差异 2 条（`100051001` 与 `100001001`，差异字段均为 `body` 与 `children`，两条执行结果均为 `SUCCESS`）。
- 关键输出：14 条失败用例配置与定义逐字段一致，`authType=NONE`、`connectTimeout=60000`、`responseTimeout=60000`、无断言与前后置脚本。
- 关键输出：37 条成功用例按上游域名分层为内部 20、`exolix.com` 4、`api.changenow.io` 4、`api.simpleswap.io` 3、`api.swapkit.dev` 3、`www.swftc.info` 3；四个失败域名在成功集合中为零；每域名抽样一条报告均为 HTTP 200。
- 失败项：环境清单七个候选端点全部返回 500 `No static resource`，登记 `GAP-ENV-REREAD-01`。
- 证据位置：计划文档「本轮执行实测证据」各表。

### TEST-04 外部只读仓库落点核对

- 命令：`git rev-parse HEAD`、`git grep -n "func partnerAuth|func md5Signature|func Authenticate|func Sign|EnableDebug" -- middleware internal utils`、`git grep -n "reportMsg" -- internal/router`、`git grep -n "getBlacklist" -- internal/router`。
- 退出码：0
- 汇总行：HEAD 等于基线 `303889b6b212e0a773cdfea975b98d56d0aac107`，分支 `dev`；`partnerAuth` 第 99 行、`md5Signature` 第 145 行、`Authenticate` 第 64 行、`utils/authSign/sign.go:47` 的 `Sign`、`internal/provider/changelly/util.go:28` 的 `Sign`、`internal/controller/v1/debug.go:262` 的 `EnableDebug`、`utils/log/zapWrapper.go:42` 的 `EnableDebug = false` 全部可定位；`reportMsg` 位于 `internal/router/v1/exchange.go:53`；`getBlacklist` 与 `push/tasks` 在 `internal/router` 零命中。
- 用例总数：39 项落点核对（9 条只读接口 + 30 条写候选路由），通过 39、失败 0、跳过 0。
- 证据位置：计划文档「9 条未达只读接口本轮实测」与「30 条写候选核对与零执行审计」两表。

### TEST-05 至 TEST-08 文档门禁与清理

- `TEST-05`：`python -X utf8 planning-rules/scripts/check_plan_readiness.py doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md --tier full --explain`，退出码 0，首行 `PLAN READINESS: READY (tier=full)`，九项检查全部 `[OK]`。
- `TEST-06`：`python -X utf8 delivery-rules/scripts/validate_engineering_docs.py --profile implementation_cycle --doc <计划文档> --root .` 与 `--profile style_regression --doc <6-review 文档> --root .`，退出码均为 0，`valid=true`、`status=PASS`、`errors=[]`。
- `TEST-07`：`python -X utf8 delivery-rules/scripts/check_punctuation.py --lang zh` 分别校验计划文档、6-review 记录与本测试主文档，三次均输出 `punctuation: ok`，退出码 0。
- `TEST-08`：`rm -f G:/tmp/msp_probe_20261216.py G:/tmp/msp_openapi_1.json ... G:/tmp/msp_openapi_6.json G:/tmp/msp_probe_out.json` 执行后回读 `ls G:/tmp/msp_*` 返回 `No such file or directory`、退出码 2；本会话工作标签 1140006360 已关闭，标签组折叠后保留用户原平台页 1140006351；后台任务清单返回 `No local background tasks in this session.`；`PROJECT_CURRENT.md` 回读 110 行全部为 CRLF。
- 汇总行：`TEST-05` 至 `TEST-08` 通过 4、失败 0、跳过 0。

### TEST-09 知识库沉淀校验

- `TEST-09`：`python -X utf8 knowledge-flow/scripts/knowledge_index.py check` 退出码 0，违规数与本轮写入前基线同为 10（本轮新增 0）、死链 0、本笔记不在未挂载清单；`audit_vault_knowledge.py --json` 输出 `scanned_notes=596`、冲突候选组 43 组且不含本轮新增笔记；`knowledge_index.py query --keyword 低通过率` 命中新增笔记。
- 沉淀产物：知识库 `20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md`，挂载到 `30-MOCs/研发流程与Skill治理-MOC (1).md`；笔记只登记凭据指代，不含凭据原值。
- 汇总行：`TEST-09` 通过 1、失败 0、跳过 0。

## 未验证项与人工验证步骤

| 编号 | 未验证内容 | 原因 | 人工验证步骤 | 恢复后可重入任务 |
| --- | --- | --- | --- | --- |
| `GAP-NODE-PROBE-01` | 14 条连接超时失败在执行节点 `task-runner:8000` 的 DNS、TCP、TLS、TTFB 四段实测证据 | 本轮无节点登录授权与执行通道；本机 L1 探针因 fake-IP 只证明本机侧，不作节点证据 | 由环境负责人在 `task-runner:8000` 对四个失败域名执行无业务凭据四段探针，回传逐段耗时与失败形态；探针超时或重置即归 H4，收到 HTTP 404 或 5xx 归 H1，收到 401、403、400、422 归 H2 | `TASK-02`、`TASK-05` |
| `GAP-ENV-REREAD-01` | 环境 `1776321782690390016` 与 `1776315082541408256` 的 host 覆盖与 `httpConfig` 直接回读 | 七个候选只读端点全部返回 500 `No static resource`，平台未暴露环境清单只读接口 | 由环境负责人提供平台环境列表只读导出，或修复只读端点后重新回读两个环境的 host 覆盖与 httpConfig | `TASK-01` |
| `GAP-100032-STATE-01` | 全局 `log.EnableDebug` 的当前值 | `internal/router/v1/debug.go` 只暴露 `POST /enableDebug`，全量路由与控制器检索确认不存在只读查询端点；本轮不调用该接口 | 由环境负责人只读检查服务进程启动时间、日志或配置，或审计 `EnableDebug` 调用记录；如确需恢复须单独授权写操作 | `TASK-04` |
| `GAP-PLAN-GATE-REF-01` | 计划门禁参考文件 `planning-rules/references/plan-output-gate.md` | 该文件在本仓库不存在 | 规则维护者补齐参考文件后，按新参考复核本计划 | `TASK-05` |
| `GAP-SOURCE-DRIFT-01` | 来源文档与平台现查的状态与报告差异 | 来源文档记 `UNDERWAY`，平台现查 `COMPLETED`，9 条失败报告 ID 与 2 条成功样本报告 ID、耗时或大小不同 | 由来源文档维护者在后续迭代更新来源文档；本轮以计划差异表与平台现查为准 | 无需重入，已登记 |
| `GAP-EXT-REPORTROUTE-01` | 来源文档记载的报告路由路径 | 来源写 `internal/router/v1/reportMsg.go`，实际路由在 `internal/router/v1/exchange.go:53`，控制器在 `internal/controller/v1/reportMsg.go` | 以计划 `EXT-001` 引用表与源码检索结果为准，不修改 `EXT-001` | 无需重入，已登记 |

## 写候选零执行审计

| 审计项 | 结果 |
| --- | --- |
| 30 条写候选发起次数 | 0 |
| `100032` `enableDebug` 调用次数 | 0 |
| `100022`、`100029`、`100030`、`100021` 恢复动作次数 | 0 |
| 平台配置修改次数 | 0 |
| 平台只读请求核对 | 统计、51 条用例分页、14 条失败报告、6 条成功抽样报告、资源池、39 组定义与用例详情、环境候选端点，全部为 GET 或只读 POST |
| 复验后平台状态 | `caseTotal=51`、`successCount=37`、`errorCount=14`、`passRate=72.55`、51 个报告 ID 去重后仍为 51 且与本轮开始时一致，无新增执行痕迹 |

## 证据位置

| 证据 ID | 证据内容 | 落点 |
| --- | --- | --- |
| `EVIDENCE-01` | 平台统计、51 条用例、14 条失败报告、资源池、51 条配置比对与来源差异 | 计划文档「本轮执行实测证据」与「统计基线与来源差异」 |
| `EVIDENCE-02` | 14 条连接超时失败逐条事实、四类假设判据与节点探针请求单 | 计划文档「14 条连接超时失败用例逐条矩阵」「本轮执行实测证据」 |
| `EVIDENCE-03` | 9 条未达只读 B 层逐条事实、`EXT-001` 落点与复验门槛 | 计划文档「9 条未达只读接口本轮实测」 |
| `EVIDENCE-04` | 30 条写候选核对、分组计数、零执行审计与 `100032` 状态 | 计划文档「30 条写候选核对与零执行审计」「100032 开关状态核实」 |
| `EVIDENCE-05` | 本机 9 域名 L1 探针结果与成功用例分层抽样 | 计划文档「本机 L1 四段探针复跑」「37 条成功用例按上游域名分层抽样」 |
| `EVIDENCE-06` | 文档闸门、风格回归、交接段与清理回读结果 | 计划文档「落盘闸门自检表」、6-review 记录、`PROJECT_CURRENT.md` 顶部交接段 |
| `EVIDENCE-07` | 跨项目可复用方法论按 `knowledge-flow` 沉淀并通过索引校验的结果 | 计划文档「跨项目经验沉淀落点」、知识库 `20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md` 与 `30-MOCs/研发流程与Skill治理-MOC (1).md` |

## 追踪附录
- 来源对象：`SRC-MSP-EXCHANGE-001`；需求：`REQ-MSP-EXCHANGE-001`；周期：`CYCLE-01`；验收：`AC-01` 至 `AC-06`。
- 任务与测试：`TASK-01` 至 `TASK-05` 对应 `TEST-01` 至 `TEST-09`。
- 附录维护规则：执行附录与追踪附录连续位于文末，后续不得新增业务章节；本记录仅对应本轮复验轮改动，后续修订须追加复查记录。

### 本机 L1 四段探针脚本全文
本轮执行的探针脚本为收口前的临时文件，已按清理要求删除。为保证 `TEST-02` 可复跑，脚本全文登记在此，接手人可按下列内容重建为临时文件后重跑。

```python
# -*- coding: utf-8 -*-
"""本机 L1 四段探针:对 9 个上游域名做 DNS、TCP、TLS、TTFB 探测,不携带任何业务凭据。

最近修改时间: 2026-12-16 新增,用于 MeterSphere exchange 归因取证。
"""
import json
import socket
import ssl
import time

DOMAINS = [
    "api-v2.swaps.xyz",
    "1click.chaindefuser.com",
    "api.y-not.io",
    "api.n.exchange",
    "api.changenow.io",
    "exolix.com",
    "api.simpleswap.io",
    "api.swapkit.dev",
    "www.swftc.info",
]
TIMEOUT_SECONDS = 10
FAKE_IP_PREFIX = "198.18."


def dns_probe(domain):
    """解析域名并返回首个 A 记录地址与耗时毫秒。"""
    started = time.time()
    try:
        infos = socket.getaddrinfo(domain, 443, proto=socket.IPPROTO_TCP)
        address = infos[0][4][0]
        return address, round((time.time() - started) * 1000, 1), ""
    except OSError as error:
        return "", round((time.time() - started) * 1000, 1), type(error).__name__


def tcp_probe(domain):
    """建立 TCP 连接并返回耗时毫秒与失败形态。"""
    started = time.time()
    try:
        with socket.create_connection((domain, 443), timeout=TIMEOUT_SECONDS):
            return round((time.time() - started) * 1000, 1), ""
    except OSError as error:
        return round((time.time() - started) * 1000, 1), type(error).__name__


def tls_probe(domain):
    """完成 TLS 握手并返回协议版本、耗时毫秒与失败形态。"""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    started = time.time()
    try:
        with socket.create_connection((domain, 443), timeout=TIMEOUT_SECONDS) as raw:
            with context.wrap_socket(raw, server_hostname=domain) as tls:
                return tls.version(), round((time.time() - started) * 1000, 1), ""
    except OSError as error:
        return "", round((time.time() - started) * 1000, 1), type(error).__name__


def ttfb_probe(domain):
    """发起不带业务凭据的根路径 HEAD 请求并返回首字节耗时毫秒与 HTTP 状态。"""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    request = "HEAD / HTTP/1.1\r\nHost: {}\r\nUser-Agent: msp-l1-probe\r\nConnection: close\r\n\r\n".format(domain)
    started = time.time()
    try:
        with socket.create_connection((domain, 443), timeout=TIMEOUT_SECONDS) as raw:
            with context.wrap_socket(raw, server_hostname=domain) as tls:
                tls.sendall(request.encode("ascii"))
                data = tls.recv(64)
                elapsed = round((time.time() - started) * 1000, 1)
                first = data.split(b" ", 2)[1].decode("ascii", "replace") if b" " in data else "?"
                return elapsed, first, ""
    except OSError as error:
        return round((time.time() - started) * 1000, 1), "", type(error).__name__


def main():
    """对全部域名逐段探测并输出结构化结果。"""
    results = []
    for domain in DOMAINS:
        address, dns_ms, dns_err = dns_probe(domain)
        tcp_ms, tcp_err = tcp_probe(domain)
        tls_version, tls_ms, tls_err = tls_probe(domain)
        ttfb_ms, http_status, ttfb_err = ttfb_probe(domain)
        results.append({
            "domain": domain,
            "resolved_ip": address,
            "dns_ms": dns_ms,
            "dns_error": dns_err,
            "tcp_ms": tcp_ms,
            "tcp_error": tcp_err,
            "tls_version": tls_version,
            "tls_ms": tls_ms,
            "tls_error": tls_err,
            "ttfb_ms": ttfb_ms,
            "http_status": http_status,
            "ttfb_error": ttfb_err,
            "evidence_scope": "L1-local-only",
            "fake_ip": address.startswith(FAKE_IP_PREFIX),
        })
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

重建与重跑方式：把上述内容按 UTF-8 无 BOM、LF 写为临时文件 `G:/tmp/msp_probe_20261216.py`，执行 `python -X utf8 G:/tmp/msp_probe_20261216.py`，退出码 0 且输出 9 条结果即复现成功；执行后按清理要求删除该临时文件。
