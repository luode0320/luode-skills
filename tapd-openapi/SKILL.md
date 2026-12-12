---
name: tapd-openapi
description: '适用于用户给出 tapd.cn 链接，或需要经 TAPD OpenAPI 读写需求、缺陷、评论等数据时。边界：凭据默认来源为知识库 `60-Secrets/`，项目配置与环境变量仅作运行时覆盖，禁止回显 Token 明文；禁止改用浏览器、网页、页面截图或网页自动化替代 API 通道。'
allowed-tools: Bash,Read,Glob,Grep
---

# TAPD OpenAPI Skill

## 触发规则（tapd.cn 链接自动触发）

- 用户消息中出现 `https://www.tapd.cn` 或任意 `tapd.cn` 链接时，自动命中本 skill，不需要用户额外说“用 TAPD skill”；本 skill 负责把请求交给 `tapd-cli` 执行。
- 从链接解析定位信息：`{TAPD_SITE_URL}/tapd_fe/{workspace_id}/{module}/detail/{id}`（story→需求、bug→缺陷、task→任务、iteration→迭代），先检查并使用 `tapd-cli`，单条查询和批量操作都适用。
- CLI 明确不支持所需实体、字段或操作时，先在该 CLI 能力范围内用已有实体组合查询或改用 CLI 的通用子命令补齐；仍无法完成时向用户说明命令能力缺口与所需数据，不进入浏览器。
- **TAPD 强制 CLI 通道（最高优先级）**：TAPD 的查询、创建、更新、评论、工时、流转、附件、Wiki 与批量操作一律通过 `tapd-cli` 完成。绝对禁止使用任何浏览器、网页读取、页面截图、富文本页面渲染确认、GUI 点击、agent-browser、Chrome Plugin、Chrome DevTools MCP、Playwright、Selenium 或 Browser Use Cloud；即使用户明确要求“打开 TAPD 页面”，也只执行 CLI 能覆盖的数据操作，并说明页面操作不在 TAPD 通道内。
- 网页读取失败、浏览器已有登录态、页面已打开、CLI 报参数错误、凭据缺失或鉴权失败，都不是切换浏览器的理由。凭据问题按 `tapd-env-bootstrap` 与本文件环境预检处理；CLI/API 通道不可用时如实报告阻断并停止，不伪造结果。

### 委派语义识别与路由（强制，防止误留在纯查询）

链接解析到 story/bug/task 实体后，先判断用户当前意图类型，精准路由：

- **修复补录**（“新增一个 bug，记录这次修复”“补录任务并填写工时”）→ 按 [修复补录与工时登记](references/completed-fix-and-timesheet.md) 创建或补充记录；已有修复事实只记录和核验，不重新进入任务执行流水线。
- **纯信息查询**（仅问具体字段、状态、进度、负责人等，如"这条需求什么状态""负责人是谁"）→ 停留在本 skill，只读展示，不升级为执行。
- **分析意图（"看一下这个任务 / 看看任务"）** → 联动 `tapd-task-executor` 走单任务分析工作流：聚焦于代码与业务调研，在 TAPD 上发布标准五要素【分析结论评论】，不擅自开工代码实现。
- **完善意图（"完善这个任务 / 完善任务"）** → 联动 `tapd-task-executor` 走任务完善工作流：说明任务描述不清楚，根据代码库与业务现状补充完善需求内容与规格说明（更新 description 或发布完善评论）。
- **批量扫描与清任务（"扫描tapd [xx], 清任务 / 开始做tapd[xx]任务 / 开始做tapd任务"）** → 联动 `tapd-task-executor` 走清任务流水线：按优先级从高到低逐个推进，分析后若可做立刻开工（开工评论 → 编码自测 → 代码完成即本地commit → 总结评论 → 流转待版本验证并指派测试），闭环一个再推进下一个。
- **普通委派处理**（覆盖"处理一下""这个能不能做""帮我搞定"等表达）→ 默认联动 `tapd-task-executor` 走完整自动化契约，不要停在对话里反复确认是否要去仓库看代码；授权边界与评论 @ 规则以 `tapd-task-executor` 为准。

## 环境预检（强制，未配置即阻断）

命中本 skill 后、调用任何 TAPD API 前，必须先做一次环境预检：

1. 检查 `TAPD_TOKEN` 是否已注入且非空（只判断有无，**禁止回显 Token 明文**），同时检查 `TAPD_API_ENDPOINT`、`TAPD_WORKSPACE_IDS`。
2. `TAPD_TOKEN` 为空或未注入 → **阻断当前 TAPD 任务**（其他非 TAPD 任务不受影响），并向用户输出以下配置指引：
   - **优先按本机真源配置**：TAPD 环境变量的真实存放位置与注入机制以 `tapd-env-bootstrap` 为准（Windows 用户级环境变量注入 + `~/.tapd/env.sh` 真源文件；WSL 侧通过 `~/.bashrc` source 加载）。Token 获取入口：TAPD 开放平台 `https://www.tapd.cn/open_platform/open_api_redirect`。
   - **兜底通用方式**：仅当当前机器不存在 `tapd-env-bootstrap` 或未配置真源时，才回退到项目级配置（如 `.codex/config.toml` 的 `[shell_environment_policy.set]`）或直接注入环境变量；`TAPD_API_ENDPOINT = "https://api.tapd.cn"`、`TAPD_SITE_URL = "https://www.tapd.cn"` 保持默认。
   - 配置完成后需重启会话/应用，环境变量才会注入生效；当前会话内可用临时 `export` 应急。
3. `TAPD_TOKEN` 已配置但 `TAPD_WORKSPACE_IDS` 为空 → 不阻断，但提示用户补齐；若链接中可解析出 workspace_id，可用该值继续本次调用。
4. 预检通过后首个 API 调用若返回鉴权失败，按下方「失败处理」执行，不重复预检。

## 环境变量

调用 API 时**直接引用环境变量**，禁止硬编码：

| 变量 | 用途 |
|------|------|
| `TAPD_API_ENDPOINT` | API 唯一端点 |
| `TAPD_TOKEN` | Bearer Token（**禁止泄露**） |
| `TAPD_WORKSPACE_IDS` | 项目 ID 列表（逗号分隔），**优先使用** |
| `TAPD_WORKSPACE_ID` | 单个项目 ID（兼容旧配置，`TAPD_WORKSPACE_IDS` 为空时降级） |
| `TAPD_SITE_URL` | 前端站点域名（拼实体链接用） |
| `TAPD_ENTRY_TYPE` | 当前实体类型 |
| `TAPD_ENTRY_ID` | 当前实体 ID |
| `TAPD_COMMENT_ID` | 触发评论 ID |
| `TAPD_COMMENT_ROOT_ID` | 根评论 ID |
| `TAPD_NPC_ROLE` | NPC 登录名（写评论时作为 `author`） |
| `TAPD_USER_NAME` | 触发用户名 |
| `TAPD_CONTEXT` | 上下文链接/描述（若有） |
| `BOT_URL` | 企业微信群机器人 webhook（可选，仅发送群消息时） |
| `CURRENT_USER_NICK` | 当前用户昵称（可选，用于待办/工时等查询） |

## 调用方式

```bash
# Workspace 列表（多个时需逐一调用再汇总）
WS_LIST=${TAPD_WORKSPACE_IDS:-$TAPD_WORKSPACE_ID}

# GET
curl -s -H "Authorization: Bearer $TAPD_TOKEN" \
  "${TAPD_API_ENDPOINT}/{path}?workspace_id={id}&其他参数"

# POST（表单，推荐用于含 HTML 的字段如评论）
curl -s -X POST -H "Authorization: Bearer $TAPD_TOKEN" \
  --data-urlencode "workspace_id={id}" \
  --data-urlencode "其他参数=值" \
  "${TAPD_API_ENDPOINT}/{path}"

# POST（JSON）
curl -s -X POST -H "Authorization: Bearer $TAPD_TOKEN" \
  -H "Content-Type: application/json" \
  "${TAPD_API_ENDPOINT}/{path}" -d '{"workspace_id":"{id}",...}'

# 查看详细参数（按需查阅，只 cat 当前任务需要的文档）
cat ./references/{模块}/{文件名}.md
```

## 关键规则

> 触发条件：通过 TAPD OpenAPI 或 tapd-cli 读写条目、评论、附件时，按本节关键规则执行。

- 执行入口统一为 tapd-cli，不写含注释的多行 shell 赋值脚本；CLI 不可用时先恢复 CLI 环境。
- 评论 description 必须是 HTML（p 标签包裹），Markdown 不渲染；GET 查询与 POST 写入不可混用。
- ID 与字段纪律：调用前必须把短 ID 转长 ID，自定义字段先查 custom_fields_settings，状态值只取合法枚举；创建人必须是 Token 绑定的真实员工姓名，禁止占位名与随意取名（该字段服务端只读，误建只能作废重开）。
- Bug 版本每次实时查询当前迭代与版本候选值，不得写死或复用上次结果。
- 凭据默认来源为知识库 `60-Secrets/`（按 `knowledge-flow` 凭据路由经索引表取），项目配置与环境变量仅作运行时覆盖；禁止在过程性输出中回显凭据原值。

本节细则（完整规则清单、评论命令模板与实体链接格式）见 references/key-rules.md，按需读取。

## 输出规范（列表结果必须逐条列）

向用户输出 story / bug / task 列表时：

1. **一条一行，禁止合并**：每个单子占独立的列表项，禁止把多个单号塞进同一行、同一个表格单元格，或压缩成「xx 类 8 个」这种统计口径。用户要的是可点、可逐条处理的清单，不是汇总。
2. **标题即链接**：写成 `- [标题](详情页URL) — 状态 / 优先级`，让用户直接点标题跳转，不要只给裸单号或裸 URL。
3. **19 位单号全量**：需要展示 ID 时一律完整输出，禁止截断成 `...000187`。
4. **分组只用小标题**：按迭代/状态分组时用小标题分段，段内仍然一条一行。
5. **确实很多时**：先给总数，再按分组全量列出；要省略必须问用户，不要自作主张只列一部分。

## 失败处理

读取接口最多 **2 次**（原始 + 1 次降级），禁止反复重试。创建、状态更新或工时登记若返回超时或未知结果，先按 [修复补录与工时登记](references/completed-fix-and-timesheet.md) 回读确认，不套用读取降级流程盲目重发写请求。

1. GET 失败 → 探测：`curl -s -H "Authorization: Bearer $TAPD_TOKEN" $TAPD_API_ENDPOINT/users/info`
2. 探测也失败 → Token 无效，告知用户
3. 探测成功 + GET 返回 `invalid request_name` → POST 同一端点（仅传 `workspace_id` + `id`）
4. POST 也失败 → 说明无法读取，基于已知上下文尽力完成

---

> 【API 索引】详见 [references/api-index.md](references/api-index.md)，按需读取。
## 辅助脚本

| 脚本 | 用途 |
|------|------|
| `references/tcases/scripts/parse_xmind_tcases.py` | XMind → 测试用例 JSON |
| `references/tcases/scripts/parse_excel_tcases.py` | Excel → 测试用例 JSON |
| `scripts/search_wiki.py` | Wiki 全文搜索 |
| `scripts/tapd_client_stdlib.py` | 纯标准库 TAPD 客户端（projects/stories/bugs/iterations/releases/get/post，吸收自外部） |
