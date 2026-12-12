---
schema_version: 1
template_version: 1
doc_id: "STYLE-PEARL-EDGE-CASES-20261210-04"
doc_type: style_regression
source_ids: ["SRC-PEARL-BOUNDARY-STATE-20261210"]
status: accepted
version: "v1.0"
current_slice: "TASK-PEARL-EDGE-CASES-20261210"
updated_at: "2026-12-10 16:10:00"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 6-review 风格回归：五格边界态示例补齐与 Spin 内容分支修复

结论：真实测试通过后，骨架屏、加载指示、热力矩阵、穿梭框与分享榜五类组件的边界态示例写法一致，结论为 `STYLE: PASS`。影响：示例页在加载完成或无数据时展示真实内容或提示文案，不再出现整块空白。范围：`demo-variants.curated-display.ts`、`demo-variants.curated-inputs.ts`、`demo-variants.curated-shell.ts` 与 `Spin.vue` 的内容分支。非范围：不判断业务数据正确性、不改动组件默认行为、不涉及接口契约。变化：新增五张边界态截图并建立图片资产登记。完成标准：五张截图与文档引用一一对应且风格检查无遗留项。术语说明：`内容就绪` 指加载遮罩撤除后显示真实内容的状态。验证状态：真实测试证据为 `DEMO_VARIANTS: PASS (854 组)`、`npm run build` 通过与截图逐张核对。

## 文档信息

| 字段 | 内容 |
|---|---|
| 关联任务 | `TASK-PEARL-EDGE-CASES-20261210` |
| 关联测试 | `TEST-PEARL-EDGE-CASES-20261210` |
| 检查时点 | 边界能力矩阵审计批次提交之后 |
| 范围 | `Skeleton`、`Spin`、`HeatGrid`、`Transfer`、`ShareList` 五类组件的边界态示例与内容分支修复。 |

## 检查范围

- 检查本轮改动的示例写法一致性、状态分支是否真的落到模板与脚本、注释分层、目录归位与资产登记完整性。
- 不判断业务数据正确性；该结论由真实测试与示例截图承担。

## 范围外说明

- 不新增组件、不改动上游冻结文件、不涉及接口或数据库结构。
- 不执行 Git 提交或推送。

## 真实测试前置证据

- `TEST-PEARL-EDGE-CASES-20261210`：`bash frontend-design/scripts/_sweep.sh` 37 项跑批全绿，失败项为零。
- 构建与守卫：`npm run build` 通过；`DEMO_VARIANTS: PASS (854)`；`verify_fidelity --offline` PASS。
- 截图核对：本文件登记的截图为浏览器实测页面截图，已逐张与示例标签核对。

## 6-review 结论

- STYLE: PASS

## 检查清单

| 检查项 | 结果 | 证据 |
|---|---|---|
| 五类组件边界态示例按同族对齐 | PASS | `EVD-PEARL-EDGE-CASES-20261210-STYLE-01` |
| Spin 非包装态内容不再丢失 | PASS | `EVD-PEARL-EDGE-CASES-20261210-STYLE-02` |
| 注释分层与既有变体写法一致 | PASS | `EVD-PEARL-EDGE-CASES-20261210-STYLE-03` |
| 截图资产登记与正文引用一一对应 | PASS | `EVD-PEARL-EDGE-CASES-20261210-STYLE-04` |

## 逐步证据

本轮改动的截图证据如下，alt 与 `IMG-*` 编号一一对应正文引用：

![IMG-PEARL-EDGE-001 分享榜空态截图，ShareList 在没有分享数据时显示「暂无分享数据」](../data/images/2026-12-10_分享榜空态.png)

![IMG-PEARL-EDGE-002 加载指示内容就绪截图，Spin 在非包装态关闭加载后显示真实插槽内容](../data/images/2026-12-10_加载指示内容就绪.png)

![IMG-PEARL-EDGE-003 热力矩阵空态截图，HeatGrid 在没有热力数据时显示「暂无热力数据」](../data/images/2026-12-10_热力矩阵空态.png)

![IMG-PEARL-EDGE-004 穿梭框空态截图，Transfer 在没有待选权限时显示「暂无待选权限」](../data/images/2026-12-10_穿梭框空态.png)

![IMG-PEARL-EDGE-005 骨架屏内容就绪截图，Skeleton 在关闭加载后显示真实内容](../data/images/2026-12-10_骨架屏内容就绪.png)

## 发现与处理

| 位置 | 问题 | 处理 |
|---|---|---|
| ``Skeleton`、`Spin`` | 示例只覆盖加载中，缺少内容就绪这一端 | 补内容就绪示例格并接插槽内容 |
| ``HeatGrid`、`Transfer`、`ShareList`` | 空数据时缺少提示文案，只剩空白 | 分别补热力数据、待选权限与分享数据的空态文案 |

## 问题与修复

N/A + 原因 + 证据：没有未修复的 `STYLE: FIX_REQUIRED` 项；本轮查出的内容丢失与空态缺失问题已在同一批次内修复，并由跑批与截图核对复验确认。

## 图片资产决策与清单

- 图片资产决策：需要 + 原因：五类边界态必须以真实页面截图证明空态与内容就绪在界面上确实可区分 + 证据：相关截图对应提交 `d53899f3` 入库文件，均为浏览器实测页面截图。
- 相对路径：从本文档所在 `doc/6-review/` 计算，统一使用 `../data/images/<file>`。

| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `IMG-PEARL-EDGE-001` | 分享榜空态取证：没有分享数据时显示空态文案 | 浏览器实测截图（提交 `d53899f3` 入库） | `../data/images/2026-12-10_分享榜空态.png` | v1 | `TASK-PEARL-EDGE-CASES-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-EDGE-002` | 加载指示内容就绪取证：关闭加载后插槽内容不再丢失 | 浏览器实测截图（提交 `d53899f3` 入库） | `../data/images/2026-12-10_加载指示内容就绪.png` | v1 | `TASK-PEARL-EDGE-CASES-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-EDGE-003` | 热力矩阵空态取证：没有热力数据时显示空态文案 | 浏览器实测截图（提交 `d53899f3` 入库） | `../data/images/2026-12-10_热力矩阵空态.png` | v1 | `TASK-PEARL-EDGE-CASES-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-EDGE-004` | 穿梭框空态取证：没有待选权限时显示空态文案 | 浏览器实测截图（提交 `d53899f3` 入库） | `../data/images/2026-12-10_穿梭框空态.png` | v1 | `TASK-PEARL-EDGE-CASES-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |
| `IMG-PEARL-EDGE-005` | 骨架屏内容就绪取证：关闭加载后显示真实内容而非持续骨架 | 浏览器实测截图（提交 `d53899f3` 入库） | `../data/images/2026-12-10_骨架屏内容就绪.png` | v1 | `TASK-PEARL-EDGE-CASES-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |

## 未纳入本轮

- 浮层类空态需展开面板才可见，属既有设计选择：由格内 label 引导手动展开，不改为自动展开。

## 负向边界

本记录只判定写法、位置与格式；改动是否真的生效由截图与守卫证据承担，不由本记录推定。

## 执行附录

检查均使用本地 Node 工具链、临时目录和仓库文件；未连接数据库、缓存、消息队列、第三方 API 或 test/prod 环境。

## 追踪附录

`TASK-PEARL-EDGE-CASES-20261210` -> `TEST-PEARL-EDGE-CASES-20261210` -> `EVD-PEARL-EDGE-CASES-20261210-STYLE-01` -> `STYLE: PASS`。
