# 周报内网归档

结论：周报定稿后默认归档到公司内网知识库；影响：研发周报进入内网「周报」空间，团队可直接查阅；范围：只覆盖周报定稿的归档动作，不含周报生成口径与内网知识库服务本身；非范围：不改内网知识库源码，不改其他项目，不代替 Git 提交授权；变化：本规则按瘦身后归属落在 `delivery-rules`，端点契约按 2026-12-15 实测结果写死；完成标准：归档后能回读正文并与本地定稿一致，且目录归属正确；术语说明：周次目录是内网空间下按周期命名的目录，页面是挂在目录下的文档；验证状态：建目录、建页面、更新正文、删除四项均已在真实服务上实测通过。

## 触发与例外

- 周报定稿后直接归档。用户明确要求草稿、只保存本地或暂缓上传时，只交付本地稿。
- 汇总稿用于合并时，等合并稿定稿后归档一次，不对汇总稿与合并稿各归档一次。
- 用户要求上传已有周报时，优先用其指定文件，否则用当前周期已核对的最新定稿。
- 归档是规则默认动作，不等于授权任何 Git 写历史操作。

## 已确认的入口

| 项目 | 配置 |
| --- | --- |
| 公司内网 | `http://192.168.2.18:18080/` |
| API 基址 | `http://192.168.2.18:18080/api/v1` |
| 归档位置 | 研发部 → 周报 → 本期周次目录 |
| 「周报」空间 ID | `5d895c1e-5323-476f-831b-7b096516e8c7` |
| 本人周报标题 | `罗德` |
| 周次目录命名 | `2026-12-w3` 形态，年月加当月第几周 |
| Windows 入口 | `G:/home/luode/knowledge-cli.py`，由 CLI 读取已配置的认证 |

入口配置同时落在 `references/projects.json` 的 `weekly_report_archive` 节，以文件为准，本表为可读副本。

## 端点契约

以下端点与约束均为真实服务实测结果，不是推测。调用前先读本节，不要凭直觉拼请求。

| 用途 | 端点 | 请求体 | 必需请求头 | 关键响应 |
| --- | --- | --- | --- | --- |
| 列空间 | `GET /spaces?locale=zh-cn` | 无 | `Authorization`、`Accept-Language` | `data` **直接是数组**，不是 `data.items` |
| 列文档 | `GET /documents?locale=zh-cn&space_id=<space_id>&limit=100` | 无 | 同上 | `data.items`，含 `id`、`title`、`kind`、`parent_id`、`revision`、`tags`、`etag`、`latest_version_id`、`can_edit` |
| 读正文 | `GET /documents/<document_id>/versions/<version_id>/content?locale=zh-cn` | 无 | 同上 | 原始 markdown 文本 |
| 建目录 | `POST /folders?locale=zh-cn` | `locale`、`space_id`、`parent_id`、`title` | 同上加 `Idempotency-Key` | `data.id` 是目录自身 ID |
| 建页面 | `POST /documents?locale=zh-cn` | `locale`、`space_id`、`parent_id`、`title`、`summary`、`markdown`、`tags` | 同上加 `Idempotency-Key` | `data.document_id`、`data.version_id` |
| 更新正文 | `PUT /documents/<document_id>/content?locale=zh-cn` | `locale`、`markdown`、`summary` | 同上加 `If-Match` 与 `Idempotency-Key` | `data.version_id`、`data.unchanged` |
| 删除页面 | `DELETE /documents/<document_id>?locale=zh-cn` | 无 | 同上加 `If-Match` 与 `Idempotency-Key` | 200 后进入回收站 |

### 四个最容易踩空的点

1. **建目录必须打 `POST /folders`**。用 `POST /documents` 带 `kind: folder` 创建目录会返回 400（错误码 `INVALID_ARGUMENT`，消息为「请求 JSON 无效」），不是目录被创建。
2. **更新正文必须同时带 `If-Match` 与 `Idempotency-Key`**。缺 `If-Match` 返回 428「需要 If-Match 文档版本」；缺幂等键返回 400「需要有效幂等键」。
3. **响应字段名不是 `id`**。建页面 `POST /documents` 返回 `document_id` 与 `version_id`；更新正文 `PUT /documents/<id>/content` 实测读到的是 `version_id` 与 `unchanged`，`document_id` 从列表回读取，不假定响应里一定有。按 `id` 解析会把成功响应判成失败，进而重复创建同名页面。
4. **两个列表端点的响应结构不同**。`GET /spaces` 的 `data` 直接是数组；`GET /documents` 的 `data` 才是对象，取 `data.items`。把两者当同一种结构解析会直接抛异常。

### 删除的额外约束

- 删除前必须先读该文档当前 `etag`，带 `If-Match` 提交；不允许无条件删除。
- 删除只用于清理本次归档误建的多余页面，不用于清理历史归档。
- 删除进回收站，不等于物理移除；服务端没有公开的回收站查询接口，不声称已核验回收站。清理完成的判据是：在读全的列表里，被删页面的 ID 查不到，且目标页面的 ID 仍查得到。

## 归档流程

### 1. 校验入口与空间

先跑 `python -X utf8 G:/home/luode/knowledge-cli.py spaces`，确认网络、认证与目标空间都正常，核对返回的空间名与 ID。空间 `can_write` 为假时按阻断处理，不换空间、不换身份绕过。

CLI 输出在进程内解析，日志只记脱敏错误与必要归档结果。凭据原值不写日志、不写回复、不落盘。

### 2. 定位本期周次目录

用 `documents <space_id>` 列出全部条目，按 `parent_id` 还原层级，`kind=folder` 是目录。

- 周次归属以知识库实际归档为准：先看已有周次目录里页面对应的报告周期，再定本期目录名。
- 目录名按 `YYYY-MM-wN` 判定，跨月时按实际周期归月，不按归档当天归月。
- 目录 `parent_id` 为空串表示挂在空间根下，本人的周次目录统一挂在空间根，与其他成员同级。
- 列表触及上限时按 `next_cursor` 继续翻页；翻不全按阻断处理，不用「取同名第一个」凑数。

### 3. 确保周次目录存在

目录不存在时**必须建目录**，不能把页面挂到上一期目录下凑合。

- 端点是 `POST /folders?locale=zh-cn`，请求体 `locale`、`space_id`、`parent_id`、`title`。
- `parent_id` 传目标父目录的 ID；挂空间根时传空字符串。
- 必须带 `Idempotency-Key`；缺了返回 400「请填写目录名称和有效的幂等键」。
- 返回的 `data.id` 是目录自身 ID，后续上传的 `parent_id` 用它，不是它自己的 `parent_id`。
- 建完仍要回查列表确认目录真的存在，再进入下一步。

### 4. 判断新建还是更新

在目标周次目录下查本人同名页面（标题 `罗德`）。

- **不存在**：走「建页面」。
- **存在且正文一致**：不重复创建，直接返回已有链接。
- **存在且正文有更新**：走「更新正文」，不要新建第二份同名页面。
- **存在多份同名页面**：保留本地定稿并说明阻断，先确认哪一份是权威页，不擅自挑一份改。

### 5. 建页面

- 载荷：`locale: zh-cn`、`space_id`、`parent_id`（周次目录自身 ID）、`title`（`罗德`）、`summary`（概括本周主题、关键进展与适用场景，依据正文写，不编造）、`markdown`（UTF-8 定稿全文）、`tags`（含 `周报`）。
- 必须带 `Idempotency-Key`。
- 幂等键沿用 `ellipal-knowledge/{space_id}/{parent_id}/luode` 作名称、`uuid.NAMESPACE_URL` 作命名空间的 UUID 第 5 版。响应丢失重试时保留同一把键与同一份内容。
- 返回 `data.document_id` 与 `data.version_id`，用它们做回读；不要再猜 `id` 字段。

### 6. 更新正文

- 先读该文档当前 `etag`，带 `If-Match` 提交 `PUT /documents/<document_id>/content?locale=zh-cn`。
- 请求体 `locale`、`markdown`（更新后的完整正文）、`summary`（同步更新的摘要）。
- 同时带 `Idempotency-Key`；缺了返回 400「需要有效幂等键」。
- 响应 `unchanged` 为真表示内容与线上一致，此时不产生新版本，直接按已一致处理。
- 返回 412 表示版本冲突，重新读 `etag` 与正文，按用户意图合并，不强制覆盖。

### 7. 回读校验

- 用 `documents <space_id>` 回查目录与页面，再用 `content <document_id> <latest_version_id>` 回读正文。
- 比较本地定稿与回读正文：两侧去掉首尾空白后逐字符一致才算通过；长度一致但内容不同不算通过。
- 校验通过后返回链接 `http://192.168.2.18:18080/o/{org_id}/s/{space_id}/d/{document_id}`。

### 8. 收口与阻断

CLI 缺失、认证失败、目录无法确认、权限不足或回读不一致时，**保留本地定稿并说明阻断**，同时给出本地文件位置与实际阻断原因，不谎报已归档。

创建过程中若产生多余同名页面，先按「删除的额外约束」清理，再回查完整列表确认被删 ID 已消失、目标 ID 仍在。

## 执行附录

- 端点与错误文案：2026-12-15 对内网真实服务实测，含 400（`INVALID_ARGUMENT`，消息为「请求 JSON 无效」）、400「需要有效幂等键」、400「请填写目录名称和有效的幂等键」、400「文档标题无效」、428「需要 If-Match 文档版本」、404「资源不存在或不可见」。
- 内网没有公开接口规范文档，`/openapi.json`、`/swagger.json`、`/docs`、`/`、`/api-docs`、`/openapi.yaml` 均返回 404；契约以本节为准。
- 读正文端点返回原始 markdown 文本，不是 JSON 封装；解析时不要先按 JSON 解析再兜底。
- `GET /spaces` 的 `data` 是数组，`GET /documents` 的 `data` 是对象（取 `data.items`），两者结构不同。
- 幂等键：UUID 第 5 版，命名空间 `uuid.NAMESPACE_URL`，名称 `ellipal-knowledge/{space_id}/{parent_id}/luode`。
- 周次目录 ID 形如 `5385798d-43c5-43fd-aa5e-41434dc70c8d`，空间 ID 形如 `5d895c1e-5323-476f-831b-7b096516e8c7`，两者含义不同，不可混用。
- 个人页面链接里的 `org_id` 取自空间元数据，形如 `43841d16-1012-41c9-81ba-04e0c11373b1`。

## 追踪附录

- 承接依据：`doc/3-实施/2026-12-14_233027_Skill瘦身判决台账.md` C 节，`work-report-summary-rules` 与 `weekly-report-merge` 主判决均为 MERGE 到 `delivery-rules`。
- 旧文对照：`160837fd^:work-report-summary-rules/references/weekly-report-archive.md`（只作对照，不作复原底本；该文缺建目录、更新与删除契约）。
- 本规则落点：`delivery-rules/references/weekly-report-archive.md`，由 `delivery-rules/SKILL.md` 周报节指向。
- 配置落点：`delivery-rules/references/projects.json` 的 `weekly_report_archive` 节。
- 实施计划：`doc/3-实施/2026-12-15_144500_周报内网归档规则恢复实施计划.md`。
