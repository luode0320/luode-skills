---
schema_version: 1
template_version: 1
doc_id: "STYLE-PEARL-POST-LADDER-LOADING-20261210-03"
doc_type: style_regression
source_ids: ["SRC-PEARL-BOUNDARY-STATE-20261210"]
status: accepted
version: "v1.0"
current_slice: "TASK-PEARL-POST-LADDER-LOADING-20261210"
updated_at: "2026-12-10 15:48:00"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 6-review 风格回归：岗位阶梯加载态接通关系图

结论：真实测试通过后，岗位阶梯的加载态参数已真正接到关系图，示例写法一致，结论为 `STYLE: PASS`。影响：岗位数据取数期间示例页显示加载指示，而不是继续显示空岗位文案。范围：`PostLadder.vue` 的 `loading` 传递与对应示例变体。非范围：不判断业务数据正确性、不改动岗位阶梯的默认行为、不涉及接口契约。变化：新增一张加载态截图并建立图片资产登记。完成标准：截图与文档引用一一对应且风格检查无遗留项。术语说明：`岗位阶梯` 指按职级展示岗位层级的业务组件。验证状态：真实测试证据为 `DEMO_VARIANTS: PASS (854 组)`、`npm run build` 通过与截图逐张核对。

## 文档信息

| 字段 | 内容 |
|---|---|
| 关联任务 | `TASK-PEARL-POST-LADDER-LOADING-20261210` |
| 关联测试 | `TEST-PEARL-POST-LADDER-LOADING-20261210` |
| 检查时点 | 边界能力矩阵审计批次提交之后 |
| 范围 | `PostLadder` 的 `loading` 参数传递到关系图加载态的实现与示例变体。 |

## 检查范围

- 检查本轮改动的示例写法一致性、状态分支是否真的落到模板与脚本、注释分层、目录归位与资产登记完整性。
- 不判断业务数据正确性；该结论由真实测试与示例截图承担。

## 范围外说明

- 不新增组件、不改动上游冻结文件、不涉及接口或数据库结构。
- 不执行 Git 提交或推送。

## 真实测试前置证据

- `TEST-PEARL-POST-LADDER-LOADING-20261210`：`bash frontend-design/scripts/_sweep.sh` 37 项跑批全绿，失败项为零。
- 构建与守卫：`npm run build` 通过；`DEMO_VARIANTS: PASS (854)`；`verify_fidelity --offline` PASS。
- 截图核对：本文件登记的截图为浏览器实测页面截图，已逐张与示例标签核对。

## 6-review 结论

- STYLE: PASS

## 检查清单

| 检查项 | 结果 | 证据 |
|---|---|---|
| `loading` 参数不再是无处安放的死参数 | PASS | `EVD-PEARL-POST-LADDER-20261210-STYLE-01` |
| 加载态示例与实现行为一致 | PASS | `EVD-PEARL-POST-LADDER-20261210-STYLE-02` |
| 注释分层与既有变体写法一致 | PASS | `EVD-PEARL-POST-LADDER-20261210-STYLE-03` |
| 截图资产登记与正文引用一一对应 | PASS | `EVD-PEARL-POST-LADDER-20261210-STYLE-04` |

## 逐步证据

本轮改动的截图证据如下，alt 与 `IMG-*` 编号一一对应正文引用：

![IMG-PEARL-POST-LADDER-001 岗位阶梯加载态截图，PostLadder 在岗位数据取数中显示加载指示](../data/images/2026-12-10_岗位阶梯加载态.png)

## 发现与处理

| 位置 | 问题 | 处理 |
|---|---|---|
| ``PostLadder`` | `loading` 声明后完全未被使用，取数期间仍显示空岗位文案 | 把 `loading` 接到 `RelationGraph` 加载态 |

## 问题与修复

N/A + 原因 + 证据：没有未修复的 `STYLE: FIX_REQUIRED` 项；本轮查出的死参数问题已在同一批次内修复，并由跑批与截图核对复验确认。

## 图片资产决策与清单

- 图片资产决策：需要 + 原因：岗位阶梯的 `loading` 此前声明后完全未被使用，只有截图能证明它现在真的驱动了关系图加载态 + 证据：相关截图对应提交 `38a00e96` 入库文件，均为浏览器实测页面截图。
- 相对路径：从本文档所在 `doc/6-review/` 计算，统一使用 `../data/images/<file>`。

| 图片 ID | 用途 / 生成输入 | 来源 | 相对路径 | 版本 | 关联 REQ/RULE / AC / CYCLE / TASK | 引用章节 | 敏感状态 | 版权状态 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `IMG-PEARL-POST-LADDER-001` | 岗位阶梯加载态取证：取数期间显示加载指示而非空态文案 | 浏览器实测截图（提交 `38a00e96` 入库） | `../data/images/2026-12-10_岗位阶梯加载态.png` | v1 | `TASK-PEARL-POST-LADDER-LOADING-20261210` | 逐步证据 | 无敏感信息 | 已确认（本仓库自产组件库截图） |

## 未纳入本轮

- 浮层类空态需展开面板才可见，属既有设计选择：由格内 label 引导手动展开，不改为自动展开。

## 负向边界

本记录只判定写法、位置与格式；改动是否真的生效由截图与守卫证据承担，不由本记录推定。

## 执行附录

检查均使用本地 Node 工具链、临时目录和仓库文件；未连接数据库、缓存、消息队列、第三方 API 或 test/prod 环境。

## 追踪附录

`TASK-PEARL-POST-LADDER-LOADING-20261210` -> `TEST-PEARL-POST-LADDER-LOADING-20261210` -> `EVD-PEARL-POST-LADDER-20261210-STYLE-01` -> `STYLE: PASS`。
