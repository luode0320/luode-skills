# 关键规则

> 归属 owner：`tapd-openapi`。
> 本文件从 `tapd-openapi/SKILL.md` 的《关键规则》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

1. **执行入口统一为 `tapd-cli`**；禁止含 `#` 注释的多行 shell 赋值脚本。`tapd_client_stdlib.py`（纯标准库零依赖）只是 CLI 的实现依赖，不作为用户侧调用通道；CLI 不可用时先恢复 CLI 环境，不换脚本、不碰浏览器
2. **评论必须 HTML**：`description` 用 `<p>内容</p>` 格式，Markdown 不会渲染；GET `/comments` 是查询，POST 是写入，**不可混用**
3. **写评论带齐参数**（高频操作，直接复制使用）：
```bash
curl -s -X POST -H "Authorization: Bearer $TAPD_TOKEN" \
  --data-urlencode "workspace_id=$(echo $TAPD_WORKSPACE_IDS | cut -d',' -f1)" \
  --data-urlencode "entry_type=$TAPD_ENTRY_TYPE" \
  --data-urlencode "entry_id=$TAPD_ENTRY_ID" \
  --data-urlencode "root_id=$TAPD_COMMENT_ROOT_ID" \
  --data-urlencode "reply_id=$TAPD_COMMENT_ID" \
  --data-urlencode "author=$TAPD_NPC_ROLE" \
  --data-urlencode "description=<p>这里填写回复内容（HTML格式）</p>" \
  "$TAPD_API_ENDPOINT/comments"
```

4. **生成文件必须上传**：`POST /files/upload_attachment`，用户无法访问本地文件系统
5. **实体链接**：`$TAPD_SITE_URL/tapd_fe/{项目ID}/{module}/{action}/{ID}`（需求→story/detail、缺陷→bug/detail、任务→task/detail、迭代→iteration/card）
6. **短 ID 转长 ID**：stories/tasks/bugs 的 id、comments 的 entry_id、`get_scm_copy_keywords` 的 object_id 等，调用前必须先转长 ID（云前缀 `11`、私有化前缀 `10`，格式 `{prefix}{workspace_id}{id.zfill(9)}`），详见 `references/id-conversion.md`
7. **请求标记**：TAPD 请求在 URL 追加 `?s=mcp`（已有 query 用 `&s=mcp`），Header 加 `Via: mcp`，与本地 Bearer 认证兼容
8. **认证二选一**：默认 `Authorization: Bearer $TAPD_TOKEN`；无 Token 时才用 Basic（`TAPD_API_USER` + `TAPD_API_PASSWORD` 的 base64），详见 `references/id-conversion.md`
9. **自定义字段前置**：使用 `custom_field_*` 前必须先调对应实体的 `custom_fields_settings` 获取配置；任务状态仅 open/progressing/done，需求状态走工作流接口
10. **受委派执行任务的生命周期约束（与 tapd-task-executor 契约对齐；修复补录按上方专用路由）**：
   - **分析完成**：确认完成任务/需求/bug 分析时，必须自动添加一条分析评论（必含：分析结论、是否可开始执行、是否缺失材料、是否缺少前置条件、是否需要人工补充缺失信息）；
   - **开始执行**：分析结论为可直接执行且已添加“可以开始做”评论、实际进入代码实现后，及时追加评论：`agent开始代码实现`；
   - **实现完成**：代码实现完成后，自动添加一条评论说明实现已完成，并总结本次实现内容；
   - **收口流转**：实现完成评论发布后，将该条目状态流转至「待版本验证」，并将处理人变更为测试人员（名单持久化保存于 `tapd-task-executor/config/qa-team.json` 与项目长期记忆：杨莹、李红、韩忠宝）。
11. **创建人真实身份约束（禁止 tapd_my_token 占位符与随意取名）**：
   - 通过 OpenAPI 创建缺陷（`POST /bugs`）、需求（`POST /stories`）或任务（`POST /tasks`）时，**必须显式传入创建人字段**（Bug 为 `reporter`，Story/Task 为 `creator`）；
   - 创建人必须是当前 Token 绑定的真实员工姓名（优先调用 `GET /users/info` 动态解析 `data.name`/`data.nick`，例如 `罗德`；或读取本机用户真源），**绝对禁止随便取名字**（严禁随意填写 `admin`、`agent`、`workbuddy`、`bot` 或虚拟姓名）；
   - **审计只读机制**：若未显式传该字段，TAPD 服务端将强制默认填充为凭据名 `tapd_my_token`；且创建后该字段在 TAPD 服务端属于**只读审计属性**，`update_*` 接口会被静默忽略无法事后修改。一旦误创建，必须作废重开。
12. **Bug 版本默认取本次项目的当前迭代（每次实时查询）**：创建或补录 Bug，或用户要求填写其当前版本时，先按 [Bug 版本与当前迭代](references/bug-version-and-current-iteration.md) 查询本次 `workspace_id` 的迭代和版本候选值，再填 `iteration_id` 与 `version_report`；不得写死版本、复用上次结果或跨项目套用。合入、验证和关闭版本只按对应事实填写；多个当前迭代无法唯一确定时询问用户，不机械选最高版本或最大 ID。
