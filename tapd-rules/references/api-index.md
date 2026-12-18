# API 索引

> 本文件为 `tapd-rules` 域内的 API 索引（吸收自原 `tapd-openapi`）；内部路径均相对本文件所在的 references/ 目录，按需读取。

下表中 **文档** 列为相对路径，基于 `references/` 目录。调用前用 `cat` 查看对应文档获取完整参数：

```bash
# 示例：查看“写评论”接口的参数说明
cat ./comments/addcomment.md
```

> **快速定位**：创建→`add*`/`create*` | 查询→`list*`/`get*` | 统计→`count*` | 更新→`update*` | 删除→`delete*`/`remove*` | 字段候选值→`*fields_info`

### 一、stories（需求）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/stories` | 查询需求列表 | `stories/liststories.md` |
| GET | `/stories/count` | 统计需求数量 | `stories/countstories.md` |
| POST | `/stories` | 创建需求 | `stories/addstory.md` |
| POST | `/stories` | 更新需求（需传 id） | `stories/updatestory.md` |
| GET | `/stories/get_fields_info` | 获取字段及候选值 | `stories/getstoryfieldsinfo.md` |
| GET | `/stories/get_related_bugs` | 获取关联缺陷 | `stories/getrelatedbugs.md` |
| POST | `/stories/add_story_link_relations` | 创建需求关联关系 | `stories/addstorylinkrelations.md` |

### 二、bugs（缺陷）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/bugs` | 查询缺陷列表 | `bugs/get_bugs.md` |
| GET | `/bugs/count` | 统计缺陷数量 | `bugs/get_bugs_count.md` |
| POST | `/bugs` | 创建缺陷 | `bugs/add_bug.md` |
| POST | `/bugs` | 更新缺陷（需传 id） | `bugs/update_bug.md` |
| GET | `/bugs/get_fields_info` | 获取字段及候选值 | `bugs/get_bug_fields_info.md` |

### 三、tasks（任务）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/tasks` | 查询任务列表 | `tasks/listtasks.md` |
| GET | `/tasks/count` | 统计任务数量 | `tasks/counttasks.md` |
| POST | `/tasks` | 创建任务 | `tasks/addtask.md` |
| POST | `/tasks` | 更新任务（需传 id） | `tasks/updatetask.md` |

### 四、iterations（迭代）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/iterations` | 查询迭代列表 | `iterations/listiterations.md` |

### 五、tcases（测试）

> tcases 文档有精简版（如 `addtcase.md`）和原始版（如 `add_tcase.md`），**优先用精简版**。

#### 5.1 用例 CRUD

| 方法 | 路径 | 功能 | 文档 | 原始版 |
|------|------|------|------|--------|
| GET | `/tcases` | 查询用例列表 | `tcases/listtcases.md` | `tcases/get_tcases.md` |
| GET | `/tcases/count` | 统计用例数量 | `tcases/counttcases.md` | `tcases/get_tcases_count.md` |
| POST | `/tcases` | 创建用例 | `tcases/addtcase.md` | `tcases/add_tcase.md` |
| POST | `/tcases/batch_save` | 批量创建（≤200条/次） | `tcases/batchaddtcases.md` | `tcases/batch_add_tcase.md` |
| POST | `/tcases` | 更新用例（需传 id） | `tcases/updatetcase.md` | `tcases/update_tcase.md` |
| GET | `/tcases/get_fields_info` | 获取字段及候选值 | — | `tcases/get_tcase_fields_info.md` |
| GET | `/tcases/get_custom_fields_settings` | 自定义字段配置 | — | `tcases/get_tcase_custom_fields_settings.md` |
| GET | `/tcases/get_tcase_result` | 用例执行结果 | — | `tcases/get_tcase_result.md` |
| GET | `/tcases/get_story_by_tcase_id` | 用例关联的需求 | — | `tcases/get_story_by_tcase_id.md` |
| GET | `/bugs/get_bug_link_tcase` | 缺陷关联的用例 | — | `tcases/get_bug_link_tcase.md` |

#### 5.2 用例目录

| 方法 | 路径 | 功能 | 文档 | 原始版 |
|------|------|------|------|--------|
| GET | `/tcase_categories` | 查询目录列表 | `tcases/listtcasecategories.md` | `tcases/get_tcase_categories.md` |
| GET | `/tcase_categories/count` | 统计目录数量 | — | `tcases/get_tcase_categories_count.md` |
| GET | `/tcases/count_by_categories` | 目录下用例数（含子目录） | — | `tcases/count_by_categories.md` |
| POST | `/tcase_categories` | 创建目录 | `tcases/addtcasecategory.md` | `tcases/add_tcase_category.md` |

#### 5.3 测试计划

| 方法 | 路径 | 功能 | 文档 | 原始版 |
|------|------|------|------|--------|
| GET | `/test_plans` | 查询计划列表 | `tcases/listtestplans.md` | `tcases/get_test_plans.md` |
| GET | `/test_plans/count` | 统计计划数量 | `tcases/counttestplans.md` | `tcases/get_test_plans_count.md` |
| POST | `/test_plans` | 创建计划 | `tcases/addtestplan.md` | `tcases/add_test_plan.md` |
| POST | `/test_plans` | 更新计划（需传 id） | `tcases/updatetestplan.md` | `tcases/update_test_plan.md` |
| GET | `/test_plans/get_fields_info` | 计划字段及候选值 | — | `tcases/get_test_plan_fields_info.md` |
| GET | `/test_plans/details` | 计划测试结果 | — | `tcases/get_test_plan_details.md` |
| GET | `/test_plans/progress` | 计划执行进度 | — | `tcases/get_test_plan_progress.md` |
| GET | `/test_plans/get_test_plan_bugs` | 计划关联 Bug | — | `tcases/get_test_plan_bugs.md` |
| GET | `/test_plans/get_relative_stories` | 计划关联需求 | — | `tcases/get_test_plan_relative_stories.md` |
| GET | `/test_plans/get_test_plan_tcases` | 计划关联用例 | — | `tcases/get_test_plan_tcases.md` |
| GET | `/test_plans/get_by_iteration_id` | 按迭代查计划 | — | `tcases/get_by_iteration_id.md` |

#### 5.4 计划关联 & 执行

| 方法 | 路径 | 功能 | 文档 | 原始版 |
|------|------|------|------|--------|
| POST | `/test_plans/create_story_relation` | 关联需求（≤10条） | `tcases/createstoryrelation.md` | `tcases/create_story_relation.md` |
| POST | `/test_plans/create_tcase_relation` | 关联用例（≤10条） | `tcases/createtcaserelation.md` | `tcases/create_tcase_relation.md` |
| POST | `/test_plans/delete_story_relation` | 解除需求关联 | — | `tcases/delete_story_relation.md` |
| POST | `/test_plans/delete_tcase_story_relation` | 移出用例并解除关联 | — | `tcases/delete_tcase_story_relation.md` |
| POST | `/tcase_instance/remove` | 移出用例 | — | `tcases/remove_tcase_instance.md` |
| POST | `/tcase_instance/assign` | 分配执行人 | — | `tcases/assign_tcase_instance.md` |
| POST | `/tcase_instance/execute` | 执行用例（≤10条） | — | `tcases/execute_tcase_instance.md` |

#### 5.5 文件导入批量创建

从 XMind/Excel 批量导入测试用例的流程：

1. **获取源文件**：用户提供或从实体附件获取（附件接口可能延迟，间隔30s重试3次）
2. **解析为 JSON**：
   - XMind: `python3 references/tcases/scripts/parse_xmind_tcases.py <file> -w $TAPD_WORKSPACE_ID -f output.json`
   - Excel: `python3 references/tcases/scripts/parse_excel_tcases.py <file> -w $TAPD_WORKSPACE_ID -f output.json`
3. **匹配目录**：通过 `listtcasecategories` 查询已有目录，按 `category_path` 匹配或创建 `category_id`
4. **批量提交**：`POST /tcases/batch_save`（每批≤200条），详见 `tcases/batchaddtcases.md`

需求与用例关联：详见 `stories/addstorylinkrelations.md`

---

### 六、comments（评论）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/comments` | 查询评论列表 | `comments/listcomments.md` |
| GET | `/comments/count` | 统计评论数量 | `comments/countcomments.md` |
| POST | `/comments` | 添加评论（支持@和回复） | `comments/addcomment.md` |

> 评论内容须用 HTML 富文本（如 `<p>内容</p>`）。`entry_type`: bug / bug_remark / stories / tasks。

### 七、wikis（Wiki）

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

### 八、timesheets（工时）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/timesheets` | 查询工时列表 | `timesheets/listtimesheets.md` |
| GET | `/timesheets/count` | 统计工时数量 | `timesheets/counttimesheets.md` |
| POST | `/timesheets` | 新建工时 | `timesheets/addtimesheet.md` |
| POST | `/timesheets` | 更新工时（需传 id） | `timesheets/updatetimesheet.md` |

> 同一 entity_type + entity_id + spentdate + owner 只允许一条记录。

### 九、attachments（附件）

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

### 十、users（用户）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/users/info` | 获取当前用户信息 | `users/getuserinfo.md` |
| GET | `/open_user_app/workspace_list` | 获取可访问的项目列表 | `users/listworkspaces.md` |
| GET | `/users/todo/{user_nick}/{entity_type}` | 获取用户待办（story/bug/task） | `todo.md` |

### 十一、workflows（工作流）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/workflows/all_transitions` | 工作流流转规则 | `workflows.md` |
| GET | `/workflows/status_map` | 状态中英文映射 | `workflows.md` |
| GET | `/workflows/last_steps` | 工作流结束状态 | `workflows.md` |
| GET | `/workitem_types` | 工作项类型列表 | `workflows.md` |

### 十二、releases（发布计划）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/releases` | 查询发布计划列表 | `releases.md` |

### 十三、svn_commits（SCM 提交关键字）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| GET | `/svn_commits/get_scm_copy_keywords` | 获取提交关键字（object_id 需长 ID） | `scm-keywords.md` |

### 十四、企业微信通知（非 TAPD API）

| 方法 | 路径 | 功能 | 文档 |
|------|------|------|------|
| POST | `${BOT_URL}` | 发送企业微信群消息（msgtype: markdown/markdown_v2） | `wecom-notify.md` |

---
