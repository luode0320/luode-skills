# API 索引

> 本文件为 `tapd-rules` 保留接口的 API 索引；需求、缺陷、测试用例与测试计划的接口文档已拆到对应子 skill。内部路径均相对本文件所在的 references/ 目录，按需读取。

下表中 **文档** 列为相对路径，基于 `references/` 目录。调用前用 `cat` 查看对应文档获取完整参数：

```bash
# 示例：查看“写评论”接口的参数说明
cat ./comments/addcomment.md
```

> **快速定位**：创建→`add*`/`create*` | 查询→`list*`/`get*` | 统计→`count*` | 更新→`update*` | 删除→`delete*`/`remove*` | 字段候选值→`*fields_info`

### 已拆分的实体索引

- 需求（Story）：[tapd-stories-rules 索引](../../tapd-stories-rules/references/INDEX.md)
- 缺陷（Bug）：[tapd-bugs-rules 索引](../../tapd-bugs-rules/references/INDEX.md)
- 测试用例与测试计划：[tapd-testcases-rules 索引](../../tapd-testcases-rules/references/INDEX.md)

### 一、tasks（任务）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/tasks` | 查询任务列表 | `tasks/listtasks.md` |
| GET | `/tasks/count` | 统计任务数量 | `tasks/counttasks.md` |
| POST | `/tasks` | 创建任务 | `tasks/addtask.md` |
| POST | `/tasks` | 更新任务（需传 id） | `tasks/updatetask.md` |

### 二、iterations（迭代）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/iterations` | 查询迭代列表 | `iterations/listiterations.md` |

### 三、comments（评论）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/comments` | 查询评论列表 | `comments/listcomments.md` |
| GET | `/comments/count` | 统计评论数量 | `comments/countcomments.md` |
| POST | `/comments` | 添加评论（支持@和回复） | `comments/addcomment.md` |

> 评论内容须用 HTML 富文本（如 `<p>内容</p>`）。`entry_type`: bug / bug_remark / stories / tasks。

### 四、wikis（Wiki）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/tapd_wikis` | 查询 Wiki 列表 | `wikis/listwikis.md` |
| GET | `/tapd_wikis/count` | 统计 Wiki 数量 | `wikis/countwikis.md` |
| POST | `/tapd_wikis` | 创建 Wiki | `wikis/addwiki.md` |
| POST | `/tapd_wikis` | 更新 Wiki（需传 id） | `wikis/updatewiki.md` |
| — | 本地脚本 | Wiki 全文搜索 | `wikis/searchwiki.md` |

**Wiki 搜索**（TAPD API 不支持全文搜索，通过本地脚本实现）：
```bash
python3 ./scripts/search_wiki.py sync           # 同步到本地
python3 ./scripts/search_wiki.py search 关键词   # 搜索（多词取交集）
```

### 五、timesheets（工时）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/timesheets` | 查询工时列表 | `timesheets/listtimesheets.md` |
| GET | `/timesheets/count` | 统计工时数量 | `timesheets/counttimesheets.md` |
| POST | `/timesheets` | 新建工时 | `timesheets/addtimesheet.md` |
| POST | `/timesheets` | 更新工时（需传 id） | `timesheets/updatetimesheet.md` |

> 同一 entity_type + entity_id + spentdate + owner 只允许一条记录。

### 六、attachments（附件）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/attachments` | 查询附件列表 | `attachments/listattachments.md` |
| GET | `/attachments` | 按实体查附件（需传 type + entry_id） | `attachments/getattachmentsbyentity.md` |
| GET | `/attachments/down` | 获取附件下载链接（有效期300s） | `attachments/downloadattachment.md` |
| GET | `/documents/down` | 获取文档下载链接 | `attachments/downloaddocument.md` |
| GET | `/files/get_image` | 获取图片链接（有效期300s） | `attachments/getimage.md` |
| POST | `/files/upload_attachment` | 上传附件（≤250MB） | `attachments/upload_attachment.md` |
| POST | `/files/upload_image` | 上传图片（≤5MB） | `attachments/upload_image.md` |
| POST | `/files/upload_image_base64` | Base64上传图片（≤15MB） | `attachments/upload_image_base64.md` |

### 七、users（用户）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/users/info` | 获取当前用户信息 | `users/getuserinfo.md` |
| GET | `/open_user_app/workspace_list` | 获取可访问的项目列表 | `users/listworkspaces.md` |
| GET | `/users/todo/{user_nick}/{entity_type}` | 获取用户待办（story/bug/task） | `todo.md` |

### 八、workflows（工作流）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/workflows/all_transitions` | 工作流流转规则 | `workflows.md` |
| GET | `/workflows/status_map` | 状态中英文映射 | `workflows.md` |
| GET | `/workflows/last_steps` | 工作流结束状态 | `workflows.md` |
| GET | `/workitem_types` | 工作项类型列表 | `workflows.md` |

### 九、releases（发布计划）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/releases` | 查询发布计划列表 | `releases.md` |

### 十、svn_commits（SCM 提交关键字）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/svn_commits/get_scm_copy_keywords` | 获取提交关键字（object_id 需长 ID） | `scm-keywords.md` |

### 十一、企业微信通知（非 TAPD API）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| POST | `${BOT_URL}` | 发送企业微信群消息（msgtype: markdown/markdown_v2） | `wecom-notify.md` |

---
