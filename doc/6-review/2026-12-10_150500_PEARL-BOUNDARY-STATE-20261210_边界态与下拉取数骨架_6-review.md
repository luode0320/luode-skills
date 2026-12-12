---
schema_version: 1
template_version: 1
doc_id: "STYLE-PEARL-BOUNDARY-STATE-20261210-01"
doc_type: style_regression
source_ids: ["SRC-PEARL-BOUNDARY-STATE-20261210"]
status: accepted
version: "v1.0"
current_slice: "TASK-PEARL-BOUNDARY-STATE-20261210"
updated_at: "2026-12-10 15:05:00"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 6-review 风格回归：部门树、权限矩阵与业务下拉边界态补齐

结论：真实测试通过后，部门树、权限矩阵与业务下拉三类组件的加载态与空态示例写法一致，结论为 `STYLE: PASS`。影响：用户在组件示例页能分别看到"还在取数"和"确实没有数据"两种不同提示，不再把未加载误读成无数据。范围：`DeptTree.vue`、`PermissionMatrix.vue`、`DeptSelect.vue`、`UserSelect.vue`、`DictSelect.vue` 与 `dict.ts` 的边界态示例与取数骨架。非范围：不判断业务数据正确性、不改动组件默认行为、不涉及接口契约。变化：新增六张边界态截图并建立图片资产登记。完成标准：六张截图与文档引用一一对应且风格检查无遗留项。术语说明：`边界态` 指组件在加载中和空数据两种特殊状态下的界面表现。验证状态：真实测试证据为 `DEMO_VARIANTS: PASS (854 组)`、`npm run build` 通过与截图逐张核对。

## 文档信息

| 字段 | 内容 |
|---|---|
| 关联任务 | `TASK-PEARL-BOUNDARY-STATE-20261210` |
| 关联测试 | `TEST-PEARL-BOUNDARY-STATE-20261210` |
| 检查时点 | 边界能力矩阵审计批次一提交之后 |
| 范围 | `DeptTree`、`PermissionMatrix`、`DeptSelect`、`UserSelect`、`DictSelect` 的加载态与空态示例。 |

## 检查范围

- 检查加载态与空态示例的写法一致性、`emptyText` 文案分流、`loading` 是否真正落到模板与脚本、注释分层与目录归位。
- 不判断业务数据正确性；该结论由真实测试与示例截图承担。

## 范围外说明

- 不新增组件、不调整既有 `emptyText` 默认值、不改动接口或数据库结构。
- 不执行 Git 提交或推送。

## 真实测试前置证据

- `TEST-PEARL-BOUNDARY-STATE-20261210`：`bash frontend-design/scripts/_sweep.sh` 37 项跑批全绿，失败项为零。
- 构建与守卫：`npm run build` 通过；`DEMO_VARIANTS: PASS (854)`；`verify_fidelity --offline` PASS。
- 截图核对：本文件登记的六张截图为浏览器实测页面截图，已逐张与示例标签核对。

## 6-review 结论

- STYLE: PASS

## 检查清单

| 检查项 | 结果 | 证据 |
|---|---|---|
| 加载态与空态示例按同族对齐 | PASS | `EVD-PEARL-BOUNDARY-20261210-STYLE-01` |
| `emptyText` 文案按"搜索无匹配"与"暂无数据"分流 | PASS | `EVD-PEARL-BOUNDARY-20261210-STYLE-02` |
| 下拉取数期间显示骨架而非误报无匹配 | PASS | `EVD-PEARL-BOUNDARY-20261210-STYLE-03` |
| 注释分层与既有变体写法一致 | PASS | `EVD-PEARL-BOUNDARY-20261210-STYLE-04` |
| 截图资产登记与正文引用一一对应 | PASS | `EVD-PEARL-BOUNDARY-20261210-STYLE-05` |

## 逐步证据

本轮边界态的截图证据如下，alt 与 `IMG-*` 编号一一对应正文引用：

![IMG-PEARL-BOUNDARY-001 字典下拉示例截图，DictSelect 下拉框展开后展示已加载的字典项](../data/images/2026-12-10_字典下拉示例.png)

![IMG-PEARL-BOUNDARY-002 用户下拉示例截图，UserSelect 下拉框的用户选择入口](../data/images/2026-12-10_用户下拉示例.png)

![IMG-PEARL-BOUNDARY-003 权限矩阵加载态截图，PermissionMatrix 在菜单取数中显示加载指示](../data/images/2026-12-10_权限矩阵边界态_1.png)

![IMG-PEARL-BOUNDARY-004 权限矩阵空矩阵截图，PermissionMatrix 在没有菜单数据时显示「暂无菜单数据」](../data/images/2026-12-10_权限矩阵边界态_2.png)

![IMG-PEARL-BOUNDARY-005 部门树加载态截图，DeptTree 在部门取数中显示加载指示](../data/images/2026-12-10_部门树边界态_1.png)

![IMG-PEARL-BOUNDARY-006 部门树空部门截图，DeptTree 在没有部门数据时显示「暂无部门数据」](../data/images/2026-12-10_部门树边界态_2.png)

## 发现与处理

| 位置 | 问题 | 处理 |
|---|---|---|
| `DeptTree`、`PermissionMatrix` | 缺少 `loading` 与 `emptyText`，与同族 `PermissionTree`、`BoardView` 不对齐 | 补齐两态并按"搜索无匹配"与"暂无数据"分流文案 |
| `DeptSelect`、`UserSelect`、`DictSelect` | 异步取数期间把"还没加载"显示成"无匹配项" | 取数期间显示骨架，新增只读加载态通道 `useDictLoading` |

## 问题与修复

N/A + 原因 + 证据：没有未修复的 `STYLE: FIX_REQUIRED` 项；本轮查出的三处问题均已在同一批次内修复，并由跑批与截图核对复验确认。

## 图片资产决策与清单

- 图片资产决策：需要 + 原因：本轮补齐的加载态与空态必须以真实页面截图证明"加载中"与"无数据"在界面上确实可区分，否则只能靠读代码推断 + 证据：六张截图对应提交 `1b6e2acb` 入库的边界态文件，均为浏览器实测页面截图。
- 相对路径：从本文档所在 `doc/6-review/` 计算，统一使用 `../data/images/<file>`。

| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `IMG-PEARL-BOUNDARY-001` | 字典下拉示例取证：DictSelect 加载完成后下拉展示已加载的字典项 | 浏览器实测截图（提交 `1b6e2acb` 入库） | `../data/images/2026-12-10_字典下拉示例.png` | v1 | `TASK-PEARL-BOUNDARY-STATE-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-BOUNDARY-002` | 用户下拉示例取证：UserSelect 下拉选择入口 | 浏览器实测截图（提交 `1b6e2acb` 入库） | `../data/images/2026-12-10_用户下拉示例.png` | v1 | `TASK-PEARL-BOUNDARY-STATE-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-BOUNDARY-003` | 权限矩阵加载态取证：菜单取数期间显示加载指示 | 浏览器实测截图（提交 `1b6e2acb` 入库） | `../data/images/2026-12-10_权限矩阵边界态_1.png` | v1 | `TASK-PEARL-BOUNDARY-STATE-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-BOUNDARY-004` | 权限矩阵空态取证：没有菜单数据时显示「暂无菜单数据」 | 浏览器实测截图（提交 `1b6e2acb` 入库） | `../data/images/2026-12-10_权限矩阵边界态_2.png` | v1 | `TASK-PEARL-BOUNDARY-STATE-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-BOUNDARY-005` | 部门树加载态取证：部门取数期间显示加载指示 | 浏览器实测截图（提交 `1b6e2acb` 入库） | `../data/images/2026-12-10_部门树边界态_1.png` | v1 | `TASK-PEARL-BOUNDARY-STATE-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-BOUNDARY-006` | 部门树空态取证：没有部门数据时显示「暂无部门数据」 | 浏览器实测截图（提交 `1b6e2acb` 入库） | `../data/images/2026-12-10_部门树边界态_2.png` | v1 | `TASK-PEARL-BOUNDARY-STATE-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |

## 未纳入本轮

- 浮层类空态需展开面板才可见，属既有设计选择：由格内 label 引导手动展开，不改为自动展开。

## 负向边界

本记录只判定写法、位置与格式；边界态是否真的渲染由截图与守卫证据承担，不由本记录推定。

## 执行附录

检查均使用本地 Node 工具链、临时目录和仓库文件；未连接数据库、缓存、消息队列、第三方 API 或 test/prod 环境。

## 追踪附录

`TASK-PEARL-BOUNDARY-STATE-20261210` -> `TEST-PEARL-BOUNDARY-STATE-20261210` -> `EVD-PEARL-BOUNDARY-20261210-STYLE-01..05` -> `STYLE: PASS`。
